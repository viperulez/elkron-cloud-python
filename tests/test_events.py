"""Tests for binary event protocol parser (model 1068)."""

import struct

import pytest

from elkron_cloud.events import (
    ICONE_RECORD_SIZE,
    STORICO_RECORD_SIZE,
    parse_icone,
    parse_icone_event,
    parse_storico,
    parse_storico_event,
)
from elkron_cloud.models import (
    DeviceTypeCode,
    EventCategory,
    EventCode,
    EventPhase,
)


def _make_storico(
    timestamp: int = 1735689600,
    code: int = 21,
    sector_mask: int = 0x0001,
    phase: int = 1,
    phys_addr: int = 5,
    dev_type: int = 0,
    detector: int = 0,
    dev_num: int = 1,
    user: int = 2,
    extra: bytes = b"\x00\x00\x00\x00",
) -> bytes:
    """Build a 17-byte storico record."""
    buf = struct.pack("<I", timestamp)
    buf += bytes([code])
    buf += struct.pack("<H", sector_mask)
    buf += bytes([phase, phys_addr, dev_type, detector, dev_num, user])
    buf += extra
    assert len(buf) == STORICO_RECORD_SIZE
    return buf


def _make_icone(
    timestamp: int = 1735689600,
    code: int = 8,
    sector_mask: int = 0x0003,
    phase: int = 0,
    phys_addr: int = 1,
    dev_type: int = 0,
    detector: int = 0,
    dev_num: int = 3,
    extra: bytes = b"\x00\x00\x00",
) -> bytes:
    """Build a 15-byte icone record."""
    buf = struct.pack("<I", timestamp)
    buf += bytes([code])
    buf += struct.pack("<H", sector_mask)
    buf += bytes([phase, phys_addr, dev_type, detector, dev_num])
    buf += extra
    assert len(buf) == ICONE_RECORD_SIZE
    return buf


class TestParseStoricoEvent:
    def test_basic_alarm(self):
        data = _make_storico(
            timestamp=1735689600,
            code=EventCode.E_ALL_ISTANTANEO,
            sector_mask=0x0005,
            phase=1,
            phys_addr=10,
            dev_type=DeviceTypeCode.CENTRAL_UNIT,
            dev_num=1,
            user=3,
        )
        evt = parse_storico_event(data)
        assert evt.timestamp == 1735689600
        assert evt.code == EventCode.E_ALL_ISTANTANEO
        assert evt.category == EventCategory.INTRUSIONE
        assert evt.phase == EventPhase.START
        assert evt.sectors.active_sectors == [1, 3]
        assert evt.physical_address == 10
        assert evt.device_type == DeviceTypeCode.CENTRAL_UNIT
        assert evt.device_number == 1
        assert evt.user == 3
        assert len(evt.raw_bytes) == STORICO_RECORD_SIZE

    def test_tamper_event(self):
        data = _make_storico(code=EventCode.E_PHY_TAMPER, phase=1)
        evt = parse_storico_event(data)
        assert evt.code == EventCode.E_PHY_TAMPER
        assert evt.category == EventCategory.MANOMISSIONE

    def test_battery_event(self):
        data = _make_storico(code=EventCode.E_ST_BATTERIA, phase=2)
        evt = parse_storico_event(data)
        assert evt.code == EventCode.E_ST_BATTERIA
        assert evt.category == EventCategory.BATTERIA
        assert evt.phase == EventPhase.STOP

    def test_system_event(self):
        data = _make_storico(code=EventCode.E_RESET_SYS)
        evt = parse_storico_event(data)
        assert evt.category == EventCategory.SISTEMA

    def test_maintenance_event(self):
        data = _make_storico(code=EventCode.E_MANUTENZIONE)
        evt = parse_storico_event(data)
        assert evt.category == EventCategory.MANUTENZIONE

    def test_coercion_event(self):
        data = _make_storico(code=EventCode.E_ALL_COERCIZIONE)
        evt = parse_storico_event(data)
        assert evt.category == EventCategory.COERCIZIONE

    def test_input_isolation(self):
        data = _make_storico(code=EventCode.E_ISOLAMENTO_INPUT)
        evt = parse_storico_event(data)
        assert evt.category == EventCategory.ISOLAMENTO_INPUT

    def test_unknown_code(self):
        data = _make_storico(code=200)
        evt = parse_storico_event(data)
        assert evt.code == 200
        assert evt.code_name == "UNKNOWN_200"

    def test_all_sectors_armed(self):
        data = _make_storico(sector_mask=0xFFFF)
        evt = parse_storico_event(data)
        assert evt.sectors.active_sectors == list(range(1, 17))

    def test_no_sectors(self):
        data = _make_storico(sector_mask=0x0000)
        evt = parse_storico_event(data)
        assert evt.sectors.active_sectors == []

    def test_device_types(self):
        for dt in [0, 16, 64, 161, 163, 255]:
            data = _make_storico(dev_type=dt)
            evt = parse_storico_event(data)
            assert evt.device_type == dt or isinstance(evt.device_type, DeviceTypeCode)

    def test_too_short_raises(self):
        with pytest.raises(ValueError, match="Not enough data"):
            parse_storico_event(b"\x00" * 10)

    def test_offset(self):
        padding = b"\xFF" * 5
        data = padding + _make_storico(timestamp=42)
        evt = parse_storico_event(data, offset=5)
        assert evt.timestamp == 42


class TestParseIconeEvent:
    def test_basic(self):
        data = _make_icone(
            timestamp=1735689600,
            code=EventCode.E_STATO_INGRESSO,
            sector_mask=0x0003,
            phys_addr=1,
            dev_num=3,
        )
        evt = parse_icone_event(data)
        assert evt.timestamp == 1735689600
        assert evt.code == EventCode.E_STATO_INGRESSO
        assert evt.category == EventCategory.STATO_ZONE
        assert evt.sectors.active_sectors == [1, 2]
        assert evt.device_number == 3

    def test_too_short_raises(self):
        with pytest.raises(ValueError, match="Not enough data"):
            parse_icone_event(b"\x00" * 5)


class TestParseBatch:
    def test_parse_storico_multiple(self):
        records = (
            _make_storico(timestamp=100, code=EventCode.E_PHY_TAMPER)
            + _make_storico(timestamp=200, code=EventCode.E_ALL_ISTANTANEO)
            + _make_storico(timestamp=300, code=EventCode.E_ST_SETT)
        )
        events = parse_storico(records)
        assert len(events) == 3
        assert events[0].timestamp == 100
        assert events[1].timestamp == 200
        assert events[2].timestamp == 300
        assert events[0].code == EventCode.E_PHY_TAMPER
        assert events[1].code == EventCode.E_ALL_ISTANTANEO
        assert events[2].code == EventCode.E_ST_SETT

    def test_parse_storico_trailing_bytes(self):
        records = _make_storico() + b"\x00" * 5
        events = parse_storico(records)
        assert len(events) == 1

    def test_parse_storico_empty(self):
        assert parse_storico(b"") == []

    def test_parse_icone_multiple(self):
        records = (
            _make_icone(timestamp=100, code=EventCode.E_STATO_INGRESSO)
            + _make_icone(timestamp=200, code=EventCode.E_STATO_USCITA)
        )
        events = parse_icone(records)
        assert len(events) == 2
        assert events[0].code == EventCode.E_STATO_INGRESSO
        assert events[1].code == EventCode.E_STATO_USCITA

    def test_parse_icone_empty(self):
        assert parse_icone(b"") == []


class TestAllEventCodes:
    """Verify every EventCode has a valid category mapping."""

    def test_all_codes_mapped(self):
        from elkron_cloud.models import EVENT_CODE_CATEGORIES

        for code in EventCode:
            assert code in EVENT_CODE_CATEGORIES, f"{code.name} not in category map"
            cat = EVENT_CODE_CATEGORIES[code]
            assert isinstance(cat, EventCategory)

    def test_category_enum_completeness(self):
        categories_used = set(EventCategory)
        categories_referenced = set()
        from elkron_cloud.models import EVENT_CODE_CATEGORIES
        for cat in EVENT_CODE_CATEGORIES.values():
            categories_referenced.add(cat)
        unreferenced = categories_used - categories_referenced - {EventCategory.NA}
        assert unreferenced == set(), f"Unreferenced categories: {unreferenced}"
