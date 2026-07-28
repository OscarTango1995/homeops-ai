from app.ai.shared.tracing import observe_step
from app.ai.shared.utils import format_conversation_history, get_last_user_message
from app.ai.state import HomeOpsState
from app.ai.supervisor.service import SupervisorService


class SupervisorNode:
    def __init__(self):
        self.service = SupervisorService()

    def __call__(self, state: HomeOpsState) -> dict:
        # Extract the latest user message
        user_message = get_last_user_message(state["messages"])
        history = format_conversation_history(state["messages"])

        attachment = state.get("attachment")
        planning_message = user_message
        if attachment:
            planning_message = f"{user_message}\n\n[The user attached a file: {attachment['filename']}]"

        observation_context = observe_step(
            "Supervisor",
            as_type="agent",
            metadata={
                "user_id": state.get("user_id"),
                "message_length": len(user_message or ""),
                "has_attachment": bool(attachment),
            },
            input_data={"message": user_message},
        )

        with observation_context as observation:
            try:
                # Ask the supervisor LLM to decide what to do
                decision = self.service.plan(planning_message, history)
                print("\n========== SUPERVISOR ==========")
                print(f"Intent      : {decision.intent.value}")
                print(f"Agents      : {[agent.value for agent in decision.agents]}")
                print(f"Reasoning   : {decision.reasoning}")
                print("================================\n")

                if observation is not None:
                    observation.update(
                        output={
                            "intent": decision.intent.value,
                            "agents": [agent.value for agent in decision.agents],
                        },
                        metadata={
                            "user_id": state.get("user_id"),
                            "reasoning": decision.reasoning,
                        },
                    )

                return {
                    "intent": decision.intent,
                    "selected_agents": decision.agents,
                }
            except Exception as exc:
                if observation is not None:
                    observation.update(
                        output={"error": str(exc)},
                        level="ERROR",
                        status_message=str(exc),
                    )
                raise


supervisor_node = SupervisorNode()