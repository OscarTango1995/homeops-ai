from pydantic import BaseModel, Field


class ApplianceLookup(BaseModel):
    """
    Information extracted from the user's message.
    """

    brand: str | None = Field(
        default=None,
        description="Brand of the appliance"
    )

    model: str | None = Field(
        default=None,
        description="Model number"
    )

    appliance_type: str | None = Field(
        default=None,
        description="Type of appliance such as Refrigerator, Air Conditioner, Washing Machine"
    )

    room: str | None = Field(
        default=None,
        description="Room where the appliance is located"
    )

    appliance_name: str | None = Field(
        default=None,
        description="Nickname given by the user such as Kitchen AC"
    )