"""Tests for data models and enums."""

import pytest

from elkron_cloud.models import (
    AlarmModel,
    Control,
    ControlType,
    DetectorType,
    Device,
    DeviceType,
    DeviceTypeCode,
    Event,
    EventCategory,
    EventCode,
    EventPhase,
    FaultCode,
    IntrusionStatus,
    PanelEvent,
    Place,
    Scenario,
    ScenarioTrigger,
    SectorMask,
    SharedDevice,
    Site,
    SiteConfig,
    SwitchStatus,
    create_uid,
    create_wpa2_password,
    EVENT_CODE_CATEGORIES,
)


class TestEnums:
    def test_intrusion_status_values(self):
        assert IntrusionStatus.DISABLED == "DISABLED"
        assert IntrusionStatus.PROTECTED == "PROTECTED"
        assert IntrusionStatus.ALARM == "ALARM"
        assert IntrusionStatus.UNKNOWN == "UNKNOWN"
        assert IntrusionStatus.PARTIALLY_PROTECTED == "PARTIALLY_PROTECTED"

    def test_switch_status_values(self):
        assert SwitchStatus.OFF == "OFF"
        assert SwitchStatus.ON == "ON"
        assert SwitchStatus.PARTIALLY_ON == "PARTIALLY_ON"
        assert SwitchStatus.ALARM == "ALARM"

    def test_device_type_intrusion(self):
        assert DeviceType.BURGSYS.is_intrusion
        assert DeviceType.U1061.is_intrusion
        assert DeviceType.U1067.is_intrusion
        assert DeviceType.U1068.is_intrusion
        assert not DeviceType.TLC.is_intrusion
        assert not DeviceType.TLC_RS.is_intrusion
        assert not DeviceType.NVR_RS.is_intrusion
        assert not DeviceType.FIRE.is_intrusion

    def test_device_type_camera(self):
        assert DeviceType.TLC.is_camera
        assert DeviceType.TLC_CAY.is_camera
        assert DeviceType.TLC_RS.is_camera
        assert DeviceType.TLC_RS_9000.is_camera
        assert DeviceType.TLC_TUTK_80.is_camera
        assert not DeviceType.BURGSYS.is_camera
        assert not DeviceType.NVR_RS.is_camera

    def test_device_type_nvr(self):
        assert DeviceType.NVR_RS.is_nvr
        assert DeviceType.NVR_RS_9000.is_nvr
        assert DeviceType.NVR_RS2_9000.is_nvr
        assert DeviceType.NVR_TUTK_9000.is_nvr
        assert not DeviceType.TLC.is_nvr
        assert not DeviceType.BURGSYS.is_nvr

    def test_event_code_ordinals(self):
        assert EventCode.E_PHY_TAMPER == 0
        assert EventCode.E_ST_BATTERIA == 2
        assert EventCode.E_ALL_ISTANTANEO == 21
        assert EventCode.E_ST_SETT == 65
        assert EventCode.E_ISOLAMENTO_INPUT == 80

    def test_event_categories_complete(self):
        for code in EventCode:
            assert code in EVENT_CODE_CATEGORIES, f"Missing category for {code.name}"

    def test_device_type_code_values(self):
        assert DeviceTypeCode.CENTRAL_UNIT == 0
        assert DeviceTypeCode.KEYPADS == 16
        assert DeviceTypeCode.GSM_MODULE == 161
        assert DeviceTypeCode.WROOM == 163
        assert DeviceTypeCode.INVALID == 255

    def test_detector_types(self):
        assert DetectorType.PIR == "PIR"
        assert DetectorType.SMOKE_DETECTOR == "smoke_detector"
        assert DetectorType.DC600 == "DC600"

    def test_fault_codes(self):
        assert FaultCode.BATTERY_FAILURE == "EVENT_ST_BATTERIA_FAILURE"
        assert FaultCode.GUASTO_GSM == "EVENT_ST_GUASTO_GSM"
        assert FaultCode.GUASTO_IP == "EVENT_ST_GUASTO_IP"

    def test_alarm_models(self):
        assert AlarmModel.U1061 == "u1061"
        assert AlarmModel.U1067 == "u1067"
        assert AlarmModel.U1068 == "u1068"

    def test_control_types(self):
        assert ControlType.CAMERA == "camera"
        assert ControlType.SECURITY_SECTOR == "security_sector"
        assert ControlType.SIREN == "siren"

    def test_event_phase(self):
        assert EventPhase.NA == "N_A"
        assert EventPhase.START == "EVENT_START"
        assert EventPhase.STOP == "EVENT_STOP"


class TestSite:
    def test_from_dict_basic(self):
        data = {"id": 42, "name": "Casa", "isOwned": True, "lastUpdated": "2027-01-01"}
        site = Site.from_dict(data)
        assert site.id == 42
        assert site.name == "Casa"
        assert site.is_owned is True
        assert site.last_updated == "2027-01-01"
        assert site.raw == data

    def test_from_dict_defaults(self):
        site = Site.from_dict({})
        assert site.id == 0
        assert site.name == ""
        assert site.is_owned is True
        assert site.config is None


class TestDevice:
    def test_from_dict(self):
        data = {
            "uid": "URMI1234567890ABCDEF",
            "name": "Centrale",
            "type": "1068",
            "owner": "user@test.com",
            "pwd": "111111",
            "controls": [{"controlID": "c1", "name": "Settore 1", "type": "security_sector"}],
            "attributes": {"model": "u1068"},
        }
        dev = Device.from_dict(data)
        assert dev.uid == "URMI1234567890ABCDEF"
        assert dev.type == "1068"
        assert dev.password == "111111"
        assert dev.device_type == DeviceType.U1068
        assert dev.is_intrusion is True
        assert len(dev.controls) == 1
        assert dev.controls[0].control_id == "c1"

    def test_device_type_unknown(self):
        dev = Device.from_dict({"type": "unknown_type"})
        assert dev.device_type is None
        assert dev.is_intrusion is False


class TestControl:
    def test_from_dict(self):
        data = {
            "controlID": "ctrl-001",
            "name": "Zona Giorno",
            "type": "security_sector",
            "idx": 1,
            "sortOrder": 3,
            "placeId": "p1",
            "ownerId": "o1",
            "status": "ON",
        }
        ctrl = Control.from_dict(data)
        assert ctrl.control_id == "ctrl-001"
        assert ctrl.name == "Zona Giorno"
        assert ctrl.type == "security_sector"
        assert ctrl.idx == 1
        assert ctrl.sort_order == 3
        assert ctrl.status == "ON"


class TestPlace:
    def test_from_dict(self):
        data = {"placeId": "p1", "name": "Piano Terra", "alarm": True}
        place = Place.from_dict(data)
        assert place.place_id == "p1"
        assert place.name == "Piano Terra"
        assert place.alarm is True


class TestScenario:
    def test_from_dict_with_triggers(self):
        data = {
            "idScenario": "s1",
            "name": "Notte",
            "andOr": "and",
            "controls": [],
            "triggers": [
                {
                    "type": "geoloc",
                    "lat": 45.06,
                    "lng": 7.68,
                    "radius": 100.0,
                    "active": True,
                }
            ],
        }
        sc = Scenario.from_dict(data)
        assert sc.id == "s1"
        assert sc.name == "Notte"
        assert len(sc.triggers) == 1
        assert sc.triggers[0].type == "geoloc"
        assert sc.triggers[0].lat == 45.06
        assert sc.triggers[0].active is True


class TestEvent:
    def test_from_dict(self):
        data = {
            "id": "evt-1",
            "siteId": "42",
            "uid": "URMI123",
            "title": "Allarme intrusione",
            "eventType": "intrusion",
            "isPush": True,
            "read": False,
        }
        evt = Event.from_dict(data)
        assert evt.id == "evt-1"
        assert evt.title == "Allarme intrusione"
        assert evt.is_push is True
        assert evt.read is False


class TestSharedDevice:
    def test_from_dict(self):
        data = {
            "guestName": "guest@test.com",
            "ownerName": "owner@test.com",
            "pending": True,
            "type": "1068",
            "uid": "URMI123",
        }
        sd = SharedDevice.from_dict(data)
        assert sd.guest_name == "guest@test.com"
        assert sd.pending is True


class TestSiteConfig:
    def test_from_dict(self):
        data = {
            "devices": [{"uid": "d1", "type": "1068"}],
            "places": [{"placeId": "p1", "name": "Sala"}],
            "scenarios": [{"idScenario": "s1", "name": "Notte"}],
        }
        cfg = SiteConfig.from_dict(data)
        assert len(cfg.devices) == 1
        assert len(cfg.places) == 1
        assert len(cfg.scenarios) == 1
        assert cfg.devices[0].uid == "d1"


class TestSectorMask:
    def test_from_bytes(self):
        data = bytes([0b00000101, 0b00000000])
        mask = SectorMask.from_bytes(data)
        assert mask.sectors[0] is True
        assert mask.sectors[1] is False
        assert mask.sectors[2] is True
        assert mask.active_sectors == [1, 3]

    def test_from_bytes_all_on(self):
        data = bytes([0xFF, 0xFF])
        mask = SectorMask.from_bytes(data)
        assert mask.active_sectors == list(range(1, 17))

    def test_from_bytes_empty(self):
        data = bytes([0x00, 0x00])
        mask = SectorMask.from_bytes(data)
        assert mask.active_sectors == []

    def test_from_bytes_short(self):
        mask = SectorMask.from_bytes(b"\x00")
        assert mask.active_sectors == []


class TestPanelEvent:
    def test_datetime_conversion(self):
        evt = PanelEvent(timestamp=1735689600)
        dt = evt.datetime
        assert dt is not None
        assert dt.year == 2025

    def test_datetime_zero(self):
        evt = PanelEvent(timestamp=0)
        assert evt.datetime is None

    def test_code_name_known(self):
        evt = PanelEvent(code=EventCode.E_ALL_ISTANTANEO)
        assert evt.code_name == "E_ALL_ISTANTANEO"

    def test_code_name_unknown(self):
        evt = PanelEvent(code=255)
        assert evt.code_name == "UNKNOWN_255"

    def test_category_name(self):
        evt = PanelEvent(category=EventCategory.INTRUSIONE)
        assert evt.category_name == "E_TYPE_INTRUSIONE"


class TestUIDGeneration:
    def test_u1068_example(self):
        uid = create_uid("U1068-01A2B3")
        assert uid.startswith("URMI")
        assert "01A2B3" in uid

    def test_efap_prefix(self):
        uid = create_uid("EFAP-0A0B0C")
        assert uid.startswith("ELKF")
        assert "0A0B0C" in uid

    def test_u1043_prefix(self):
        uid = create_uid("U1043-AABBCC")
        assert uid.startswith("URMF")
        assert "AABBCC" in uid

    def test_u1068_scrambling(self):
        uid = create_uid("U1068-01A2B3")
        serial_int = int("01A2B3", 16)
        product = serial_int * 596
        digits = str(product).zfill(10)
        order = [6, 4, 7, 8, 1, 9, 0, 2, 3, 5]
        scrambled = "".join(digits[i] for i in order)
        assert uid == f"URMI{scrambled}01A2B3"

    def test_invalid_ssid_raises(self):
        with pytest.raises(ValueError):
            create_uid("INVALID")


class TestWPA2Generation:
    def test_u1068_example(self):
        pwd = create_wpa2_password("U1068-01A2B3")
        serial_int = int("01A2B3", 16)
        product = serial_int * 596
        digits = str(product).zfill(10)
        assert pwd == f"Int${digits}_Urm!001EE0"

    def test_efap_password(self):
        pwd = create_wpa2_password("EFAP-0A0B0C")
        assert pwd.startswith("Fire$")
        assert pwd.endswith("_Elk!001EE0")

    def test_u1043_password(self):
        pwd = create_wpa2_password("U1043-AABBCC")
        assert pwd.startswith("Fire$")
        assert pwd.endswith("_Urm!001EE0")

    def test_documented_example(self):
        """Verify the example from RE documentation."""
        pwd = create_wpa2_password("U1068-01A2B3")
        assert "Int$" in pwd
        assert "_Urm!001EE0" in pwd
        serial_int = 0x01A2B3
        assert serial_int == 107187
        product = 107187 * 596
        assert product == 63883452
        digits = str(product).zfill(10)
        assert digits == "0063883452"
        assert pwd == "Int$0063883452_Urm!001EE0"

    def test_invalid_ssid_raises(self):
        with pytest.raises(ValueError):
            create_wpa2_password("NOFORMAT")
