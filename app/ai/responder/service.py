from datetime import datetime

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

from app.ai.responder.prompt import RESPONDER_PROMPT
from app.ai.shared.llm import llm
from app.ai.state import HomeOpsState


def _appliance_summary(appliance) -> str:
    lines = [
        f"Name: {appliance.name}",
        f"Brand: {appliance.brand}",
        f"Model: {appliance.model}",
        f"Type: {appliance.appliance_type}",
    ]
    if appliance.purchase_date:
        lines.append(f"Warranty Start: {appliance.purchase_date}")
    if appliance.warranty_expiration_date:
        lines.append(f"Warranty End: {appliance.warranty_expiration_date}")
    return "\n".join(lines)


def _maintenance_status(record) -> str:
    if record.performed_at:
        return "completed"
    if record.next_due_date and record.next_due_date < datetime.utcnow():
        return "overdue"
    return "scheduled"


class ResponderService:
    def __init__(self):
        self.llm = llm

    def _build_context(self, state: HomeOpsState) -> str:
        context = []

        messages = state["messages"]

        # Prior conversation turns, if any
        if len(messages) > 1:
            history_lines = []
            for message in messages[:-1]:
                if isinstance(message, AIMessage):
                    speaker = "Assistant"
                elif isinstance(message, HumanMessage):
                    speaker = "User"
                else:
                    continue
                history_lines.append(f"{speaker}: {message.content}")

            if history_lines:
                context.append("Conversation History:\n" + "\n".join(history_lines))

        # User message
        if messages:
            context.append(
                f"User Message:\n{messages[-1].content}"
            )

        # Intent
        if state.get("intent"):
            context.append(
                f"Intent:\n{state['intent']}"
            )

        # Appliances
        appliances = state.get("appliances", [])

        manual_context = state.get("manual_context")
        if manual_context:
            context.append(
                "Relevant Manual Context:\n\n" + manual_context
            )

        research_context = state.get("research_context")
        if research_context:
            context.append(
                "Web & Community Research:\n\n" + research_context
            )

        if appliances:
            appliance_text = []

            for appliance in appliances:
                room = getattr(appliance, "room", None)
                room_name = room.name if room else None
                home_name = room.home.name if room and room.home else None

                appliance_text.append(
                    f"""
Name: {appliance.name}
Brand: {appliance.brand}
Model: {appliance.model}
Type: {appliance.appliance_type}
Room: {room_name}
Home: {home_name}
""".strip()
                )

            context.append(
                "Matching Appliances:\n\n" +
                "\n\n".join(appliance_text)
            )
        else:
            context.append("Matching Appliances:\nNone")

        asset_creation_error = state.get("asset_creation_error")
        if asset_creation_error:
            context.append(f"Asset Creation Needs Input:\n{asset_creation_error}")

        created_home = state.get("created_home")
        if created_home:
            context.append(f"Newly Created Home:\nName: {created_home.name}\nAddress: {created_home.address}")

        created_room = state.get("created_room")
        if created_room:
            context.append(f"Newly Created Room:\nName: {created_room.name}")

        created_appliance = state.get("created_appliance")
        if created_appliance:
            context.append("Newly Created Appliance:\n" + _appliance_summary(created_appliance))

        updated_appliance = state.get("updated_appliance")
        if updated_appliance:
            context.append(
                "Appliance Already Existed (no duplicate created):\n" + _appliance_summary(updated_appliance)
            )

        home_list = state.get("home_list")
        if home_list is not None:
            if home_list:
                home_lines = "\n".join(f"- {home.name} ({home.address})" for home in home_list)
                context.append(f"Homes:\n{home_lines}")
            else:
                context.append("Homes:\nNone")

        room_list = state.get("room_list")
        if room_list is not None:
            if room_list:
                room_lines = "\n".join(
                    f"- {room.name} at {room.home.name}" if getattr(room, "home", None) else f"- {room.name}"
                    for room in room_list
                )
                context.append(f"Rooms:\n{room_lines}")
            else:
                context.append("Rooms:\nNone")

        updated_home = state.get("updated_home")
        if updated_home:
            context.append(f"Updated Home:\nName: {updated_home.name}\nAddress: {updated_home.address}")

        updated_room = state.get("updated_room")
        if updated_room:
            context.append(f"Updated Room:\nName: {updated_room.name}")

        deleted_home = state.get("deleted_home")
        if deleted_home:
            context.append(f"Deleted Home:\nName: {deleted_home.name}")

        deleted_room = state.get("deleted_room")
        if deleted_room:
            context.append(f"Deleted Room:\nName: {deleted_room.name}")

        deleted_appliance = state.get("deleted_appliance")
        if deleted_appliance:
            context.append(f"Deleted Appliance:\nName: {deleted_appliance.name}")

        reminder_error = state.get("reminder_error")
        if reminder_error:
            context.append(f"Reminder Needs Input:\n{reminder_error}")

        created_reminder = state.get("created_reminder")
        if created_reminder:
            context.append(
                f"Newly Created Reminder:\nTitle: {created_reminder.title}\nDue: {created_reminder.due_date}"
            )

        dismissed_reminder = state.get("dismissed_reminder")
        if dismissed_reminder:
            context.append(f"Cancelled Reminder:\nTitle: {dismissed_reminder.title}")

        reminder_list = state.get("reminder_list")
        if reminder_list is not None:
            if reminder_list:
                reminder_lines = "\n".join(
                    f"- {reminder.title} (due {reminder.due_date}, status: {reminder.status})"
                    for reminder in reminder_list
                )
                context.append(f"Reminders:\n{reminder_lines}")
            else:
                context.append("Reminders:\nNone")

        maintenance_records = state.get("maintenance_records")
        if maintenance_records is not None:
            if maintenance_records:
                maintenance_lines = []
                for record in maintenance_records:
                    appliance = getattr(record, "appliance", None)
                    appliance_name = appliance.name if appliance else "Unknown appliance"
                    status = _maintenance_status(record)
                    if status == "completed":
                        date_part = f"performed {record.performed_at}"
                    else:
                        date_part = f"due {record.next_due_date}" if record.next_due_date else "no due date"
                    maintenance_lines.append(
                        f"- {appliance_name}: {record.maintenance_type} ({status}, {date_part})"
                    )
                context.append("Maintenance Records:\n" + "\n".join(maintenance_lines))
            else:
                context.append("Maintenance Records:\nNone")

        maintenance_error = state.get("maintenance_error")
        if maintenance_error:
            context.append(f"Maintenance Needs Input:\n{maintenance_error}")

        completed_maintenance_record = state.get("completed_maintenance_record")
        if completed_maintenance_record:
            appliance = getattr(completed_maintenance_record, "appliance", None)
            appliance_name = appliance.name if appliance else "your appliance"
            completed_block = f"""Completed Maintenance:
Appliance: {appliance_name}
Task: {completed_maintenance_record.maintenance_type}
Completed: {completed_maintenance_record.performed_at}""".strip()

            next_occurrence = state.get("next_maintenance_occurrence")
            if next_occurrence:
                completed_block += f"\nNext Occurrence Scheduled: {next_occurrence.next_due_date}"

            context.append(completed_block)

        created_manual = state.get("created_manual")
        if created_manual:
            manual_source = state.get("manual_source")
            if manual_source == "web":
                context.append(
                    f"Manual Attached:\nFilename: {created_manual.filename}\n"
                    "Source: found via a web search (the user did not upload this themselves).\n"
                    "Status: saved and indexing has started in the background."
                )
            else:
                context.append(
                    f"Manual Attached:\nFilename: {created_manual.filename}\n"
                    "Source: uploaded by the user.\n"
                    "Status: saved and indexing has started in the background."
                )

        return "\n\n".join(context)

    def respond(self, state: HomeOpsState) -> str:
        context = self._build_context(state)

        response = self.llm.invoke(
            [
                SystemMessage(content=RESPONDER_PROMPT),
                HumanMessage(content=context),
            ]
        )

        return response.content