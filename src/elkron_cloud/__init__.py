"""Elkron/URMET cloud alarm system client library."""

from .auth import CloudAuth, OAuthAuth
from .cfgmgr import CfgmgrClient
from .cloud import ElkronCloudClient
from .events import parse_icone, parse_storico
from .exceptions import (
    ElkronError,
    ElkronAuthError,
    ElkronConnectionError,
    ElkronAPIError,
    ElkronCfgmgrError,
)
from .models import (
    Site,
    SiteConfig,
    Device,
    Control,
    Place,
    Scenario,
    ScenarioTrigger,
    Event,
    SharedDevice,
    IntrusionStatus,
    SwitchStatus,
    DeviceType,
    AlarmModel,
    ControlType,
    EventCode,
    EventCategory,
    EventPhase,
    EVENT_CODE_CATEGORIES,
    DeviceTypeCode,
    DetectorType,
    FaultCode,
    PanelEvent,
    SectorMask,
)

__version__ = "1.0.0"

__all__ = [
    "CloudAuth",
    "OAuthAuth",
    "ElkronCloudClient",
    "CfgmgrClient",
    "ElkronError",
    "ElkronAuthError",
    "ElkronConnectionError",
    "ElkronAPIError",
    "ElkronCfgmgrError",
    "Site",
    "SiteConfig",
    "Device",
    "Control",
    "Place",
    "Scenario",
    "ScenarioTrigger",
    "Event",
    "SharedDevice",
    "IntrusionStatus",
    "SwitchStatus",
    "DeviceType",
    "AlarmModel",
    "ControlType",
    "EventCode",
    "EventCategory",
    "EventPhase",
    "EVENT_CODE_CATEGORIES",
    "DeviceTypeCode",
    "DetectorType",
    "FaultCode",
    "PanelEvent",
    "SectorMask",
    "parse_storico",
    "parse_icone",
]
