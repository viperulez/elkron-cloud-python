"""Exception hierarchy for Elkron cloud client."""

from __future__ import annotations


class ElkronError(Exception):
    """Base exception for all Elkron cloud client errors."""


class ElkronConnectionError(ElkronError):
    """Network or connection error."""


class ElkronAuthError(ElkronError):
    """Authentication or authorization failure."""


class ElkronAPIError(ElkronError):
    """Cloud API returned an error response."""

    def __init__(self, message: str, status: int | None = None, body: str = "") -> None:
        super().__init__(message)
        self.status = status
        self.body = body


class ElkronCfgmgrError(ElkronError):
    """cfgmgr panel control API error."""

    def __init__(self, message: str, status: int | None = None) -> None:
        super().__init__(message)
        self.status = status
