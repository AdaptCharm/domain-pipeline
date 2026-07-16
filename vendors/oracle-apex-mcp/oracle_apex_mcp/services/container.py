"""Process-level composition root for the gateway (testable DI)."""

from __future__ import annotations

from oracle_apex_mcp.config import clear_settings_cache
from oracle_apex_mcp.services.gateway import Gateway, build_gateway


class GatewayContainer:
    """Owns the lazy gateway singleton and supports test injection."""

    def __init__(self) -> None:
        self._gateway: Gateway | None = None

    def get(self) -> Gateway:
        if self._gateway is None:
            self._gateway = build_gateway()
        return self._gateway

    def set(self, gateway: Gateway | None) -> None:
        if self._gateway is not None and gateway is not self._gateway:
            self._gateway.close()
        self._gateway = gateway

    def reset(self) -> None:
        if self._gateway is not None:
            self._gateway.close()
            self._gateway = None
        clear_settings_cache()


container = GatewayContainer()


def get_gateway() -> Gateway:
    return container.get()


def reset_gateway() -> None:
    container.reset()
