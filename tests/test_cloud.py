"""Tests for ElkronCloudClient with mocked HTTP."""

import pytest
from aioresponses import aioresponses

from elkron_cloud.auth import CloudAuth
from elkron_cloud.cloud import ElkronCloudClient
from elkron_cloud.const import CLOUD_BASE_URL
from elkron_cloud.exceptions import ElkronAPIError, ElkronAuthError

BASE = CLOUD_BASE_URL


@pytest.fixture
def mock_aiohttp():
    with aioresponses() as m:
        m.post(BASE + "index.php", status=200, body="OK")
        yield m


class TestCloudClientSites:
    @pytest.mark.asyncio
    async def test_get_sites(self, mock_aiohttp):
        mock_aiohttp.get(
            BASE + "multiapi/private/sites",
            payload=[
                {"id": 1, "name": "Casa", "isOwned": True},
                {"id": 2, "name": "Ufficio", "isOwned": False},
            ],
        )
        auth = CloudAuth("user@test.com", "pass123")
        async with ElkronCloudClient(auth) as client:
            sites = await client.get_sites()
            assert len(sites) == 2
            assert sites[0].name == "Casa"
            assert sites[0].id == 1
            assert sites[1].name == "Ufficio"
            assert sites[1].is_owned is False

    @pytest.mark.asyncio
    async def test_get_sites_wrapped(self, mock_aiohttp):
        mock_aiohttp.get(
            BASE + "multiapi/private/sites",
            payload={"sites": [{"id": 1, "name": "Casa"}]},
        )
        auth = CloudAuth("user@test.com", "pass123")
        async with ElkronCloudClient(auth) as client:
            sites = await client.get_sites()
            assert len(sites) == 1

    @pytest.mark.asyncio
    async def test_get_site(self, mock_aiohttp):
        mock_aiohttp.get(
            BASE + "multiapi/private/site/42",
            payload={
                "id": 42,
                "name": "Casa",
                "devices": [{"uid": "d1", "type": "1068"}],
                "places": [],
                "scenarios": [],
            },
        )
        auth = CloudAuth("user@test.com", "pass123")
        async with ElkronCloudClient(auth) as client:
            site = await client.get_site(42)
            assert site.id == 42
            assert site.config is not None
            assert len(site.config.devices) == 1

    @pytest.mark.asyncio
    async def test_delete_site(self, mock_aiohttp):
        mock_aiohttp.delete(
            BASE + "multiapi/private/site/42",
            payload={"status": "ok"},
        )
        auth = CloudAuth("user@test.com", "pass123")
        async with ElkronCloudClient(auth) as client:
            result = await client.delete_site(42)
            assert result["status"] == "ok"


class TestCloudClientEvents:
    @pytest.mark.asyncio
    async def test_get_events(self, mock_aiohttp):
        mock_aiohttp.get(
            BASE + "multiapi/private/events",
            payload=[
                {"id": "e1", "title": "Allarme", "eventType": "intrusion"},
                {"id": "e2", "title": "Batteria", "eventType": "battery"},
            ],
        )
        auth = CloudAuth("user@test.com", "pass123")
        async with ElkronCloudClient(auth) as client:
            events = await client.get_events()
            assert len(events) == 2
            assert events[0].title == "Allarme"

    @pytest.mark.asyncio
    async def test_get_device_events(self, mock_aiohttp):
        mock_aiohttp.get(
            BASE + "multiapi/private/events/device/dev1",
            payload=[{"id": "e1", "uid": "dev1"}],
        )
        auth = CloudAuth("user@test.com", "pass123")
        async with ElkronCloudClient(auth) as client:
            events = await client.get_device_events("dev1")
            assert len(events) == 1

    @pytest.mark.asyncio
    async def test_get_site_events(self, mock_aiohttp):
        mock_aiohttp.get(
            BASE + "multiapi/private/events/site/42",
            payload=[],
        )
        auth = CloudAuth("user@test.com", "pass123")
        async with ElkronCloudClient(auth) as client:
            events = await client.get_site_events(42)
            assert events == []


class TestCloudClientSharing:
    @pytest.mark.asyncio
    async def test_get_shares(self, mock_aiohttp):
        mock_aiohttp.get(
            BASE + "multiapi/private/shares",
            payload=[
                {"guestName": "guest@test.com", "uid": "d1", "pending": True},
            ],
        )
        auth = CloudAuth("user@test.com", "pass123")
        async with ElkronCloudClient(auth) as client:
            shares = await client.get_shares()
            assert len(shares) == 1
            assert shares[0].pending is True


class TestCloudClientUser:
    @pytest.mark.asyncio
    async def test_get_user(self, mock_aiohttp):
        mock_aiohttp.get(
            BASE + "multiapi/private/user",
            payload={"email": "user@test.com", "name": "Test"},
        )
        auth = CloudAuth("user@test.com", "pass123")
        async with ElkronCloudClient(auth) as client:
            user = await client.get_user()
            assert user["email"] == "user@test.com"


class TestCloudClientErrors:
    @pytest.mark.asyncio
    async def test_api_error_404(self, mock_aiohttp):
        mock_aiohttp.get(
            BASE + "multiapi/private/site/999",
            status=404,
            body="Not Found",
        )
        auth = CloudAuth("user@test.com", "pass123")
        async with ElkronCloudClient(auth) as client:
            with pytest.raises(ElkronAPIError) as exc_info:
                await client.get_site(999)
            assert exc_info.value.status == 404

    @pytest.mark.asyncio
    async def test_auth_error_401(self, mock_aiohttp):
        mock_aiohttp.get(
            BASE + "multiapi/private/sites",
            status=401,
            body="Unauthorized",
        )
        mock_aiohttp.post(BASE + "index.php", status=401, body="Bad credentials")
        auth = CloudAuth("user@test.com", "wrong")
        async with ElkronCloudClient(auth) as client:
            with pytest.raises(ElkronAuthError):
                await client.get_sites()
