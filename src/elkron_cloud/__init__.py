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
    EventCode,
    EventCategory,
    DeviceTypeCode,
    DetectorType,
    FaultCode,
    PanelEvent,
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
    "EventCode",
    "EventCategory",
    "DeviceTypeCode",
    "DetectorType",
    "FaultCode",
    "PanelEvent",
    "parse_storico",
    "parse_icone",
]
