from app.ai.shared.tracing import observe_step
from app.ai.shared.utils import get_last_user_message
from app.ai.state import HomeOpsState
from app.ai.tools.manual_tools import ManualSearchTool


class ManualNode:
    def __init__(self):
        self.tool = ManualSearchTool()

    def __call__(self, state: HomeOpsState) -> dict:
        print("\n========== MANUAL NODE ==========")

        user_message = get_last_user_message(state["messages"])
        appliances = state.get("appliances", [])

        observation_context = observe_step(
            "Manual",
            as_type="tool",
            metadata={"user_id": state.get("user_id"), "appliance_count": len(appliances)},
            input_data={"message": user_message},
        )

        with observation_context as observation:
            try:
                manual_context_parts: list[str] = []
                for appliance in appliances:
                    appliance_context = self.tool.search(
                        query=user_message,
                        appliance_id=str(appliance.id),
                        top_k=3,
                    )
                    if appliance_context:
                        manual_context_parts.append(
                            f"Appliance: {appliance.name}\n{appliance_context}"
                        )

                manual_context = "\n\n".join(manual_context_parts)

                print(f"Retrieved manual context: {bool(manual_context)}")
                print("================================\n")

                if observation is not None:
                    observation.update(output={"manual_context": manual_context})

                return {
                    "manual_context": manual_context,
                }
            except Exception as exc:
                if observation is not None:
                    observation.update(
                        output={"error": str(exc)},
                        level="ERROR",
                        status_message=str(exc),
                    )
                raise


manual_node = ManualNode()
