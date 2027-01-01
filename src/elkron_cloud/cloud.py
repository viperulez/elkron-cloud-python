"""Elkron/URMET cloud REST API client.

Covers the multiapi/ and webapi/ endpoints used by My Elkron Family
and other Elkron apps. All operations are async.
"""

from __future__ import annotations

import re
from typing import Any

import aiohttp

from .auth import BaseAuth
from .const import (
    CLOUD_BASE_URL,
    DEFAULT_TIMEOUT,
    MULTIAPI_PRIVATE,
    MULTIAPI_PUBLIC,
    ORIGIN,
    WEBAPI_PRIVATE,
    WEBAPI_PUBLIC,
)
from .exceptions import ElkronAPIError, ElkronAuthError, ElkronConnectionError
from .models import (
    Control,
    Device,
    Event,
    Place,
    Scenario,
    SharedDevice,
    Site,
    SiteConfig,
)

_SAFE_ID = re.compile(r"^[A-Za-z0-9_-]+$")


class ElkronCloudClient:
    """Async client for the Elkron/URMET cloud REST API.

    Usage::

        auth = CloudAuth("user@example.com", "password")
        async with ElkronCloudClient(auth) as client:
            sites = await client.get_sites()
            for site in sites:
                print(site.name, site.id)
    """

    def __init__(
        self,
        auth: BaseAuth,
        base_url: str = CLOUD_BASE_URL,
        session: aiohttp.ClientSession | None = None,
    ) -> None:
        self._auth = auth
        self._base_url = base_url.rstrip("/") + "/"
        self._session = session
        self._owns_session = session is None

    async def __aenter__(self) -> ElkronCloudClient:
        if self._session is None:
            jar = aiohttp.CookieJar(unsafe=True)
            self._session = aiohttp.ClientSession(cookie_jar=jar)
            self._owns_session = True
        if not self._auth.is_authenticated():
            await self._auth.authenticate(self._session)
        return self

    async def __aexit__(self, *exc: object) -> None:
        await self.close()

    async def close(self) -> None:
        if self._owns_session and self._session and not self._session.closed:
            await self._session.close()

    def _url(self, path: str) -> str:
        return self._base_url + path.lstrip("/")

    @staticmethod
    def _safe_id(value: Any) -> str:
        s = str(value)
        if not _SAFE_ID.match(s):
            raise ValueError(f"invalid identifier: {s!r}")
        return s

    async def _request(
        self,
        method: str,
        path: str,
        *,
        json: dict[str, Any] | None = None,
        data: dict[str, str] | None = None,
        params: dict[str, str] | None = None,
    ) -> Any:
        if self._session is None:
            raise ElkronConnectionError("Client not connected. Use async with.")
        if not self._auth.is_authenticated():
            await self._auth.authenticate(self._session)

        headers: dict[str, str] = {}
        headers = await self._auth.prepare_request(self._session, headers)

        url = self._url(path)
        try:
            async with self._session.request(
                method,
                url,
                json=json,
                data=data,
                params=params,
                headers=headers,
                timeout=aiohttp.ClientTimeout(total=DEFAULT_TIMEOUT),
            ) as resp:
                if resp.status == 401:
                    await self._auth.refresh(self._session)
                    headers = await self._auth.prepare_request(self._session, {})
                    async with self._session.request(
                        method,
                        url,
                        json=json,
                        data=data,
                        params=params,
                        headers=headers,
                        timeout=aiohttp.ClientTimeout(total=DEFAULT_TIMEOUT),
                    ) as retry_resp:
                        return await self._handle_response(retry_resp)
                return await self._handle_response(resp)
        except aiohttp.ClientError as e:
            raise ElkronConnectionError(
                f"Request failed: {type(e).__name__}"
            ) from None

    async def _handle_response(self, resp: aiohttp.ClientResponse) -> Any:
        if resp.status == 401:
            raise ElkronAuthError("Authentication failed or session expired")
        if resp.status >= 400:
            body = await resp.text()
            raise ElkronAPIError(
                f"API error: HTTP {resp.status}",
                status=resp.status,
                body=body[:500],
            )
        content_type = resp.headers.get("Content-Type", "")
        if "application/json" in content_type:
            return await resp.json()
        return await resp.text()

    # --- Authentication ---

    async def login(self) -> None:
        """Authenticate with the cloud (re-login)."""
        if self._session is None:
            raise ElkronConnectionError("Client not connected. Use async with.")
        await self._auth.authenticate(self._session)

    async def logout(self) -> None:
        await self._request("GET", "logout.php")

    # --- User management ---

    async def register(
        self, email: str, password: str, name: str = "", surname: str = ""
    ) -> dict[str, Any]:
        return await self._request(
            "PUT",
            MULTIAPI_PUBLIC + "register",
            json={
                "email": email,
                "password": password,
                "name": name,
                "surname": surname,
                "origin": ORIGIN,
            },
        )

    async def recover_password(self, email: str) -> Any:
        return await self._request(
            "POST",
            MULTIAPI_PUBLIC + "recovery",
            json={"email": email},
        )

    async def get_user(self) -> dict[str, Any]:
        return await self._request("GET", MULTIAPI_PRIVATE + "user")

    async def update_user(self, **kwargs: Any) -> dict[str, Any]:
        return await self._request(
            "POST", MULTIAPI_PRIVATE + "user", json=kwargs
        )

    async def change_password(
        self, old_password: str, new_password: str
    ) -> Any:
        return await self._request(
            "POST",
            MULTIAPI_PRIVATE + "user/password",
            json={"oldPassword": old_password, "newPassword": new_password},
        )

    async def delete_user(self) -> Any:
        return await self._request("DELETE", MULTIAPI_PRIVATE + "deleteuser")

    async def get_gdpr_status(self) -> dict[str, Any]:
        return await self._request(
            "GET", MULTIAPI_PRIVATE + "user/getGDPR_status"
        )

    async def update_gdpr(self, consent: bool) -> Any:
        return await self._request(
            "POST",
            MULTIAPI_PRIVATE + "updateuserGDPR",
            json={"consent": consent},
        )

    async def check_gdpr(self) -> dict[str, Any]:
        return await self._request(
            "POST", WEBAPI_PUBLIC + "check_gdpr_27287", data={}
        )

    # --- Sites ---

    async def get_sites(self) -> list[Site]:
        data = await self._request("GET", MULTIAPI_PRIVATE + "sites")
        if isinstance(data, list):
            return [Site.from_dict(s) for s in data]
        if isinstance(data, dict) and "sites" in data:
            return [Site.from_dict(s) for s in data["sites"]]
        return []

    async def get_site(self, site_id: int) -> Site:
        data = await self._request("GET", MULTIAPI_PRIVATE + f"site/{site_id}")
        site = Site.from_dict(data if isinstance(data, dict) else {})
        if isinstance(data, dict):
            site.config = SiteConfig.from_dict(data)
        return site

    async def delete_site(self, site_id: int) -> Any:
        return await self._request(
            "DELETE", MULTIAPI_PRIVATE + f"site/{site_id}"
        )

    async def clone_site(self, token: str) -> dict[str, Any]:
        return await self._request(
            "POST", MULTIAPI_PRIVATE + "clone", json={"token": token}
        )

    # --- Devices ---

    async def get_devices(self, site_id: int) -> list[Device]:
        site = await self.get_site(site_id)
        if site.config:
            return site.config.devices
        return []

    async def create_device(self, **kwargs: Any) -> dict[str, Any]:
        return await self._request(
            "POST", MULTIAPI_PRIVATE + "device", json=kwargs
        )

    async def update_device(self, device_id: str, **kwargs: Any) -> dict[str, Any]:
        return await self._request(
            "PUT", MULTIAPI_PRIVATE + "device", json={"id": device_id, **kwargs}
        )

    async def delete_device(self, device_id: str) -> Any:
        return await self._request(
            "DELETE", MULTIAPI_PRIVATE + "device", json={"id": device_id}
        )

    # --- Places ---

    async def get_places(self, site_id: int) -> list[Place]:
        data = await self._request(
            "GET", MULTIAPI_PRIVATE + f"site/{site_id}/places"
        )
        if isinstance(data, list):
            return [Place.from_dict(p) for p in data]
        return []

    # --- Controls ---

    async def get_controls(self, site_id: int) -> list[Control]:
        data = await self._request(
            "GET", MULTIAPI_PRIVATE + f"site/{site_id}/controls"
        )
        if isinstance(data, list):
            return [Control.from_dict(c) for c in data]
        return []

    # --- Scenarios ---

    async def get_scenarios(self, site_id: int) -> list[Scenario]:
        data = await self._request(
            "GET", MULTIAPI_PRIVATE + f"site/{site_id}/scenarios"
        )
        if isinstance(data, list):
            return [Scenario.from_dict(s) for s in data]
        return []

    # --- Events ---

    async def get_events(self) -> list[Event]:
        data = await self._request("GET", MULTIAPI_PRIVATE + "events")
        if isinstance(data, list):
            return [Event.from_dict(e) for e in data]
        return []

    async def get_device_events(self, device_id: str) -> list[Event]:
        data = await self._request(
            "GET", MULTIAPI_PRIVATE + f"events/device/{self._safe_id(device_id)}"
        )
        if isinstance(data, list):
            return [Event.from_dict(e) for e in data]
        return []

    async def get_site_events(self, site_id: int) -> list[Event]:
        data = await self._request(
            "GET", MULTIAPI_PRIVATE + f"events/site/{site_id}"
        )
        if isinstance(data, list):
            return [Event.from_dict(e) for e in data]
        return []

    async def get_event(self, event_id: str) -> Event:
        data = await self._request(
            "GET", MULTIAPI_PRIVATE + f"event/{self._safe_id(event_id)}"
        )
        return Event.from_dict(data if isinstance(data, dict) else {})

    # --- Sharing ---

    async def get_shares(self) -> list[SharedDevice]:
        data = await self._request("GET", MULTIAPI_PRIVATE + "shares")
        if isinstance(data, list):
            return [SharedDevice.from_dict(s) for s in data]
        return []

    async def share_device(self, share_id: str, **kwargs: Any) -> Any:
        return await self._request(
            "POST",
            MULTIAPI_PRIVATE + f"share/{self._safe_id(share_id)}",
            json=kwargs,
        )

    async def delete_share(self, share_id: str) -> Any:
        return await self._request(
            "DELETE", MULTIAPI_PRIVATE + f"share/{self._safe_id(share_id)}"
        )

    # --- Installer lookup ---

    async def find_installer_by_email(self, email: str) -> dict[str, Any]:
        return await self._request(
            "POST",
            MULTIAPI_PRIVATE + "installerByEmail",
            json={"email": email},
        )

    async def find_installer_by_id(self, installer_id: str) -> dict[str, Any]:
        return await self._request(
            "POST",
            MULTIAPI_PRIVATE + "installerById",
            json={"id": installer_id},
        )

    # --- Push notifications (FCM) ---

    async def register_push(self, registration_id: str) -> Any:
        return await self._request(
            "POST",
            WEBAPI_PRIVATE + "push_androidregister/",
            data={"regid": registration_id},
        )

    async def unregister_push(self, registration_id: str) -> Any:
        return await self._request(
            "POST",
            WEBAPI_PRIVATE + "push_androidunregister/",
            data={"regid": registration_id},
        )

    # --- IoTCloud ---

    async def get_iotc_servers(self) -> Any:
        return await self._request(
            "GET", WEBAPI_PRIVATE + "client_getIoTc_servers/"
        )

    async def iotc_connect(self, **kwargs: Any) -> Any:
        return await self._request(
            "POST", WEBAPI_PRIVATE + "iotc_connect/", json=kwargs
        )

    # --- Camera management ---

    async def get_cameras(self) -> Any:
        return await self._request("GET", WEBAPI_PRIVATE + "mycamlist")

    async def add_camera(self, **kwargs: Any) -> Any:
        return await self._request(
            "POST", WEBAPI_PRIVATE + "newcam/", json=kwargs
        )

    async def update_camera(self, **kwargs: Any) -> Any:
        return await self._request(
            "POST", WEBAPI_PRIVATE + "updatecam/", json=kwargs
        )

    async def remove_camera(self, camera_id: str) -> Any:
        return await self._request(
            "POST", WEBAPI_PRIVATE + "removecam/", json={"id": camera_id}
        )

    # --- Device ACL ---

    async def get_device_acl(self, device_id: str) -> Any:
        return await self._request(
            "GET", WEBAPI_PRIVATE + f"get_dev_acl/{self._safe_id(device_id)}"
        )

    async def update_device_acl(self, device_id: str, **kwargs: Any) -> Any:
        return await self._request(
            "POST",
            WEBAPI_PRIVATE + f"update_dev_acl/{self._safe_id(device_id)}",
            json=kwargs,
        )

    # --- License ---

    async def check_device_license(self, device_id: str) -> Any:
        return await self._request(
            "GET",
            WEBAPI_PRIVATE + "check_device_license",
            params={"uid": device_id},
        )

    # --- Firmware ---

    async def get_iotc_status(self) -> Any:
        return await self._request("GET", MULTIAPI_PRIVATE + "iotc_status/")

    # --- KVS (AWS Kinesis Video) ---

    async def get_kvs_channels(self) -> Any:
        return await self._request(
            "GET", MULTIAPI_PRIVATE + "kvs/getAvailableChannelData"
        )

    async def get_kvs_viewer_token(self, **kwargs: Any) -> Any:
        return await self._request(
            "POST", MULTIAPI_PRIVATE + "kvs/viewerToken", json=kwargs
        )
