"""Service factory."""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import aclosing, asynccontextmanager
from dataclasses import dataclass
from typing import Self

from httpx2 import AsyncClient
from structlog.stdlib import BoundLogger

from hoverdrive.services.links import LinksService

from .config import config
from .storage.ookapi import OokClient

__all__ = ["Factory", "ProcessContext"]


@dataclass(kw_only=True, frozen=True, slots=True)
class ProcessContext:
    """Holds singletons in the context of a Hoverdrive process, which might be
    an API server or a CLI command.
    """

    http_client: AsyncClient
    """Shared HTTP client."""

    @classmethod
    async def create(cls) -> Self:
        """Create a ProcessContext."""
        http_client = AsyncClient()

        return cls(
            http_client=http_client,
        )

    async def aclose(self) -> None:
        """Clean up a process context.

        Called during shutdown, or before recreating the process context using
        a different configuration.
        """
        await self.http_client.aclose()


class Factory:
    """Service factory."""

    def __init__(
        self,
        *,
        logger: BoundLogger,
        process_context: ProcessContext,
    ) -> None:
        self._process_context = process_context
        self._logger = logger

    @classmethod
    async def create(
        cls,
        *,
        logger: BoundLogger,
    ) -> Self:
        """Create a Factory (for use outside a request context)."""
        context = await ProcessContext.create()
        return cls(
            logger=logger,
            process_context=context,
        )

    @classmethod
    @asynccontextmanager
    async def create_standalone(
        cls,
        *,
        logger: BoundLogger,
    ) -> AsyncIterator[Self]:
        """Create a standalone factory, outside the FastAPI process, as a
        context manager.

        Use this for creating a factory in CLI commands.
        """
        factory = await cls.create(logger=logger)
        async with aclosing(factory):
            yield factory

    async def aclose(self) -> None:
        """Shut down the factory and the internal process context."""
        try:
            await self._process_context.aclose()
        finally:
            ...

    def set_logger(self, logger: BoundLogger) -> None:
        """Set the logger for the factory."""
        self._logger = logger

    @property
    def http_client(self) -> AsyncClient:
        """The shared HTTP client."""
        return self._process_context.http_client

    def get_links_service(self) -> LinksService:
        """Get the links service.

        Returns
        -------
        LinksService
            The links service.
        """
        return LinksService(ook_client=self.get_ook_client())

    def get_ook_client(self) -> OokClient:
        """Get the Ook client.

        Returns
        -------
        OokClient
            The Ook client.
        """
        return OokClient(
            base_url=config.ook_url,
            http_client=self.http_client,
            logger=self._logger,
        )
