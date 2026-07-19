from app.ai.shared.utils import get_last_user_message
from app.ai.state import HomeOpsState
from app.ai.supervisor.service import SupervisorService


class SupervisorNode:
    def __init__(self):
        self.service = SupervisorService()

    def __call__(self, state: HomeOpsState) -> dict:
        # Extract the latest user message
        user_message = get_last_user_message(state["messages"])

        # Ask the supervisor LLM to decide what to do
        decision = self.service.plan(user_message)

        print("\n========== SUPERVISOR ==========")
        print(f"Intent      : {decision.intent.value}")
        print(f"Agents      : {[agent.value for agent in decision.agents]}")
        print(f"Reasoning   : {decision.reasoning}")
        print("================================\n")

        return {
            "intent": decision.intent,
            "selected_agents": decision.agents,
        }


supervisor_node = SupervisorNode()