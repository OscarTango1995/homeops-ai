from app.ai.responder.service import ResponderService
from app.ai.shared.tracing import observe_step
from app.ai.state import HomeOpsState


class ResponderNode:
    def __init__(self):
        self.service = ResponderService()

    def __call__(self, state: HomeOpsState):
        observation_context = observe_step(
            "Responder",
            as_type="generation",
            metadata={"user_id": state.get("user_id")},
            input_data={"messages": state["messages"]},
        )

        with observation_context as observation:
            try:
                print("\n========== RESPONDER ==========")

                response = self.service.respond(state)

                print(response)

                print("===============================\n")

                if observation is not None:
                    observation.update(
                        output={"response": response},
                        metadata={"user_id": state.get("user_id")},
                    )

                return {
                    "response": response,
                }
            except Exception as exc:
                if observation is not None:
                    observation.update(
                        output={"error": str(exc)},
                        level="ERROR",
                        status_message=str(exc),
                    )
                raise


responder_node = ResponderNode()