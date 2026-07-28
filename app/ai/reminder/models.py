from typing import Literal

from pydantic import BaseModel, Field


class ReminderRequest(BaseModel):
    """
    Information extracted from the user's message about creating, listing, or
    cancelling a reminder.
    """

    intent: Literal["create", "list", "cancel"] | None = Field(
        default=None,
        description=(
            "What the user wants to do with reminders: 'create' to set a new one "
            "(e.g. 'remind me to change my AC filters after 6 months'), 'list' to "
            "see existing reminders (e.g. 'what reminders do I have'), or 'cancel' "
            "to remove one (e.g. 'cancel my reminder about the filter'). Null if the "
            "message isn't actually about reminders."
        ),
    )

    title: str | None = Field(
        default=None,
        description=(
            "A short, human-readable description of what to be reminded about, "
            "phrased as an action, using ONLY the action and object the user actually "
            "stated. E.g. if they say 'remind me to clean it' (referring to the "
            "microwave from earlier), the title is 'Clean the microwave' — not "
            "'Clean microwave filter' or any other detail they didn't mention. Never "
            "add specifics (parts, filters, frequencies) the user didn't say. Only "
            "for the 'create' intent."
        ),
    )

    due_date: str | None = Field(
        default=None,
        description=(
            "The date the reminder should fire, as an ISO date (YYYY-MM-DD). Resolve "
            "relative phrases ('after 6 months', 'in 2 weeks', 'next Friday') using "
            "today's date. Only for the 'create' intent, and only if the user actually "
            "gave a timeframe — never invent one."
        ),
    )

    target_description: str | None = Field(
        default=None,
        description=(
            "For the 'cancel' intent only: a short phrase identifying which existing "
            "reminder the user means, e.g. 'the AC filter one', 'insurance renewal'."
        ),
    )

    appliance_name: str | None = Field(
        default=None,
        description=(
            "For the 'create' intent only, if the reminder is about a specific "
            "appliance the user already has: its nickname, e.g. 'Kitchen AC'. Resolve "
            "pronouns ('it', 'that') using the appliance most recently discussed in "
            "conversation history. Null if no specific appliance is involved."
        ),
    )

    appliance_type: str | None = Field(
        default=None,
        description=(
            "For the 'create' intent only, if the reminder is about a specific "
            "appliance: its type, e.g. Microwave, Refrigerator, Air Conditioner. "
            "Resolve pronouns using conversation history the same way as appliance_name."
        ),
    )

    brand: str | None = Field(
        default=None,
        description="For the 'create' intent only, if the user mentions the appliance's brand.",
    )

    model: str | None = Field(
        default=None,
        description="For the 'create' intent only, if the user mentions the appliance's model number.",
    )

    room_name: str | None = Field(
        default=None,
        description="For the 'create' intent only, if the user mentions which room the appliance is in.",
    )
