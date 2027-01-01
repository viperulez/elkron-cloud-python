"""Tests for constants — verify RE-extracted values are correct."""

from elkron_cloud.const import (
    AUTH_PATH,
    CFGMGR_API,
    CLONE_CANNOT_OWN,
    CLONE_DUPLICATE_DEVICES,
    CLONE_SUCCESS,
    CLONE_TOKEN_EXPIRED,
    CLONE_TOKEN_NOT_FOUND,
    CLOUD_BASE_URL,
    CLOUD_DEV_URL,
    CLOUD_PREPROD_URL,
    CODE_LENGTH_MAX,
    CODE_LENGTH_MIN,
    DEFAULT_PASSWORDS,
    DEMO_PASS,
    DEMO_USER,
    FCM_SENDER_ELKRON,
    FCM_SENDER_URMET,
    OAUTH_API_URL,
    OAUTH_CLIENT_ID,
    OAUTH_ISSUER,
    OAUTH_REDIRECT_URI,
    OAUTH_SCOPES,
    OAUTH_STATUS_URL,
    ORIGIN,
    PORT_DEFAULT,
    PORT_HTTP,
    PORT_RAYSHARP,
    UID_MULTIPLIER,
    UID_PREFIX_ELKF,
    UID_PREFIX_URMI,
    UID_PREFIX_URMF,
    USER_AGENT_TEMPLATE,
    WPA2_SUFFIX_ELK,
    WPA2_SUFFIX_URM,
)


class TestCloudEndpoints:
    def test_production_url(self):
        assert CLOUD_BASE_URL == "https://www.cloud.elkron.com/tool/"

    def test_preprod_url(self):
        assert CLOUD_PREPROD_URL == "https://ecloud-preprod.elkron.com/tool/"

    def test_dev_url(self):
        assert CLOUD_DEV_URL == "https://ecloud-dev.srvqt.com/tool/"

    def test_all_urls_https(self):
        for url in [CLOUD_BASE_URL, CLOUD_PREPROD_URL, CLOUD_DEV_URL]:
            assert url.startswith("https://")

    def test_all_urls_end_with_tool(self):
        for url in [CLOUD_BASE_URL, CLOUD_PREPROD_URL, CLOUD_DEV_URL]:
            assert url.endswith("/tool/")


class TestOAuthConstants:
    def test_issuer(self):
        assert OAUTH_ISSUER == "https://idp-ecloud.elkron.com/auth/realms/elkron-openid"

    def test_client_id(self):
        assert OAUTH_CLIENT_ID == "mobileapp"

    def test_redirect_uri(self):
        assert OAUTH_REDIRECT_URI == "myelkronconnect://oauth2redirect"

    def test_scopes(self):
        assert "openid" in OAUTH_SCOPES
        assert "profile" in OAUTH_SCOPES
        assert "email" in OAUTH_SCOPES
        assert "offline_access" in OAUTH_SCOPES

    def test_api_url(self):
        assert OAUTH_API_URL == "https://api-openid.cloud.elkron.com"

    def test_status_url(self):
        assert "urmt-static-config-utility" in OAUTH_STATUS_URL
        assert "elkron-prod.json" in OAUTH_STATUS_URL


class TestDefaultPasswords:
    def test_burgsys(self):
        assert DEFAULT_PASSWORDS["burgsys"] == "123456"

    def test_1061(self):
        assert DEFAULT_PASSWORDS["1061"] == "123456"

    def test_1067(self):
        assert DEFAULT_PASSWORDS["1067"] == "111111"

    def test_1068(self):
        assert DEFAULT_PASSWORDS["1068"] == "111111"


class TestPorts:
    def test_default_port(self):
        assert PORT_DEFAULT == 9000

    def test_http_port(self):
        assert PORT_HTTP == 80

    def test_raysharp_port(self):
        assert PORT_RAYSHARP == 9988


class TestFCM:
    def test_elkron_sender(self):
        assert FCM_SENDER_ELKRON == "11463699692"

    def test_urmet_sender(self):
        assert FCM_SENDER_URMET == "331477766054"


class TestDemo:
    def test_credentials(self):
        assert DEMO_USER == "multiapp"
        assert DEMO_PASS == "multiapp"


class TestUIDs:
    def test_multiplier(self):
        assert UID_MULTIPLIER == 596

    def test_prefixes(self):
        assert UID_PREFIX_ELKF == "ELKF"
        assert UID_PREFIX_URMF == "URMF"
        assert UID_PREFIX_URMI == "URMI"

    def test_wpa2_suffixes(self):
        assert WPA2_SUFFIX_ELK == "_Elk!001EE0"
        assert WPA2_SUFFIX_URM == "_Urm!001EE0"


class TestMisc:
    def test_auth_path(self):
        assert AUTH_PATH == "index.php"

    def test_cfgmgr_path(self):
        assert CFGMGR_API == "/cfgmgr/api/"

    def test_user_agent(self):
        assert "Elkron" in USER_AGENT_TEMPLATE
        assert "Family" in USER_AGENT_TEMPLATE

    def test_code_length(self):
        assert CODE_LENGTH_MIN == 4
        assert CODE_LENGTH_MAX == 6

    def test_origin(self):
        assert ORIGIN == "com.elkron.ElkronSecure"

    def test_clone_codes(self):
        assert CLONE_SUCCESS == 200
        assert CLONE_CANNOT_OWN == 403
        assert CLONE_TOKEN_NOT_FOUND == 404
        assert CLONE_TOKEN_EXPIRED == 408
        assert CLONE_DUPLICATE_DEVICES == 409
