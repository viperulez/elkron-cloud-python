"""Binary event protocol parser for Elkron 1068 alarm panels.

Parses binary event records (storico 17 bytes, icone 15 bytes) from the
panel's event log. Byte order is little-endian throughout.
"""

from __future__ import annotations

import struct

from .models import (
    EVENT_CODE_CATEGORIES,
    DeviceTypeCode,
    EventCategory,
    EventCode,
    EventPhase,
    PanelEvent,
    SectorMask,
)

STORICO_RECORD_SIZE = 17
ICONE_RECORD_SIZE = 15


def _unsigned_int_le(data: bytes, offset: int = 0) -> int:
    """Read unsigned 32-bit little-endian integer."""
    return struct.unpack_from("<I", data, offset)[0]


def _unsigned_short_le(data: bytes, offset: int = 0) -> int:
    """Read unsigned 16-bit little-endian integer."""
    return struct.unpack_from("<H", data, offset)[0]


def _parse_event_code(ordinal: int) -> EventCode | int:
    try:
        return EventCode(ordinal)
    except ValueError:
        return ordinal


def _parse_device_type(value: int) -> DeviceTypeCode | int:
    try:
        return DeviceTypeCode(value)
    except ValueError:
        return value


def _parse_phase(value: int) -> EventPhase:
    if value == 1:
        return EventPhase.START
    if value == 2:
        return EventPhase.STOP
    return EventPhase.NA


def parse_storico_event(data: bytes, offset: int = 0) -> PanelEvent:
    """Parse a single 17-byte storico (history) record.

    Layout:
        [0:4]  timestamp (uint32 LE, Unix epoch)
        [4]    message code (enum ordinal)
        [5:7]  sector bitmask (uint16 LE, 16 sectors)
        [7]    phase (0=N/A, 1=start, 2=stop)
        [8]    physical address
        [9]    device type (TipoDevice ordinal)
        [10]   detector type ID
        [11]   device number
        [12]   user
        [13:17] extra data (event-specific)
    """
    if len(data) < offset + STORICO_RECORD_SIZE:
        raise ValueError(
            f"Not enough data for storico record: need {STORICO_RECORD_SIZE} bytes, "
            f"have {len(data) - offset}"
        )

    raw = data[offset : offset + STORICO_RECORD_SIZE]
    timestamp = _unsigned_int_le(raw, 0)
    code_ordinal = raw[4]
    code = _parse_event_code(code_ordinal)
    sectors = SectorMask.from_bytes(raw, 5)
    phase = _parse_phase(raw[7])
    phys_addr = raw[8]
    dev_type = _parse_device_type(raw[9])
    detector = raw[10]
    dev_num = raw[11]
    user = raw[12]

    category = EVENT_CODE_CATEGORIES.get(
        code if isinstance(code, EventCode) else EventCode(0),
        EventCategory.NA,
    )

    return PanelEvent(
        timestamp=timestamp,
        code=code,
        category=category,
        phase=phase,
        sectors=sectors,
        device_type=dev_type,
        detector_type=str(detector),
        device_number=dev_num,
        physical_address=phys_addr,
        user=user,
        extra={"raw_extra": raw[13:17].hex()},
        raw_bytes=raw,
    )


def parse_icone_event(data: bytes, offset: int = 0) -> PanelEvent:
    """Parse a single 15-byte icone (icon/status) record.

    Layout:
        [0:4]  timestamp (uint32 LE, Unix epoch)
        [4]    message code (enum ordinal)
        [5:7]  sector bitmask (uint16 LE, 16 sectors)
        [7]    phase
        [8]    physical address
        [9]    device type
        [10]   detector type ID
        [11]   device number
        [12:15] extra data
    """
    if len(data) < offset + ICONE_RECORD_SIZE:
        raise ValueError(
            f"Not enough data for icone record: need {ICONE_RECORD_SIZE} bytes, "
            f"have {len(data) - offset}"
        )

    raw = data[offset : offset + ICONE_RECORD_SIZE]
    timestamp = _unsigned_int_le(raw, 0)
    code_ordinal = raw[4]
    code = _parse_event_code(code_ordinal)
    sectors = SectorMask.from_bytes(raw, 5)
    phase = _parse_phase(raw[7])
    phys_addr = raw[8]
    dev_type = _parse_device_type(raw[9])
    detector = raw[10]
    dev_num = raw[11]

    category = EVENT_CODE_CATEGORIES.get(
        code if isinstance(code, EventCode) else EventCode(0),
        EventCategory.NA,
    )

    return PanelEvent(
        timestamp=timestamp,
        code=code,
        category=category,
        phase=phase,
        sectors=sectors,
        device_type=dev_type,
        detector_type=str(detector),
        device_number=dev_num,
        physical_address=phys_addr,
        extra={"raw_extra": raw[12:15].hex()},
        raw_bytes=raw,
    )


def parse_storico(data: bytes) -> list[PanelEvent]:
    """Parse a buffer of storico (17-byte) event records."""
    events = []
    offset = 0
    while offset + STORICO_RECORD_SIZE <= len(data):
        events.append(parse_storico_event(data, offset))
        offset += STORICO_RECORD_SIZE
    return events


def parse_icone(data: bytes) -> list[PanelEvent]:
    """Parse a buffer of icone (15-byte) event records."""
    events = []
    offset = 0
    while offset + ICONE_RECORD_SIZE <= len(data):
        events.append(parse_icone_event(data, offset))
        offset += ICONE_RECORD_SIZE
    return events
