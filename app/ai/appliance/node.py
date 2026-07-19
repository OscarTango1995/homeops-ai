from sqlalchemy.orm import Session

from app.ai.appliance.parser import ApplianceParser
from app.ai.state import HomeOpsState
from app.ai.shared.utils import get_last_user_message
from app.services.appliance_service import ApplianceService


class ApplianceNode:
    def __init__(self, db: Session):
        self.parser = ApplianceParser()
        self.service = ApplianceService(db)

    def __call__(self, state: HomeOpsState) -> dict:
        print("\n========== APPLIANCE NODE ==========")

        # Step 1: Get the user's message
        user_message = get_last_user_message(state["messages"])

        # Step 2: Extract appliance information
        lookup = self.parser.extract(user_message)

        print(f"Lookup: {lookup}")

        # Step 3: Search the user's appliances
        appliances = self.service.find_matching(
            user_id=state["user_id"],
            lookup=lookup,
        )

        print(f"Found {len(appliances)} appliance(s)")

        print("===================================\n")

        return {
            "lookup": lookup,
            "appliances": appliances,
        }