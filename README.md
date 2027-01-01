# elkron-cloud-python

Python async client library for Elkron/URMET cloud alarm systems.

## Features

- **Cloud API** — Full REST client for `cloud.elkron.com` (sites, devices, controls, scenarios, events, sharing)
- **cfgmgr API** — Direct alarm panel control (arm/disarm, status, inputs/outputs, domotics, temporary codes, events)
- **Dual authentication** — Legacy cookie-based + OAuth2 PKCE (Keycloak)
- **Binary event parser** — Protocol 1068 event log decoder (storico 17-byte, icone 15-byte records)
- **UID/WPA2 tools** — Device UID generation and WiFi WPA2 password derivation from SSID

## Supported Panels

- Elkron u1061
- Elkron u1067
- Elkron u1068

## Installation

```bash
pip install elkron-cloud
```

## Quick Start

### Cloud API (cookie auth)

```python
import asyncio
from elkron_cloud import CloudAuth, ElkronCloudClient

async def main():
    auth = CloudAuth("user@example.com", "password")
    async with ElkronCloudClient(auth) as client:
        sites = await client.get_sites()
        for site in sites:
            print(f"{site.name} (ID: {site.id})")

        events = await client.get_events()
        for event in events:
            print(f"{event.title}: {event.description}")

asyncio.run(main())
```

### Panel Control (cfgmgr API)

```python
import asyncio
from elkron_cloud import CfgmgrClient

async def main():
    async with CfgmgrClient("https://www.cloud.elkron.com") as panel:
        await panel.login("111111")

        status = await panel.get_sector_status()
        print(status)

        await panel.arm_sector(1)
        await panel.arm_all_sectors()
        await panel.silence_alarms()

asyncio.run(main())
```

### OAuth2 PKCE Authentication

```python
from elkron_cloud import OAuthAuth

auth = OAuthAuth()
# Get the authorization URL to open in a browser
url = await auth.get_authorization_url(session)
# After user authorizes, exchange the code
tokens = await auth.exchange_code(session, authorization_code)
```

### Binary Event Parsing

```python
from elkron_cloud.events import parse_storico

raw_data = b"..."  # binary event log from panel
events = parse_storico(raw_data)
for event in events:
    print(f"{event.datetime}: {event.code_name} ({event.category_name})")
    print(f"  Sectors: {event.sectors.active_sectors}")
```

### UID and WPA2 Tools

```python
from elkron_cloud.models import create_uid, create_wpa2_password

uid = create_uid("U1068-01A2B3")
password = create_wpa2_password("U1068-01A2B3")
print(f"UID: {uid}")
print(f"WPA2: {password}")
```

## API Reference

### ElkronCloudClient

| Method | Description |
|--------|-------------|
| `get_sites()` | List all sites |
| `get_site(id)` | Get site with full config |
| `delete_site(id)` | Delete a site |
| `clone_site(token)` | Clone site from QR token |
| `get_events()` | List all events |
| `get_device_events(id)` | Events for a device |
| `get_site_events(id)` | Events for a site |
| `get_shares()` | List shared devices |
| `get_user()` | Get user profile |
| `register(email, password)` | Create account |
| `get_cameras()` | List cameras |
| `get_iotc_servers()` | IoTCloud server list |

### CfgmgrClient

| Method | Description |
|--------|-------------|
| `login(password)` | Authenticate with panel |
| `logout()` | End session |
| `get_sector_status()` | Arm/disarm state |
| `get_input_status()` | Sensor states |
| `get_output_status()` | Output states |
| `arm_sector(id)` | Arm single sector |
| `arm_all_sectors()` | Arm everything |
| `exclude_input(id)` | Bypass a zone |
| `silence_alarms()` | Stop sirens |
| `reset_events()` | Clear alarm memory |
| `run_scenario(id)` | Execute scenario |
| `get_events()` | All panel events |
| `get_domo_data()` | Domotics data |
| `list_temporary_codes()` | Temp code list |
| `create_temporary_code()` | Create temp code |

## License

MIT
