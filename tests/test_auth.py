"""Tests for authentication modules."""

import pytest

from elkron_cloud.auth import CloudAuth, OAuthAuth
from elkron_cloud.const import (
    CLOUD_BASE_URL,
    OAUTH_CLIENT_ID,
    OAUTH_ISSUER,
    OAUTH_REDIRECT_URI,
    OAUTH_SCOPES,
)


class TestCloudAuth:
    def test_init_defaults(self):
        auth = CloudAuth("user@test.com", "password123")
        assert not auth.is_authenticated()
        assert auth._base_url == CLOUD_BASE_URL

    def test_init_custom_url(self):
        auth = CloudAuth("user", "pass", base_url="https://custom.example.com/tool")
        assert auth._base_url == "https://custom.example.com/tool/"


class TestOAuthAuth:
    def test_init_defaults(self):
        auth = OAuthAuth()
        assert not auth.is_authenticated()
        assert auth._client_id == OAUTH_CLIENT_ID
        assert auth._issuer == OAUTH_ISSUER
        assert auth._redirect_uri == OAUTH_REDIRECT_URI
        assert auth._scopes == OAUTH_SCOPES

    def test_pkce_generation(self):
        auth = OAuthAuth()
        verifier, challenge = auth._generate_pkce()
        assert len(verifier) > 20
        assert len(challenge) > 20
        assert verifier != challenge

    def test_pkce_unique(self):
        auth = OAuthAuth()
        v1, c1 = auth._generate_pkce()
        v2, c2 = auth._generate_pkce()
        assert v1 != v2
        assert c1 != c2

    def test_access_token_empty_initially(self):
        auth = OAuthAuth()
        assert auth.access_token == ""
        assert auth.refresh_token == ""
