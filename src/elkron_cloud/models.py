"""Data models for Elkron/URMET cloud API responses."""

from __future__ import annotations

import struct
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum, IntEnum
from typing import Any


# --- Enums ---


class IntrusionStatus(str, Enum):
    DISABLED = "DISABLED"
    PARTIALLY_PROTECTED = "PARTIALLY_PROTECTED"
    PROTECTED = "PROTECTED"
    ALARM = "ALARM"
    UNKNOWN = "UNKNOWN"


class SwitchStatus(str, Enum):
    OFF = "OFF"
    PARTIALLY_ON = "PARTIALLY_ON"
    ON = "ON"
    ALARM = "ALARM"


class DeviceType(str, Enum):
    BURGSYS = "burgsys"
    U1061 = "1061"
    U1067 = "1067"
    U1068 = "1068"
    TLC = "tlc"
    TLC_CAY = "tlc-cay"
    TLC_RS = "tlc-rs"
    TLC_RS_9000 = "tlc-rs-9000"
    TLC_RS_80 = "tlc-rs-80"
    TLC_RS2_80 = "tlc-rs2-80"
    TLC_RS2_9000 = "tlc-rs2-9000"
    TLC_TUTK_80 = "tlc-tutk-80"
    TLC_TUTK_9000 = "tlc-tutk-9000"
    NVR_RS = "nvr-rs"
    NVR_RS_9000 = "nvr-rs-9000"
    NVR_RS2_9000 = "nvr-rs2-9000"
    NVR_TUTK_9000 = "nvr-tutk-9000"
    FIRE = "fire"

    @property
    def is_intrusion(self) -> bool:
        return self in (
            DeviceType.BURGSYS,
            DeviceType.U1061,
            DeviceType.U1067,
            DeviceType.U1068,
        )

    @property
    def is_camera(self) -> bool:
        return self.value.startswith("tlc")

    @property
    def is_nvr(self) -> bool:
        return self.value.startswith("nvr")


class AlarmModel(str, Enum):
    U1061 = "u1061"
    U1067 = "u1067"
    U1068 = "u1068"


class ControlType(str, Enum):
    CAMERA = "camera"
    CAMERA_DIGITAL_OUTPUT = "camera_digital_output"
    CAMERA_DIGITAL_INPUT = "camera_digital_input"
    SECURITY_DIGITAL_OUTPUT = "security_digital_output"
    SECURITY_DIGITAL_INPUT = "security_digital_input"
    SECURITY_SECTOR = "security_sector"
    SECURITY_SYSTEM = "security_system"
    FIRE_SYSTEM = "fire_system"
    SWITCH = "switch"
    DIMMER = "dimmer"
    SIREN = "siren"
    SHUTTER = "shutter"


# --- Binary event protocol enums (model 1068) ---


class EventCode(IntEnum):
    E_PHY_TAMPER = 0
    E_IN_24H = 1
    E_ST_BATTERIA = 2
    E_ST_RETE = 3
    E_RESET_SYS = 4
    E_ST_GUASTO = 5
    E_ERR_CON = 6
    E_ANOMALIA_BUS = 7
    E_STATO_INGRESSO = 8
    E_STATO_USCITA = 9
    E_STATO_MANOMISSIONE = 10
    E_TELECOMANDO = 11
    E_SCADENZA_SIM = 12
    E_STOP_SYS = 17
    E_ALL_ISTANTANEO = 21
    E_ALL_RITARDATO = 22
    E_ALL_P_RITARDATO = 23
    E_ALL_ULTIMA_USCITA = 24
    E_ALL_PREALLARME = 25
    E_ALL_SABOTAGGIO = 29
    E_ALL_ANTILADRO = 31
    E_ALL_TECNOLOGICO = 34
    E_ALL_TECN_TEMPORIZZATO = 35
    E_ALL_SOCCORSO = 36
    E_ALL_GUASTO_RIVELATORI = 37
    E_ALL_GUASTO_SIRENE = 38
    E_RESULT_UPGRADE = 39
    E_UPDATE_FW = 40
    E_APRI_PORTA = 42
    E_CHIME_GONG = 52
    E_LUCE_CORTESIA = 53
    E_CMD_PO = 58
    E_RESET_PROG_PAR = 59
    E_RESET_PROG_TOT = 60
    E_DATA_ORA = 61
    E_MANUTENZIONE = 62
    E_BACKUP_PROG = 63
    E_RESTORE_PROG = 64
    E_ST_SETT = 65
    E_BLOCCO_ATT = 66
    E_ATT_SETT_FORZATA = 67
    E_STATO_COD = 68
    E_CANCELLAZIONE_CHIAVE = 69
    E_ACQUISIZIONE_CHIAVE = 70
    E_INIBIZIONE_BLOCCO_ATTIVAZIONE = 71
    E_CAUSA_BLOCCO_ATTIVAZIONE = 72
    E_JAMMING_RADIO = 73
    E_FALSO_CODICE = 74
    E_ALL_COERCIZIONE = 75
    E_CICLI_ALLARME = 76
    E_CTRL_ACCESSI = 77
    E_COD_VALIDO = 78
    E_INIBIZIONE = 79
    E_ISOLAMENTO_INPUT = 80


class EventCategory(str, Enum):
    COERCIZIONE = "E_TYPE_COERCIZIONE"
    INTRUSIONE = "E_TYPE_INTRUSIONE"
    PREALLARME = "E_TYPE_PREALLARME"
    STATO_ZONE = "E_TYPE_STATO_ZONE"
    MANOMISSIONE = "E_TYPE_MANOMISSIONE"
    FALSO_CODICE = "E_TYPE_FALSO_CODICE"
    SOCCORSO = "E_TYPE_SOCCORSO"
    GUASTI = "E_TYPE_GUASTI"
    RETE = "E_TYPE_RETE"
    BATTERIA = "E_TYPE_BATTERIA"
    MANUTENZIONE = "E_TYPE_MANUTENZIONE"
    ISOLAMENTO_INPUT = "E_TYPE_ISOLAMENTO_INPUT"
    TECNOLOGICO = "E_TYPE_TECNOLOGICO"
    SCADENZA_SIM = "E_TYPE_SCADENZA_SIM"
    SISTEMA = "E_TYPE_SISTEMA"
    NA = "E_TYPE_NA"


EVENT_CODE_CATEGORIES: dict[EventCode, EventCategory] = {
    EventCode.E_PHY_TAMPER: EventCategory.MANOMISSIONE,
    EventCode.E_IN_24H: EventCategory.MANOMISSIONE,
    EventCode.E_ST_BATTERIA: EventCategory.BATTERIA,
    EventCode.E_ST_RETE: EventCategory.RETE,
    EventCode.E_RESET_SYS: EventCategory.SISTEMA,
    EventCode.E_ST_GUASTO: EventCategory.GUASTI,
    EventCode.E_ERR_CON: EventCategory.SISTEMA,
    EventCode.E_ANOMALIA_BUS: EventCategory.SISTEMA,
    EventCode.E_STATO_INGRESSO: EventCategory.STATO_ZONE,
    EventCode.E_STATO_USCITA: EventCategory.STATO_ZONE,
    EventCode.E_STATO_MANOMISSIONE: EventCategory.MANOMISSIONE,
    EventCode.E_TELECOMANDO: EventCategory.MANUTENZIONE,
    EventCode.E_SCADENZA_SIM: EventCategory.SCADENZA_SIM,
    EventCode.E_STOP_SYS: EventCategory.SISTEMA,
    EventCode.E_ALL_ISTANTANEO: EventCategory.INTRUSIONE,
    EventCode.E_ALL_RITARDATO: EventCategory.INTRUSIONE,
    EventCode.E_ALL_P_RITARDATO: EventCategory.INTRUSIONE,
    EventCode.E_ALL_ULTIMA_USCITA: EventCategory.INTRUSIONE,
    EventCode.E_ALL_PREALLARME: EventCategory.PREALLARME,
    EventCode.E_ALL_SABOTAGGIO: EventCategory.INTRUSIONE,
    EventCode.E_ALL_ANTILADRO: EventCategory.INTRUSIONE,
    EventCode.E_ALL_TECNOLOGICO: EventCategory.TECNOLOGICO,
    EventCode.E_ALL_TECN_TEMPORIZZATO: EventCategory.TECNOLOGICO,
    EventCode.E_ALL_SOCCORSO: EventCategory.SOCCORSO,
    EventCode.E_ALL_GUASTO_RIVELATORI: EventCategory.GUASTI,
    EventCode.E_ALL_GUASTO_SIRENE: EventCategory.GUASTI,
    EventCode.E_RESULT_UPGRADE: EventCategory.MANUTENZIONE,
    EventCode.E_UPDATE_FW: EventCategory.MANUTENZIONE,
    EventCode.E_APRI_PORTA: EventCategory.MANUTENZIONE,
    EventCode.E_CHIME_GONG: EventCategory.NA,
    EventCode.E_LUCE_CORTESIA: EventCategory.NA,
    EventCode.E_CMD_PO: EventCategory.MANUTENZIONE,
    EventCode.E_RESET_PROG_PAR: EventCategory.MANUTENZIONE,
    EventCode.E_RESET_PROG_TOT: EventCategory.MANUTENZIONE,
    EventCode.E_DATA_ORA: EventCategory.MANUTENZIONE,
    EventCode.E_MANUTENZIONE: EventCategory.MANUTENZIONE,
    EventCode.E_BACKUP_PROG: EventCategory.MANUTENZIONE,
    EventCode.E_RESTORE_PROG: EventCategory.MANUTENZIONE,
    EventCode.E_ST_SETT: EventCategory.STATO_ZONE,
    EventCode.E_BLOCCO_ATT: EventCategory.STATO_ZONE,
    EventCode.E_ATT_SETT_FORZATA: EventCategory.STATO_ZONE,
    EventCode.E_STATO_COD: EventCategory.MANUTENZIONE,
    EventCode.E_CANCELLAZIONE_CHIAVE: EventCategory.MANUTENZIONE,
    EventCode.E_ACQUISIZIONE_CHIAVE: EventCategory.MANUTENZIONE,
    EventCode.E_INIBIZIONE_BLOCCO_ATTIVAZIONE: EventCategory.MANUTENZIONE,
    EventCode.E_CAUSA_BLOCCO_ATTIVAZIONE: EventCategory.STATO_ZONE,
    EventCode.E_JAMMING_RADIO: EventCategory.SISTEMA,
    EventCode.E_FALSO_CODICE: EventCategory.FALSO_CODICE,
    EventCode.E_ALL_COERCIZIONE: EventCategory.COERCIZIONE,
    EventCode.E_CICLI_ALLARME: EventCategory.INTRUSIONE,
    EventCode.E_CTRL_ACCESSI: EventCategory.MANUTENZIONE,
    EventCode.E_COD_VALIDO: EventCategory.MANUTENZIONE,
    EventCode.E_INIBIZIONE: EventCategory.ISOLAMENTO_INPUT,
    EventCode.E_ISOLAMENTO_INPUT: EventCategory.ISOLAMENTO_INPUT,
}


class DeviceTypeCode(IntEnum):
    CENTRAL_UNIT = 0
    KEYPADS = 16
    KEYPADS_ACQUISITION = 32
    READER_INSERTER = 48
    EXPANSIONS = 64
    RADIO_EXPANSION_1 = 80
    RADIO_EXPANSION_2 = 96
    GSM_MODULE = 161
    PSTN_MODULE = 162
    WROOM = 163
    IT868_MODULE = 164
    TIME_SCHEDULER = 165
    INSTALLER_APP = 166
    INVALID = 255


class DetectorType(str, Enum):
    PIR = "PIR"
    PET_IMMUNE_PIR = "pet_immune_PIR"
    PET_IMMUNE_DUAL_PIR_OUTDOOR = "pet_immune_dual_PIR_outdoor"
    DOUBLE_TECHNOLOGY = "double_tecnology_detector"
    DOOR_CONTACT_1 = "door_contact1"
    DOOR_CONTACT_2 = "door_contant2"
    SMOKE_DETECTOR = "smoke_detector"
    OUTDOOR_BELL_BOX = "outdoor_bell_box"
    WIRELESS_SIREN = "wireless_siren"
    REMOTE_CONTROLLER = "remote_controller"
    REMOTE_KEYPAD = "remote_keypad"
    DC600 = "DC600"
    ZERO = "Zero"


class FaultCode(str, Enum):
    BATTERY_FAILURE = "EVENT_ST_BATTERIA_FAILURE"
    RETE_LINE_KO_IST = "EVENT_ST_RETE_LINE_KO_IST"
    RETE_LINE_KO = "EVENT_ST_RETE_LINE_KO"
    GUASTO_PS = "EVENT_ST_GUASTO_PS"
    GUASTO_FUSE_V1 = "EVENT_ST_GUASTO_FUSE_V1"
    GUASTO_FUSE_V2 = "EVENT_ST_GUASTO_FUSE_V2"
    GUASTO_FUSE_VBUS = "EVENT_ST_GUASTO_FUSE_VBUS"
    GUASTO_FUSE_VSR = "EVENT_ST_GUASTO_FUSE_VSR"
    GUASTO_BATT_CHARGER = "EVENT_ST_GUASTO_BATT_CHARGER"
    GUASTO_PSTN = "EVENT_ST_GUASTO_PSTN"
    GUASTO_GSM = "EVENT_ST_GUASTO_GSM"
    GUASTO_EEPROM = "EVENT_ST_GUASTO_EEPROM"
    GUASTO_CFG_DEV = "EVENT_ST_GUASTO_CFG_DEV"
    GUASTO_IP = "EVENT_ST_GUASTO_IP"
    GUASTO_RADIO = "EVENT_ST_GUASTO_RADIO"


class EventPhase(str, Enum):
    NA = "N_A"
    START = "EVENT_START"
    STOP = "EVENT_STOP"


# --- Cloud API data models ---


@dataclass
class Site:
    id: int
    name: str
    is_owned: bool = True
    last_updated: str = ""
    config: SiteConfig | None = None
    raw: dict[str, Any] = field(default_factory=dict, repr=False)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Site:
        return cls(
            id=int(data.get("id", 0)),
            name=str(data.get("name", "")),
            is_owned=bool(data.get("isOwned", True)),
            last_updated=str(data.get("lastUpdated", "")),
            raw=data,
        )


@dataclass
class SiteConfig:
    devices: list[Device] = field(default_factory=list)
    places: list[Place] = field(default_factory=list)
    scenarios: list[Scenario] = field(default_factory=list)
    raw: dict[str, Any] = field(default_factory=dict, repr=False)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> SiteConfig:
        return cls(
            devices=[Device.from_dict(d) for d in data.get("devices", [])],
            places=[Place.from_dict(p) for p in data.get("places", [])],
            scenarios=[Scenario.from_dict(s) for s in data.get("scenarios", [])],
            raw=data,
        )


@dataclass
class Device:
    uid: str = ""
    name: str = ""
    type: str = ""
    owner: str = ""
    password: str = field(default="", repr=False)
    controls: list[Control] = field(default_factory=list)
    attributes: dict[str, Any] = field(default_factory=dict)
    raw: dict[str, Any] = field(default_factory=dict, repr=False)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Device:
        return cls(
            uid=str(data.get("uid", "")),
            name=str(data.get("name", "")),
            type=str(data.get("type", "")),
            owner=str(data.get("owner", "")),
            password=str(data.get("pwd", data.get("password", ""))),
            controls=[Control.from_dict(c) for c in data.get("controls", [])],
            attributes=dict(data.get("attributes", {})),
            raw=data,
        )

    @property
    def device_type(self) -> DeviceType | None:
        try:
            return DeviceType(self.type)
        except ValueError:
            return None

    @property
    def is_intrusion(self) -> bool:
        dt = self.device_type
        return dt.is_intrusion if dt else False


@dataclass
class Control:
    control_id: str = ""
    name: str = ""
    type: str = ""
    idx: int = 0
    sort_order: int = 0
    place_id: str = ""
    owner_id: str = ""
    status: str = ""
    raw: dict[str, Any] = field(default_factory=dict, repr=False)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Control:
        return cls(
            control_id=str(data.get("controlID", data.get("id", ""))),
            name=str(data.get("name", "")),
            type=str(data.get("type", "")),
            idx=int(data.get("idx", 0)),
            sort_order=int(data.get("sortOrder", 0)),
            place_id=str(data.get("placeId", "")),
            owner_id=str(data.get("ownerId", "")),
            status=str(data.get("status", "")),
            raw=data,
        )


@dataclass
class Place:
    place_id: str = ""
    name: str = ""
    status: str = ""
    alarm: bool = False
    image_uri: str = ""
    raw: dict[str, Any] = field(default_factory=dict, repr=False)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Place:
        return cls(
            place_id=str(data.get("placeId", data.get("id", ""))),
            name=str(data.get("name", "")),
            status=str(data.get("status", "")),
            alarm=bool(data.get("alarm", False)),
            image_uri=str(data.get("imgUri", "")),
            raw=data,
        )


@dataclass
class Scenario:
    id: str = ""
    name: str = ""
    and_or: str = ""
    controls: list[Control] = field(default_factory=list)
    triggers: list[ScenarioTrigger] = field(default_factory=list)
    raw: dict[str, Any] = field(default_factory=dict, repr=False)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Scenario:
        return cls(
            id=str(data.get("idScenario", data.get("id", ""))),
            name=str(data.get("name", "")),
            and_or=str(data.get("andOr", "")),
            controls=[Control.from_dict(c) for c in data.get("controls", [])],
            triggers=[ScenarioTrigger.from_dict(t) for t in data.get("triggers", [])],
            raw=data,
        )


@dataclass
class ScenarioTrigger:
    type: str = ""
    lat: float = 0.0
    lng: float = 0.0
    radius: float = 0.0
    active: bool = False
    raw: dict[str, Any] = field(default_factory=dict, repr=False)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ScenarioTrigger:
        return cls(
            type=str(data.get("type", "")),
            lat=float(data.get("lat", 0.0)),
            lng=float(data.get("lng", 0.0)),
            radius=float(data.get("radius", 0.0)),
            active=bool(data.get("active", False)),
            raw=data,
        )


@dataclass
class Event:
    id: str = ""
    site_id: str = ""
    uid: str = ""
    control_id: str = ""
    title: str = ""
    description: str = ""
    event: str = ""
    event_type: str = ""
    event_type_raw: str = ""
    date_received: str = ""
    date_read: str = ""
    events_ts: str = ""
    is_push: bool = False
    is_visible: bool = True
    read: bool = False
    source: str = ""
    raw: dict[str, Any] = field(default_factory=dict, repr=False)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Event:
        return cls(
            id=str(data.get("id", "")),
            site_id=str(data.get("siteId", "")),
            uid=str(data.get("uid", "")),
            control_id=str(data.get("controlId", "")),
            title=str(data.get("title", "")),
            description=str(data.get("description", "")),
            event=str(data.get("event", "")),
            event_type=str(data.get("eventType", "")),
            event_type_raw=str(data.get("eventTypeRaw", "")),
            date_received=str(data.get("dateReceived", "")),
            date_read=str(data.get("dateRead", "")),
            events_ts=str(data.get("eventsTs", "")),
            is_push=bool(data.get("isPush", False)),
            is_visible=bool(data.get("isVisible", True)),
            read=bool(data.get("read", False)),
            source=str(data.get("source", "")),
            raw=data,
        )


@dataclass
class SharedDevice:
    guest_name: str = ""
    owner_name: str = ""
    pending: bool = False
    type: str = ""
    uid: str = ""
    raw: dict[str, Any] = field(default_factory=dict, repr=False)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> SharedDevice:
        return cls(
            guest_name=str(data.get("guestName", "")),
            owner_name=str(data.get("ownerName", "")),
            pending=bool(data.get("pending", False)),
            type=str(data.get("type", "")),
            uid=str(data.get("uid", "")),
            raw=data,
        )


# --- Binary event protocol models (1068) ---


@dataclass
class SectorMask:
    sectors: tuple[bool, ...] = field(default_factory=lambda: (False,) * 16)

    @classmethod
    def from_bytes(cls, data: bytes, offset: int = 0) -> SectorMask:
        if len(data) < offset + 2:
            return cls()
        mask = struct.unpack_from("<H", data, offset)[0]
        return cls(sectors=tuple(bool(mask & (1 << i)) for i in range(16)))

    @property
    def active_sectors(self) -> list[int]:
        return [i + 1 for i, on in enumerate(self.sectors) if on]


@dataclass
class PanelEvent:
    timestamp: int = 0
    code: EventCode | int = 0
    category: EventCategory = EventCategory.NA
    phase: EventPhase = EventPhase.NA
    sectors: SectorMask = field(default_factory=SectorMask)
    device_type: DeviceTypeCode | int = 0
    detector_type: str = ""
    device_number: int = 0
    physical_address: int = 0
    user: int = 0
    extra: dict[str, Any] = field(default_factory=dict)
    raw_bytes: bytes = b""

    @property
    def datetime(self) -> datetime | None:
        if self.timestamp == 0:
            return None
        try:
            return datetime.fromtimestamp(self.timestamp)
        except (OSError, OverflowError, ValueError):
            return None

    @property
    def category_name(self) -> str:
        return self.category.value if isinstance(self.category, EventCategory) else str(self.category)

    @property
    def code_name(self) -> str:
        return self.code.name if isinstance(self.code, EventCode) else f"UNKNOWN_{self.code}"


# --- UID/WPA2 generation ---


def _parse_ssid(ssid: str) -> tuple[str, str]:
    parts = ssid.split("-", 1)
    if len(parts) != 2:
        raise ValueError(f"Invalid SSID format: {ssid!r}")
    return parts[0], parts[1]


def create_uid(ssid: str) -> str:
    """Generate a device UID from WiFi SSID (e.g. 'U1068-A1B2C3')."""
    model, hex_serial = _parse_ssid(ssid)
    serial_int = int(hex_serial, 16)
    product = serial_int * 596
    digits = str(product).zfill(10)
    order = [6, 4, 7, 8, 1, 9, 0, 2, 3, 5]
    scrambled = "".join(digits[i] for i in order)

    if model == "EFAP":
        prefix = "ELKF"
    elif model == "U1043":
        prefix = "URMF"
    elif model == "U1068":
        prefix = "URMI"
    else:
        prefix = "URMI"

    return f"{prefix}{scrambled}{hex_serial}"


def create_wpa2_password(ssid: str) -> str:
    """Generate a WPA2 password from WiFi SSID (e.g. 'U1068-A1B2C3')."""
    model, hex_serial = _parse_ssid(ssid)
    serial_int = int(hex_serial, 16)
    product = serial_int * 596
    digits = str(product).zfill(10)

    if model == "EFAP":
        return f"Fire${digits}_Elk!001EE0"
    elif model == "U1043":
        return f"Fire${digits}_Urm!001EE0"
    else:
        return f"Int${digits}_Urm!001EE0"
