"""Constants extracted from Elkron/URMET apps reverse engineering."""

from __future__ import annotations

# Cloud endpoints
CLOUD_BASE_URL = "https://www.cloud.elkron.com/tool/"
CLOUD_PREPROD_URL = "https://ecloud-preprod.elkron.com/tool/"
CLOUD_DEV_URL = "https://ecloud-dev.srvqt.com/tool/"

# OAuth2/PKCE (Keycloak)
OAUTH_ISSUER = "https://idp-ecloud.elkron.com/auth/realms/elkron-openid"
OAUTH_ISSUER_DEV = "https://idp-ucloud-dev.elkron.com/auth/realms/elkron-openid-dev"
OAUTH_CLIENT_ID = "mobileapp"
OAUTH_REDIRECT_URI = "myelkronconnect://oauth2redirect"
OAUTH_SCOPES = "openid profile email offline_access"

OAUTH_API_URL = "https://api-openid.cloud.elkron.com"
OAUTH_API_URL_DEV = "https://ucloud-openid-dev-cloud.elkron.com"

OAUTH_STATUS_URL = "https://storage.googleapis.com/urmt-static-config-utility/oauth-status/elkron-prod.json"
OAUTH_STATUS_URL_DEV = "https://storage.googleapis.com/urmt-static-config-utility/oauth-status/elkron-dev.json"

# Legacy auth path
AUTH_PATH = "index.php"

# API path prefixes
WEBAPI_PUBLIC = "webapi/public/index.php/"
WEBAPI_PRIVATE = "webapi/private/index.php/"
MULTIAPI_PUBLIC = "multiapi/public/"
MULTIAPI_PRIVATE = "multiapi/private/"

# cfgmgr API
CFGMGR_API = "/cfgmgr/api/"

# User-Agent
USER_AGENT_TEMPLATE = "My Elkron Family/1.9.1 Android/35"

# Default passwords per device type
DEFAULT_PASSWORDS: dict[str, str] = {
    "burgsys": "123456",
    "1061": "123456",
    "1067": "111111",
    "1068": "111111",
}

# Default ports
PORT_DEFAULT = 9000
PORT_HTTP = 80
PORT_RAYSHARP = 9988

# FCM sender IDs
FCM_SENDER_ELKRON = "11463699692"
FCM_SENDER_URMET = "331477766054"

# Demo mode
DEMO_USER = "multiapp"
DEMO_PASS = "multiapp"

# Intrusion code length range
CODE_LENGTH_MIN = 4
CODE_LENGTH_MAX = 6

# HTTP timeouts (seconds)
DEFAULT_TIMEOUT = 30
CONNECT_TIMEOUT = 10

# UID generation multiplier
UID_MULTIPLIER = 596

# UID brand prefixes
UID_PREFIX_ELKF = "ELKF"
UID_PREFIX_URMF = "URMF"
UID_PREFIX_URMI = "URMI"

# WPA2 password suffixes
WPA2_SUFFIX_ELK = "_Elk!001EE0"
WPA2_SUFFIX_URM = "_Urm!001EE0"

# Clone response codes
CLONE_SUCCESS = 200
CLONE_CANNOT_OWN = 403
CLONE_TOKEN_NOT_FOUND = 404
CLONE_TOKEN_EXPIRED = 408
CLONE_DUPLICATE_DEVICES = 409

# Origin identifier for registration
ORIGIN = "com.elkron.ElkronSecure"

# Contact email
CLOUD_CONTACT = "cloud@urmet.com"
