from typing import Literal

from pydantic import BaseModel, Field


class AssetCreationRequest(BaseModel):
    """
    Information extracted from the user's message describing a new home, room,
    or appliance to create, or an existing appliance a manual should be
    attached to.
    """

    operation: Literal["create", "list", "update", "delete"] = Field(
        default="create",
        description=(
            "What the user wants to do: 'create' to add a brand-new home, room, or "
            "appliance (the default — use this whenever the message isn't clearly "
            "about viewing, changing, or removing something that already exists). "
            "'list' to view existing homes/rooms/appliances, e.g. 'what homes do I "
            "have', 'list my houses', 'what rooms are in my Lake House'. 'update' to "
            "change a detail of one the user already has without renaming its "
            "existence, e.g. 'rename my Lake House to Beach House', 'change my "
            "fridge's brand to Samsung', 'update the dishwasher's model to XYZ100'. "
            "'delete' to remove one entirely, e.g. 'delete my Lake House', 'remove "
            "the garage room', 'delete the old dishwasher'."
        ),
    )

    creation_target: Literal["home", "room", "appliance"] | None = Field(
        default=None,
        description=(
            "Which kind of entity this request is about, regardless of operation. "
            "Match the literal noun the user uses for the THING they're acting on — "
            "'home'/'house'/'property' -> home, 'room' -> room, an appliance type/"
            "brand/nickname -> appliance. A home's NAME being mentioned (e.g. 'Lake "
            "House') does not itself make the target 'home' — it may just be scoping "
            "which home's rooms are meant. E.g. 'add a room called Garage' -> room. "
            "'Add a new dishwasher' -> appliance. 'What homes do I have' -> home. "
            "'What rooms do I have' -> room (there is no home noun here at all). "
            "'What rooms are in my Lake House' -> room (the ask is about rooms; 'Lake "
            "House' only scopes which home). 'Delete the garage room' -> room. Use "
            "conversation history if the latest message is just answering a previous "
            "question (e.g. naming a home) rather than restating what's being acted "
            "on."
        ),
    )

    home_name: str | None = Field(
        default=None,
        description="Name of the home, only if the user names a specific one (e.g. 'my beach house')",
    )

    home_address: str | None = Field(
        default=None,
        description="Full street address of the home, only if the user is registering a brand-new home",
    )

    room_name: str | None = Field(
        default=None,
        description="Room the appliance is or should be located in, e.g. Kitchen, Garage"
    )

    appliance_name: str | None = Field(
        default=None,
        description="Nickname given by the user, such as Kitchen AC"
    )

    appliance_type: str | None = Field(
        default=None,
        description="Type of appliance such as Refrigerator, Air Conditioner, Washing Machine"
    )

    brand: str | None = Field(
        default=None,
        description="Brand of the appliance"
    )

    model: str | None = Field(
        default=None,
        description="Model number"
    )

    warranty_start_date: str | None = Field(
        default=None,
        description="Warranty start date as an ISO date (YYYY-MM-DD), only if the user states or clearly implies one (e.g. 'starting today', 'from when I bought it last week')"
    )

    warranty_end_date: str | None = Field(
        default=None,
        description="Warranty end date as an ISO date (YYYY-MM-DD), only if the user states or clearly implies one (e.g. '2 years from the start date')"
    )

    new_name: str | None = Field(
        default=None,
        description=(
            "For the 'update' operation only: the new name/nickname to rename the "
            "home, room, or appliance to, e.g. 'Beach House', 'Garage', 'Kitchen "
            "Dishwasher'. Null for every other operation."
        ),
    )

    new_address: str | None = Field(
        default=None,
        description="For the 'update' operation only, when updating a home: its new address. Null otherwise.",
    )

    find_manual_online: bool = Field(
        default=False,
        description="True only if the user is declining to upload a manual themselves and is asking the assistant to search the web for it instead (e.g. 'I don't have it, can you find it', 'search online', 'no manual, look it up')"
    )
