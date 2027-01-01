"""Tests for CfgmgrClient with mocked HTTP."""

import pytest
from aioresponses import aioresponses

from elkron_cloud.cfgmgr import CfgmgrClient
from elkron_cloud.exceptions import ElkronCfgmgrError

BASE = "https://www.cloud.elkron.com"
API = BASE + "/cfgmgr/api/"


@pytest.fixture
def mock_aiohttp():
    with aioresponses() as m:
        yield m


class TestCfgmgrLogin:
    @pytest.mark.asyncio
    async def test_login_json(self, mock_aiohttp):
        mock_aiohttp.get(
            API + "login2?password=111111",
            payload={"auth": "token123abc"},
        )
        async with CfgmgrClient(BASE) as panel:
            token = await panel.login("111111")
            assert token == "token123abc"
            assert panel.is_authenticated

    @pytest.mark.asyncio
    async def test_login_text(self, mock_aiohttp):
        mock_aiohttp.get(
            API + "login2?password=123456",
            body='"tokenXYZ"',
            content_type="text/plain",
        )
        async with CfgmgrClient(BASE) as panel:
            token = await panel.login("123456")
            assert token == "tokenXYZ"

    @pytest.mark.asyncio
    async def test_login_fail(self, mock_aiohttp):
        mock_aiohttp.get(
            API + "login2?password=wrong",
            status=403,
            body="Forbidden",
        )
        async with CfgmgrClient(BASE) as panel:
            with pytest.raises(ElkronCfgmgrError):
                await panel.login("wrong")


class TestCfgmgrStatus:
    @pytest.fixture
    def authed_mock(self, mock_aiohttp):
        mock_aiohttp.get(
            API + "login2?password=111111",
            payload={"auth": "tok"},
        )
        return mock_aiohttp

    @pytest.mark.asyncio
    async def test_get_sector_status(self, authed_mock):
        authed_mock.get(
            API + "status-sector?auth=tok",
            payload={"sectors": [{"id": 1, "armed": True}]},
        )
        async with CfgmgrClient(BASE) as panel:
            await panel.login("111111")
            status = await panel.get_sector_status()
            assert status["sectors"][0]["armed"] is True

    @pytest.mark.asyncio
    async def test_get_input_status(self, authed_mock):
        authed_mock.get(
            API + "status-input?auth=tok",
            payload={"inputs": [{"id": 1, "open": False}]},
        )
        async with CfgmgrClient(BASE) as panel:
            await panel.login("111111")
            status = await panel.get_input_status()
            assert status["inputs"][0]["open"] is False

    @pytest.mark.asyncio
    async def test_get_output_status(self, authed_mock):
        authed_mock.get(
            API + "status-output?auth=tok",
            payload={"outputs": []},
        )
        async with CfgmgrClient(BASE) as panel:
            await panel.login("111111")
            result = await panel.get_output_status()
            assert result["outputs"] == []

    @pytest.mark.asyncio
    async def test_get_time(self, authed_mock):
        authed_mock.get(
            API + "get-time?auth=tok",
            payload={"time": "2027-01-01 12:00:00"},
        )
        async with CfgmgrClient(BASE) as panel:
            await panel.login("111111")
            result = await panel.get_time()
            assert "time" in result

    @pytest.mark.asyncio
    async def test_get_device_data(self, authed_mock):
        authed_mock.get(
            API + "get-device-data?auth=tok",
            payload={"model": "u1068", "version": "1.2.3"},
        )
        async with CfgmgrClient(BASE) as panel:
            await panel.login("111111")
            result = await panel.get_device_data()
            assert result["model"] == "u1068"


class TestCfgmgrCommands:
    @pytest.fixture
    def authed_mock(self, mock_aiohttp):
        mock_aiohttp.get(
            API + "login2?password=111111",
            payload={"auth": "tok"},
        )
        return mock_aiohttp

    @pytest.mark.asyncio
    async def test_arm_sector(self, authed_mock):
        authed_mock.get(
            API + "insert-sector?sector=1&auth=tok",
            payload={"result": "ok"},
        )
        async with CfgmgrClient(BASE) as panel:
            await panel.login("111111")
            result = await panel.arm_sector(1)
            assert result["result"] == "ok"

    @pytest.mark.asyncio
    async def test_arm_all_sectors(self, authed_mock):
        authed_mock.get(
            API + "insert-all-sectors?auth=tok",
            payload={"result": "ok"},
        )
        async with CfgmgrClient(BASE) as panel:
            await panel.login("111111")
            result = await panel.arm_all_sectors()
            assert result["result"] == "ok"

    @pytest.mark.asyncio
    async def test_exclude_input(self, authed_mock):
        authed_mock.get(
            API + "exclude-input?input=5&auth=tok",
            payload={"result": "ok"},
        )
        async with CfgmgrClient(BASE) as panel:
            await panel.login("111111")
            result = await panel.exclude_input(5)
            assert result["result"] == "ok"

    @pytest.mark.asyncio
    async def test_silence_alarms(self, authed_mock):
        authed_mock.get(
            API + "silence-alarms?auth=tok",
            payload={"result": "ok"},
        )
        async with CfgmgrClient(BASE) as panel:
            await panel.login("111111")
            result = await panel.silence_alarms()
            assert result["result"] == "ok"

    @pytest.mark.asyncio
    async def test_reset_events(self, authed_mock):
        authed_mock.get(
            API + "reset-events?auth=tok",
            payload={"result": "ok"},
        )
        async with CfgmgrClient(BASE) as panel:
            await panel.login("111111")
            result = await panel.reset_events()
            assert result["result"] == "ok"


class TestCfgmgrEvents:
    @pytest.fixture
    def authed_mock(self, mock_aiohttp):
        mock_aiohttp.get(
            API + "login2?password=111111",
            payload={"auth": "tok"},
        )
        return mock_aiohttp

    @pytest.mark.asyncio
    async def test_get_events(self, authed_mock):
        authed_mock.get(
            API + "get-events?auth=tok",
            payload={"events": [{"id": 1, "type": "alarm"}]},
        )
        async with CfgmgrClient(BASE) as panel:
            await panel.login("111111")
            result = await panel.get_events()
            assert len(result["events"]) == 1

    @pytest.mark.asyncio
    async def test_get_current_events(self, authed_mock):
        authed_mock.get(
            API + "get-currentevents?auth=tok",
            payload={"events": []},
        )
        async with CfgmgrClient(BASE) as panel:
            await panel.login("111111")
            result = await panel.get_current_events()
            assert result["events"] == []

    @pytest.mark.asyncio
    async def test_get_last_events(self, authed_mock):
        authed_mock.get(
            API + "get-lastevents?auth=tok",
            payload={"events": [{"id": 1}]},
        )
        async with CfgmgrClient(BASE) as panel:
            await panel.login("111111")
            result = await panel.get_last_events()
            assert len(result["events"]) == 1


class TestCfgmgrDomotics:
    @pytest.fixture
    def authed_mock(self, mock_aiohttp):
        mock_aiohttp.get(
            API + "login2?password=111111",
            payload={"auth": "tok"},
        )
        return mock_aiohttp

    @pytest.mark.asyncio
    async def test_get_domo_data(self, authed_mock):
        authed_mock.get(
            API + "get-domo-data?auth=tok",
            payload={"domo": []},
        )
        async with CfgmgrClient(BASE) as panel:
            await panel.login("111111")
            result = await panel.get_domo_data()
            assert result["domo"] == []


class TestCfgmgrTemporaryCodes:
    @pytest.fixture
    def authed_mock(self, mock_aiohttp):
        mock_aiohttp.get(
            API + "login2?password=111111",
            payload={"auth": "tok"},
        )
        return mock_aiohttp

    @pytest.mark.asyncio
    async def test_list_temporary_codes(self, authed_mock):
        authed_mock.get(
            API + "list-temporary-code?auth=tok",
            payload={"codes": []},
        )
        async with CfgmgrClient(BASE) as panel:
            await panel.login("111111")
            result = await panel.list_temporary_codes()
            assert result["codes"] == []


class TestCfgmgrLogout:
    @pytest.mark.asyncio
    async def test_logout(self, mock_aiohttp):
        mock_aiohttp.get(
            API + "login2?password=111111",
            payload={"auth": "tok"},
        )
        mock_aiohttp.get(
            API + "logout?auth=tok",
            payload={"result": "ok"},
        )
        async with CfgmgrClient(BASE) as panel:
            await panel.login("111111")
            assert panel.is_authenticated
            await panel.logout()
            assert not panel.is_authenticated
