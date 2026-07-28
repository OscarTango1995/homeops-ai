import asyncio

import inngest

from app.database.session import SessionLocal
from app.services.inngest_service import get_inngest_client
from app.services.manual_ingestion_orchestrator import ingest_manual_with_maintenance
from app.services.manual_knowledge_service import ManualKnowledgeService
from app.services.reminder_delivery_service import ReminderDeliveryService
from app.services.reminder_generation_service import ReminderGenerationService

FN_ID_INGEST_MANUAL = "ingest-manual"
FN_ID_DELETE_MANUAL = "delete-manual"
FN_ID_GENERATE_REMINDERS = "generate-reminders"
FN_ID_DELIVER_REMINDERS = "deliver-reminders"


async def ingest_manual_from_event(data: dict) -> dict:
    result = await asyncio.to_thread(
        ingest_manual_with_maintenance,
        manual_id=data["manual_id"],
        appliance_id=data["appliance_id"],
        file_path=data["file_path"],
    )
    return {"manual_id": data["manual_id"], **result}


async def delete_manual_from_event(data: dict) -> dict:
    await asyncio.to_thread(
        ManualKnowledgeService().delete_manual,
        manual_id=data["manual_id"],
        file_path=data["file_path"],
    )
    return {"manual_id": data["manual_id"], "deleted": True}


def _generate_reminders_sync() -> int:
    db = SessionLocal()
    try:
        return ReminderGenerationService(db).generate()
    finally:
        db.close()


def _deliver_reminders_sync() -> int:
    db = SessionLocal()
    try:
        return ReminderDeliveryService(db).deliver_due()
    finally:
        db.close()


async def generate_reminders_from_cron(_data: dict) -> dict:
    created = await asyncio.to_thread(_generate_reminders_sync)
    return {"created": created}


async def deliver_reminders_from_cron(_data: dict) -> dict:
    delivered = await asyncio.to_thread(_deliver_reminders_sync)
    return {"delivered": delivered}


def _build_functions(client: inngest.Inngest) -> list[inngest.Function]:
    @client.create_function(
        fn_id=FN_ID_INGEST_MANUAL,
        trigger=inngest.TriggerEvent(event="manual.uploaded"),
        retries=3,
    )
    async def ingest_manual(ctx: inngest.Context) -> dict:
        return await ctx.step.run(
            "ingest-manual-chunks", ingest_manual_from_event, ctx.event.data
        )

    @client.create_function(
        fn_id=FN_ID_DELETE_MANUAL,
        trigger=inngest.TriggerEvent(event="manual.deleted"),
        retries=3,
    )
    async def delete_manual(ctx: inngest.Context) -> dict:
        return await ctx.step.run(
            "delete-manual-vectors-and-file", delete_manual_from_event, ctx.event.data
        )

    @client.create_function(
        fn_id=FN_ID_GENERATE_REMINDERS,
        trigger=inngest.TriggerCron(cron="0 8 * * *"),
        retries=1,
    )
    async def generate_reminders(ctx: inngest.Context) -> dict:
        return await ctx.step.run("scan-warranty-and-maintenance-dates", generate_reminders_from_cron, {})

    @client.create_function(
        fn_id=FN_ID_DELIVER_REMINDERS,
        trigger=inngest.TriggerCron(cron="15 8 * * *"),
        retries=1,
    )
    async def deliver_reminders(ctx: inngest.Context) -> dict:
        return await ctx.step.run("send-due-reminders", deliver_reminders_from_cron, {})

    return [ingest_manual, delete_manual, generate_reminders, deliver_reminders]


_client = get_inngest_client()
functions: list[inngest.Function] = _build_functions(_client) if _client else []
