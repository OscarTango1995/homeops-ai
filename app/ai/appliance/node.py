from sqlalchemy.orm import Session

from app.ai.appliance.parser import ApplianceParser
from app.ai.state import HomeOpsState
from app.ai.shared.tracing import observe_step
from app.ai.shared.utils import format_conversation_history, get_last_user_message
from app.services.appliance_service import ApplianceService


class ApplianceNode:
    def __init__(self, db: Session):
        self.parser = ApplianceParser()
        self.service = ApplianceService(db)

    def __call__(self, state: HomeOpsState) -> dict:
        print("\n========== APPLIANCE NODE ==========")

        # Step 1: Get the user's message
        user_message = get_last_user_message(state["messages"])
        history = format_conversation_history(state["messages"])
        user_id = state["user_id"]

        observation_context = observe_step(
            "Appliance",
            as_type="tool",
            metadata={"user_id": str(user_id)},
            input_data={"message": user_message},
        )

        with observation_context as observation:
            try:
                # Step 2: Extract appliance information
                lookup = self.parser.extract(user_message, history)

                print(f"Lookup: {lookup}")

                # Step 3: Search the user's appliances
                appliances = self.service.find_matching(
                    user_id=user_id,
                    lookup=lookup,
                )

                print(f"Found {len(appliances)} appliance(s)")

                print("===================================\n")

                if observation is not None:
                    observation.update(output={"appliance_count": len(appliances)})

                return {
                    "lookup": lookup,
                    "appliances": appliances,
                }
            except Exception as exc:
                if observation is not None:
                    observation.update(
                        output={"error": str(exc)},
                        level="ERROR",
                        status_message=str(exc),
                    )
                raise