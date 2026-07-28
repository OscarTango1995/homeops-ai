import asyncio
import functools

from inngest import Event, Inngest

from app.config.settings import settings
from app.services.manual_ingestion_orchestrator import ingest_manual_with_maintenance
from app.services.manual_knowledge_service import ManualKnowledgeService


@functools.lru_cache(maxsize=1)
def get_inngest_client() -> Inngest | None:
    """Shared Inngest client, used both to send events and to serve functions."""
    event_key = settings.inngest_event_key
    if not event_key:
        return None

    is_dev = settings.inngest_dev

    # An explicit base URL always wins over the Dev Server's local default, so
    # only pass one along when we're actually targeting Cloud.
    api_base_url = None if is_dev else (settings.inngest_api_base_url or None)
    event_api_base_url = None if is_dev else settings.inngest_event_api_base_url

    return Inngest(
        app_id=settings.app_name,
        app_version=settings.app_version,
        env=settings.inngest_env or None,
        api_base_url=api_base_url,
        event_api_base_url=event_api_base_url,
        event_key=event_key,
        signing_key=settings.inngest_signing_key or None,
        is_production=False if is_dev else None,
    )


class InngestService:
    def __init__(self, client: Inngest | None = None):
        self.client = client or get_inngest_client()

    @property
    def enabled(self) -> bool:
        return self.client is not None

    async def _send_manual_uploaded_event(
        self,
        manual_id: str,
        appliance_id: str,
        file_path: str,
        filename: str,
        file_size: int,
    ) -> list[str]:
        if self.client is None:
            raise RuntimeError("Inngest is not configured")

        event = Event(
            name="manual.uploaded",
            data={
                "manual_id": manual_id,
                "appliance_id": appliance_id,
                "file_path": file_path,
                "filename": filename,
                "file_size": file_size,
            },
        )
        return await self.client.send(event)

    async def dispatch_manual_ingestion(
        self,
        manual_id: str,
        appliance_id: str,
        file_path: str,
        filename: str,
        file_size: int,
    ) -> None:
        if self.enabled:
            try:
                ids = await self._send_manual_uploaded_event(
                    manual_id=manual_id,
                    appliance_id=appliance_id,
                    file_path=file_path,
                    filename=filename,
                    file_size=file_size,
                )
                print(f"Queued manual ingestion event for {manual_id}: {ids}")
                return
            except Exception as exc:
                print(
                    f"Inngest dispatch failed for manual {manual_id}: {exc}. "
                    "Falling back to local ingestion."
                )

        await asyncio.to_thread(
            ingest_manual_with_maintenance,
            manual_id=manual_id,
            appliance_id=appliance_id,
            file_path=file_path,
        )

    async def _send_manual_deleted_event(
        self,
        manual_id: str,
        file_path: str,
    ) -> list[str]:
        if self.client is None:
            raise RuntimeError("Inngest is not configured")

        event = Event(
            name="manual.deleted",
            data={
                "manual_id": manual_id,
                "file_path": file_path,
            },
        )
        return await self.client.send(event)

    async def dispatch_manual_deletion(
        self,
        manual_id: str,
        file_path: str,
    ) -> None:
        if self.enabled:
            try:
                ids = await self._send_manual_deleted_event(
                    manual_id=manual_id,
                    file_path=file_path,
                )
                print(f"Queued manual deletion event for {manual_id}: {ids}")
                return
            except Exception as exc:
                print(
                    f"Inngest dispatch failed for manual deletion {manual_id}: {exc}. "
                    "Falling back to local cleanup."
                )

        await asyncio.to_thread(
            ManualKnowledgeService().delete_manual,
            manual_id=manual_id,
            file_path=file_path,
        )
