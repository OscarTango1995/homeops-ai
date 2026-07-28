from typing import Literal

from pydantic import BaseModel, Field


class MaintenanceRequest(BaseModel):
    """
    Information extracted from the user's message about maintenance for an
    appliance they already own.
    """

    action: Literal["list", "complete"] | None = Field(
        default=None,
        description=(
            "'list' when the user is asking what maintenance is due, overdue, scheduled, "
            "or has already been done (e.g. 'what maintenance do I have', 'is anything "
            "overdue', 'when did I last service the AC'). 'complete' when the user is "
            "telling you they just did or finished a maintenance task that was already "
            "scheduled (e.g. 'I cleaned the AC filter', 'mark the dishwasher filter task "
            "as done', 'just finished the annual furnace service'). Null if the message "
            "isn't actually about maintenance."
        ),
    )

    target_description: str | None = Field(
        default=None,
        description=(
            "For the 'complete' action only: a short phrase identifying which scheduled "
            "task was completed, taken from the user's own words, e.g. 'filter cleaning', "
            "'annual service'."
        ),
    )
