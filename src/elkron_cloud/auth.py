"""Authentication for Elkron/URMET cloud: legacy cookie + OAuth2 PKCE."""

from __future__ import annotations

import base64
import hashlib
import secrets
import time
from abc import ABC, abstractmethod
from typing import Any
from urllib.parse import urlencode

import aiohttp

from .const import (
    AUTH_PATH,
    CLOUD_BASE_URL,
    DEFAULT_TIMEOUT,
    OAUTH_CLIENT_ID,
    OAUTH_ISSUER,
    OAUTH_REDIRECT_URI,
    OAUTH_SCOPES,
    USER_AGENT_TEMPLATE,
)
from .exceptions import ElkronAuthError, ElkronConnectionError


class BaseAuth(ABC):
    """Base class for authentication strategies."""

    @abstractmethod
    async def authenticate(self, session: aiohttp.ClientSession) -> None:
        """Perform authentication, populating the session or internal state."""

    @abstractmethod
    async def prepare_request(
        self, session: aiohttp.ClientSession, headers: dict[str, str]
    ) -> dict[str, str]:
        """Add authentication headers/cookies to a request."""

    @abstractmethod
    def is_authenticated(self) -> bool:
        """Whether authentication is currently valid."""

    @abstractmethod
    async def refresh(self, session: aiohttp.ClientSession) -> None:
        """Refresh authentication if expired."""


class CloudAuth(BaseAuth):
    """Legacy cookie-based authentication (form POST to index.php).

    This is the primary auth used by My Elkron Family app. After login,
    a PHPSESSID cookie is set on the session for subsequent requests.
    """

    def __init__(
        self,
        username: str,
        password: str,
        base_url: str = CLOUD_BASE_URL,
    ) -> None:
        self._username = username
        self._password = password
        self._base_url = base_url.rstrip("/") + "/"
        self._authenticated = False
        self._auth_time: float = 0

    async def authenticate(self, session: aiohttp.ClientSession) -> None:
        url = self._base_url + AUTH_PATH
        payload = {
            "httpd_username": self._username,
            "httpd_password": self._password,
        }
        try:
            async with session.post(
                url,
                data=payload,
                headers={"User-Agent": USER_AGENT_TEMPLATE},
                timeout=aiohttp.ClientTimeout(total=DEFAULT_TIMEOUT),
                allow_redirects=True,
            ) as resp:
                if resp.status == 401:
                    raise ElkronAuthError("Invalid credentials")
                if resp.status >= 400:
                    body = await resp.text()
                    raise ElkronAuthError(
                        f"Authentication failed: HTTP {resp.status}: {body[:200]}"
                    )
                self._authenticated = True
                self._auth_time = time.monotonic()
        except aiohttp.ClientError as e:
            raise ElkronConnectionError(f"Connection error during auth: {e}") from e

    async def prepare_request(
        self, session: aiohttp.ClientSession, headers: dict[str, str]
    ) -> dict[str, str]:
        headers["User-Agent"] = USER_AGENT_TEMPLATE
        return headers

    def is_authenticated(self) -> bool:
        return self._authenticated

    async def refresh(self, session: aiohttp.ClientSession) -> None:
        await self.authenticate(session)


class OAuthAuth(BaseAuth):
    """OAuth2 PKCE authentication via Keycloak.

    Used by Elkron Connect and Key apps. Requires the caller to handle
    the browser redirect flow for the authorization code.
    """

    def __init__(
        self,
        client_id: str = OAUTH_CLIENT_ID,
        issuer: str = OAUTH_ISSUER,
        redirect_uri: str = OAUTH_REDIRECT_URI,
        scopes: str = OAUTH_SCOPES,
    ) -> None:
        self._client_id = client_id
        self._issuer = issuer.rstrip("/")
        self._redirect_uri = redirect_uri
        self._scopes = scopes
        self._access_token: str = ""
        self._refresh_token: str = ""
        self._id_token: str = ""
        self._expires_at: float = 0
        self._token_endpoint: str = ""
        self._authorization_endpoint: str = ""
        self._code_verifier: str = ""
        self._state: str = ""

    async def _discover(self, session: aiohttp.ClientSession) -> None:
        """Fetch OpenID Connect discovery document."""
        url = f"{self._issuer}/.well-known/openid-configuration"
        try:
            async with session.get(
                url, timeout=aiohttp.ClientTimeout(total=DEFAULT_TIMEOUT)
            ) as resp:
                if resp.status != 200:
                    raise ElkronAuthError(
                        f"OIDC discovery failed: HTTP {resp.status}"
                    )
                data = await resp.json()
                self._token_endpoint = data["token_endpoint"]
                self._authorization_endpoint = data["authorization_endpoint"]
        except aiohttp.ClientError as e:
            raise ElkronConnectionError(f"OIDC discovery error: {e}") from e

    def _generate_pkce(self) -> tuple[str, str]:
        """Generate PKCE code_verifier and code_challenge (S256)."""
        verifier = secrets.token_urlsafe(32)
        digest = hashlib.sha256(verifier.encode("ascii")).digest()
        challenge = base64.urlsafe_b64encode(digest).rstrip(b"=").decode("ascii")
        return verifier, challenge

    async def get_authorization_url(self, session: aiohttp.ClientSession) -> str:
        """Build the authorization URL for the browser redirect.

        Returns the URL to open in a browser. After the user authorizes,
        the redirect URI receives the authorization code.
        """
        if not self._authorization_endpoint:
            await self._discover(session)

        self._code_verifier, code_challenge = self._generate_pkce()
        self._state = secrets.token_urlsafe(16)

        params = {
            "response_type": "code",
            "client_id": self._client_id,
            "redirect_uri": self._redirect_uri,
            "scope": self._scopes,
            "code_challenge": code_challenge,
            "code_challenge_method": "S256",
            "state": self._state,
        }
        return f"{self._authorization_endpoint}?{urlencode(params)}"

    async def exchange_code(
        self, session: aiohttp.ClientSession, code: str, state: str = ""
    ) -> dict[str, Any]:
        """Exchange authorization code for tokens.

        If state is provided (from the redirect callback), it is validated
        against the state generated by get_authorization_url().
        """
        if state and not secrets.compare_digest(state, self._state):
            raise ElkronAuthError("OAuth state mismatch — possible CSRF")
        if not self._code_verifier:
            raise ElkronAuthError("No pending authorization flow")
        if not self._token_endpoint:
            await self._discover(session)

        payload = {
            "grant_type": "authorization_code",
            "client_id": self._client_id,
            "code": code,
            "redirect_uri": self._redirect_uri,
            "code_verifier": self._code_verifier,
        }
        try:
            return await self._token_request(session, payload)
        finally:
            self._code_verifier = ""
            self._state = ""

    async def authenticate(self, session: aiohttp.ClientSession) -> None:
        raise ElkronAuthError(
            "OAuth2 PKCE requires browser interaction. "
            "Use get_authorization_url() then exchange_code()."
        )

    async def authenticate_with_password(
        self,
        session: aiohttp.ClientSession,
        username: str,
        password: str,
    ) -> dict[str, Any]:
        """Direct grant (resource owner password) — if allowed by the realm."""
        if not self._token_endpoint:
            await self._discover(session)

        payload = {
            "grant_type": "password",
            "client_id": self._client_id,
            "username": username,
            "password": password,
            "scope": self._scopes,
        }
        return await self._token_request(session, payload)

    async def _token_request(
        self, session: aiohttp.ClientSession, payload: dict[str, str]
    ) -> dict[str, Any]:
        try:
            async with session.post(
                self._token_endpoint,
                data=payload,
                timeout=aiohttp.ClientTimeout(total=DEFAULT_TIMEOUT),
            ) as resp:
                data = await resp.json()
                if resp.status != 200:
                    error = data.get("error", "unknown")
                    desc = data.get("error_description", "")
                    raise ElkronAuthError(f"Token error: {error} — {desc}")
                self._access_token = data["access_token"]
                self._refresh_token = data.get("refresh_token", "")
                self._id_token = data.get("id_token", "")
                expires_in = int(data.get("expires_in", 300))
                self._expires_at = time.monotonic() + expires_in - 30
                return data
        except aiohttp.ClientError as e:
            raise ElkronConnectionError(f"Token request error: {e}") from e

    async def prepare_request(
        self, session: aiohttp.ClientSession, headers: dict[str, str]
    ) -> dict[str, str]:
        if time.monotonic() >= self._expires_at and self._refresh_token:
            await self.refresh(session)
        headers["Authorization"] = f"Bearer {self._access_token}"
        headers["User-Agent"] = USER_AGENT_TEMPLATE
        return headers

    def is_authenticated(self) -> bool:
        return bool(self._access_token)

    async def refresh(self, session: aiohttp.ClientSession) -> None:
        if not self._refresh_token:
            raise ElkronAuthError("No refresh token available")
        if not self._token_endpoint:
            await self._discover(session)
        payload = {
            "grant_type": "refresh_token",
            "client_id": self._client_id,
            "refresh_token": self._refresh_token,
        }
        await self._token_request(session, payload)

    @property
    def access_token(self) -> str:
        return self._access_token

    @property
    def refresh_token(self) -> str:
        return self._refresh_token
