"""cfgmgr API client — direct alarm panel control via cloud relay.

The cfgmgr REST API (/cfgmgr/api/) controls the Elkron alarm panel
through the cloud (IoTCloud/TUTK relay). Requires authentication via
login2 which returns an auth token for subsequent requests.
"""

from __future__ import annotations

from typing import Any

import aiohttp

from .const import CFGMGR_API, DEFAULT_TIMEOUT
from .exceptions import ElkronCfgmgrError, ElkronConnectionError


class CfgmgrClient:
    """Client for the cfgmgr panel control API.

    The cfgmgr API runs on the cloud relay or directly on the panel's
    network module. After login2, all requests carry an auth= query param.

    Usage::

        async with CfgmgrClient("https://www.cloud.elkron.com") as panel:
            await panel.login("123456")
            status = await panel.get_sector_status()
            await panel.arm_sector(1)
    """

    def __init__(
        self,
        base_url: str,
        session: aiohttp.ClientSession | None = None,
    ) -> None:
        self._base_url = base_url.rstrip("/")
        self._session = session
        self._owns_session = session is None
        self._auth_token: str = ""

    async def __aenter__(self) -> CfgmgrClient:
        if self._session is None:
            self._session = aiohttp.ClientSession()
            self._owns_session = True
        return self

    async def __aexit__(self, *exc: object) -> None:
        await self.close()

    async def close(self) -> None:
        if self._owns_session and self._session and not self._session.closed:
            await self._session.close()

    def _url(self, endpoint: str) -> str:
        return self._base_url + CFGMGR_API + endpoint

    async def _request(
        self,
        method: str,
        endpoint: str,
        *,
        params: dict[str, str] | None = None,
        json: dict[str, Any] | None = None,
    ) -> Any:
        if self._session is None:
            raise ElkronConnectionError("Client not connected. Use async with.")

        if params is None:
            params = {}
        if self._auth_token and "auth" not in params and "password" not in params:
            params["auth"] = self._auth_token

        url = self._url(endpoint)
        try:
            async with self._session.request(
                method,
                url,
                params=params,
                json=json,
                timeout=aiohttp.ClientTimeout(total=DEFAULT_TIMEOUT),
            ) as resp:
                if resp.status >= 400:
                    body = await resp.text()
                    raise ElkronCfgmgrError(
                        f"cfgmgr error: HTTP {resp.status}: {body[:200]}",
                        status=resp.status,
                    )
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    return await resp.json()
                return await resp.text()
        except aiohttp.ClientError as e:
            raise ElkronConnectionError(
                f"cfgmgr request failed: {type(e).__name__} on {endpoint}"
            ) from None

    @property
    def is_authenticated(self) -> bool:
        return bool(self._auth_token)

    # --- Authentication ---

    async def login(self, password: str) -> str:
        """Login to the panel. Returns the auth token."""
        data = await self._request(
            "GET", "login2", params={"password": password}
        )
        if isinstance(data, dict):
            self._auth_token = str(data.get("auth", data.get("token", "")))
        elif isinstance(data, str):
            self._auth_token = data.strip().strip('"')
        if not self._auth_token:
            raise ElkronCfgmgrError("Login failed: no auth token received")
        return self._auth_token

    async def logout(self) -> None:
        if self._auth_token:
            await self._request("GET", "logout", params={"auth": self._auth_token})
            self._auth_token = ""

    # --- Status ---

    async def get_sector_status(self) -> Any:
        """Get arm/disarm status of all sectors."""
        return await self._request("GET", "status-sector")

    async def get_input_status(self) -> Any:
        """Get status of all inputs (sensors)."""
        return await self._request("GET", "status-input")

    async def get_output_status(self) -> Any:
        """Get status of all outputs."""
        return await self._request("GET", "status-output")

    async def get_time(self) -> Any:
        """Get the panel's internal clock."""
        return await self._request("GET", "get-time")

    async def get_last_update(self) -> Any:
        """Get timestamp of last panel update."""
        return await self._request("GET", "get-last-update")

    async def get_device_data(self) -> Any:
        """Get device identification data."""
        return await self._request("GET", "get-device-data")

    async def get_config(self) -> Any:
        """Retrieve the full panel configuration."""
        return await self._request("GET", "retrieve-config")

    async def get_sectors(self) -> Any:
        """Retrieve sector list with names."""
        return await self._request(
            "GET", "retrieve", params={"type": "sectors", "auth": self._auth_token}
        )

    async def get_scenarios(self) -> Any:
        """Retrieve scenario list."""
        return await self._request(
            "GET", "retrieve", params={"type": "scenarios", "auth": self._auth_token}
        )

    # --- Commands ---

    async def arm_sector(self, sector: int) -> Any:
        """Arm a single sector."""
        return await self._request(
            "GET", "insert-sector", params={"sector": str(sector), "auth": self._auth_token}
        )

    async def arm_all_sectors(self) -> Any:
        """Arm all sectors at once."""
        return await self._request("GET", "insert-all-sectors")

    async def run_scenario(self, scenario_id: int) -> Any:
        """Execute a predefined scenario."""
        return await self._request(
            "GET",
            "insert-scenario",
            params={"scenario": str(scenario_id), "auth": self._auth_token},
        )

    async def exclude_input(self, input_id: int) -> Any:
        """Exclude (bypass) an input zone."""
        return await self._request(
            "GET",
            "exclude-input",
            params={"input": str(input_id), "auth": self._auth_token},
        )

    async def silence_alarms(self) -> Any:
        """Silence active alarms."""
        return await self._request("GET", "silence-alarms")

    async def reset_events(self) -> Any:
        """Clear alarm memory."""
        return await self._request("GET", "reset-events")

    async def enable_output(self, output_id: int) -> Any:
        """Enable a specific output."""
        return await self._request(
            "GET",
            "enable-output",
            params={"output": str(output_id), "auth": self._auth_token},
        )

    async def enable_code(self, code: str) -> Any:
        """Enable a user code."""
        return await self._request(
            "GET",
            "enable-code",
            params={"code": code, "auth": self._auth_token},
        )

    # --- Domotics ---

    async def get_domo_data(self) -> Any:
        """Get domotics data."""
        return await self._request("GET", "get-domo-data")

    async def set_domo_data(self, **kwargs: Any) -> Any:
        """Set domotics data."""
        return await self._request("POST", "set-domo-data", json=kwargs)

    async def remove_domo_data(self, **kwargs: Any) -> Any:
        """Remove domotics data."""
        return await self._request("POST", "remove-domo-data", json=kwargs)

    # --- Temporary codes ---

    async def create_temporary_code(self, **kwargs: Any) -> Any:
        return await self._request("POST", "create-temporary-code", json=kwargs)

    async def modify_temporary_code(self, **kwargs: Any) -> Any:
        return await self._request("POST", "modify-temporary-code", json=kwargs)

    async def suspend_temporary_code(self, code_id: str) -> Any:
        return await self._request(
            "GET",
            "suspend-temporary-code",
            params={"id": code_id, "auth": self._auth_token},
        )

    async def remove_temporary_code(self, code_id: str) -> Any:
        return await self._request(
            "GET",
            "remove-temporary-code",
            params={"id": code_id, "auth": self._auth_token},
        )

    async def list_temporary_codes(self) -> Any:
        return await self._request("GET", "list-temporary-code")

    async def new_code(self, **kwargs: Any) -> Any:
        return await self._request("POST", "new-code", json=kwargs)

    # --- Events ---

    async def get_events(self) -> Any:
        """Get all panel events."""
        return await self._request("GET", "get-events")

    async def get_current_events(self) -> Any:
        """Get current active events."""
        return await self._request("GET", "get-currentevents")

    async def get_last_events(self) -> Any:
        """Get most recent events."""
        return await self._request("GET", "get-lastevents")

    async def get_filtered_events(self, **kwargs: Any) -> Any:
        """Get events with filters."""
        params = {"auth": self._auth_token}
        params.update({k: str(v) for k, v in kwargs.items()})
        return await self._request("GET", "get-filterevents", params=params)

    # --- Maintenance/Installer ---

    async def enable_programmer(self) -> Any:
        return await self._request("GET", "enable-programmer")

    async def enable_technical(self) -> Any:
        return await self._request("GET", "enable-technical")

    async def ts_maintenance(self, password: str) -> Any:
        return await self._request(
            "GET", "ts-maintenance", params={"password": password}
        )

    async def ts_upgrade(self, password: str) -> Any:
        return await self._request(
            "GET", "ts-upgrade", params={"password": password}
        )
