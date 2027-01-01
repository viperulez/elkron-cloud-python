# Elkron/URMET Cloud Protocol Documentation

## Overview

Elkron is a brand of URMET S.p.A. (Torino, Italy). The alarm panels communicate through a cloud infrastructure at `cloud.elkron.com` (which is the same backend as `cloud.urmet.com`).

Three API layers are available:

1. **Cloud REST API** (`/tool/multiapi/` + `/tool/webapi/`) — site/device/event management
2. **cfgmgr API** (`/cfgmgr/api/`) — direct alarm panel control via cloud relay
3. **Binary event protocol** — model 1068 event log format (17-byte storico, 15-byte icone records)

## Authentication

### Legacy Cookie Auth

Used by My Elkron Family app. Form POST to `{base}/tool/index.php`:

```
POST /tool/index.php
Content-Type: application/x-www-form-urlencoded

httpd_username=user@example.com&httpd_password=password
```

Response sets `PHPSESSID` cookie. All subsequent requests carry the cookie.

### OAuth2 PKCE (Keycloak)

Used by Elkron Connect and Key apps:

- **Issuer**: `https://idp-ecloud.elkron.com/auth/realms/elkron-openid`
- **Client ID**: `mobileapp`
- **Redirect URI**: `myelkronconnect://oauth2redirect`
- **Scopes**: `openid profile email offline_access`
- **Grant**: Authorization Code + PKCE (S256)
- **Discovery**: `{issuer}/.well-known/openid-configuration`

Feature flag controls which auth is active:
`https://storage.googleapis.com/urmt-static-config-utility/oauth-status/elkron-prod.json`

## Cloud REST API

Base: `https://www.cloud.elkron.com/tool/`

### Public endpoints (multiapi)

| Method | Path | Description |
|--------|------|-------------|
| PUT | `multiapi/public/register` | Create user account |
| POST | `multiapi/public/recovery` | Password recovery |
| GET | `multiapi/public/user` | User info |

### Private endpoints (multiapi)

| Method | Path | Description |
|--------|------|-------------|
| GET | `multiapi/private/sites` | List sites |
| GET | `multiapi/private/site/{id}` | Get site with full config |
| DELETE | `multiapi/private/site/{id}` | Delete site |
| POST | `multiapi/private/clone` | Clone site from QR token |
| POST/PUT/DELETE | `multiapi/private/device` | Device CRUD |
| GET | `multiapi/private/events` | All events |
| GET | `multiapi/private/events/device/{id}` | Device events |
| GET | `multiapi/private/events/site/{id}` | Site events |
| GET | `multiapi/private/shares` | Shared devices |
| POST/DELETE | `multiapi/private/share/{id}` | Share management |
| POST | `multiapi/private/installerByEmail` | Find installer |
| GET | `multiapi/private/user/getGDPR_status` | GDPR status |

### Private endpoints (webapi)

| Method | Path | Description |
|--------|------|-------------|
| POST | `webapi/private/index.php/push_androidregister/` | FCM register |
| POST | `webapi/private/index.php/push_androidunregister/` | FCM unregister |
| GET | `webapi/private/index.php/client_getIoTc_servers/` | IoTCloud servers |
| POST | `webapi/private/index.php/iotc_connect/` | P2P ICE exchange |
| GET | `webapi/private/index.php/mycamlist` | Camera list |
| POST | `webapi/private/index.php/newcam/` | Add camera |
| POST | `webapi/private/index.php/removecam/` | Remove camera |
| GET | `webapi/private/index.php/get_dev_acl/{id}` | Device ACL |

## cfgmgr API (Panel Control)

Base: `{host}/cfgmgr/api/`

After `login2`, all requests carry `?auth=<token>`.

### Authentication

| Endpoint | Description |
|----------|-------------|
| `login2?password=` | Login, returns auth token |
| `logout?auth=` | End session |

### Status

| Endpoint | Description |
|----------|-------------|
| `status-sector` | Sector arm/disarm state |
| `status-input` | Input (sensor) states |
| `status-output` | Output states |
| `get-time` | Panel clock |
| `get-last-update` | Last update timestamp |
| `get-device-data` | Device identification |
| `retrieve-config` | Full configuration |
| `retrieve?type=sectors` | Sector list |
| `retrieve?type=scenarios` | Scenario list |

### Commands

| Endpoint | Description |
|----------|-------------|
| `insert-sector?sector=N` | Arm sector N |
| `insert-all-sectors` | Arm all sectors |
| `insert-scenario?scenario=N` | Run scenario |
| `exclude-input?input=N` | Bypass input zone |
| `silence-alarms` | Stop sirens |
| `reset-events` | Clear alarm memory |
| `enable-output?output=N` | Enable output |
| `enable-code?code=X` | Enable user code |

### Domotics

| Endpoint | Description |
|----------|-------------|
| `get-domo-data` | Get domotics data |
| `set-domo-data` | Set domotics |
| `remove-domo-data` | Remove domotics |

### Temporary Codes

| Endpoint | Description |
|----------|-------------|
| `create-temporary-code` | Create |
| `modify-temporary-code` | Modify |
| `suspend-temporary-code` | Suspend |
| `remove-temporary-code` | Remove |
| `list-temporary-code` | List |
| `new-code` | New code |

### Events

| Endpoint | Description |
|----------|-------------|
| `get-events` | All events |
| `get-currentevents` | Active events |
| `get-lastevents` | Recent events |
| `get-filterevents` | Filtered events |

### Maintenance

| Endpoint | Description |
|----------|-------------|
| `enable-programmer` | Enable programmer |
| `enable-technical` | Enable technician |
| `ts-maintenance?password=` | Technical maintenance |
| `ts-upgrade?password=` | Technical upgrade |

## Binary Event Protocol (Model 1068)

### Record Formats

**Storico (history)**: 17 bytes per record
**Icone (icon/status)**: 15 bytes per record

### Storico Layout (17 bytes)

| Offset | Size | Field | Description |
|--------|------|-------|-------------|
| 0 | 4 | timestamp | Unix epoch, uint32 LE |
| 4 | 1 | code | EventCode ordinal |
| 5 | 2 | sectors | 16-bit bitmask LE (bit 0 = sector 1) |
| 7 | 1 | phase | 0=N/A, 1=start, 2=stop |
| 8 | 1 | phys_addr | Physical address |
| 9 | 1 | dev_type | DeviceTypeCode |
| 10 | 1 | detector | Detector type ID |
| 11 | 1 | dev_num | Device number |
| 12 | 1 | user | User number |
| 13 | 4 | extra | Event-specific data |

### Icone Layout (15 bytes)

| Offset | Size | Field | Description |
|--------|------|-------|-------------|
| 0 | 4 | timestamp | Unix epoch, uint32 LE |
| 4 | 1 | code | EventCode ordinal |
| 5 | 2 | sectors | 16-bit bitmask LE |
| 7 | 1 | phase | 0=N/A, 1=start, 2=stop |
| 8 | 1 | phys_addr | Physical address |
| 9 | 1 | dev_type | DeviceTypeCode |
| 10 | 1 | detector | Detector type ID |
| 11 | 1 | dev_num | Device number |
| 12 | 3 | extra | Event-specific data |

### Event Codes

See `elkron_cloud.models.EventCode` for the full enum (81 codes).

### Device Type Codes

| Value | Description |
|-------|-------------|
| 0 | Central unit |
| 16 | Keypads |
| 32 | Keypads in acquisition |
| 48 | Reader/inserter |
| 64 | Wired expansions |
| 80 | Radio expansion type 1 |
| 96 | Radio expansion type 2 |
| 161 | GSM module |
| 162 | PSTN module |
| 163 | WROOM (ESP32 WiFi) |
| 164 | IT868 radio module |
| 165 | Time scheduler |
| 166 | Installer app |
| 255 | Invalid |

## Supported Panel Types

| Tag | Default Password | Description |
|-----|-----------------|-------------|
| burgsys | 123456 | Generic alarm |
| 1061 | 123456 | u1061 |
| 1067 | 111111 | u1067 |
| 1068 | 111111 | u1068 |

## Security Notes

- The legacy cloud API uses cookie-based auth without CSRF protection
- The Family app stores credentials in plaintext SharedPreferences
- Default passwords are well-known and many users never change them
- WiFi WPA2 passwords are derivable from device SSID (see `create_wpa2_password`)
- The Family app disables SSL certificate validation (`SSLUnsecureSocketFactory`)
