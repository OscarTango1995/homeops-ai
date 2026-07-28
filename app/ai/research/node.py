from app.ai.research.planner import ResearchQueryPlanner
from app.ai.shared.tracing import observe_step
from app.ai.shared.utils import format_conversation_history, get_last_user_message
from app.ai.state import HomeOpsState
from app.ai.tools.research_tools import ResearchTool


class ResearchNode:
    def __init__(self):
        self.planner = ResearchQueryPlanner()
        self.tool = ResearchTool()

    def _primary_appliance(self, state: HomeOpsState):
        appliances = state.get("appliances", [])
        return appliances[0] if appliances else None

    def _build_queries(self, problem_phrase: str, appliance) -> tuple[str, str | None, str]:
        appliance_type = (appliance.appliance_type or appliance.name) if appliance else None
        brand = appliance.brand if appliance else None
        model = appliance.model if appliance else None

        general_query = " ".join(part for part in [appliance_type, problem_phrase] if part)

        specific_query = None
        known_facts = [part for part in [brand, model, appliance_type] if part]
        if brand or model:
            specific_query = " ".join(known_facts + [problem_phrase])

        reddit_facts = [part for part in [brand, appliance_type] if part]
        reddit_query = " ".join(reddit_facts + [problem_phrase])

        return general_query, specific_query, reddit_query

    def __call__(self, state: HomeOpsState) -> dict:
        print("\n========== RESEARCH NODE ==========")

        user_message = get_last_user_message(state["messages"])
        history = format_conversation_history(state["messages"])
        appliance = self._primary_appliance(state)

        observation_context = observe_step(
            "Research",
            as_type="tool",
            metadata={"user_id": state.get("user_id")},
            input_data={"message": user_message},
        )

        with observation_context as observation:
            try:
                plan = self.planner.plan(user_message, history)
                general_query, specific_query, reddit_query = self._build_queries(plan.problem_phrase, appliance)

                print(f"General Query : {general_query}")
                print(f"Specific Query: {specific_query}")
                print(f"Reddit Query  : {reddit_query}")

                research_context = self.tool.search(
                    general_query=general_query,
                    specific_query=specific_query,
                    reddit_query=reddit_query,
                )

                print(f"Retrieved research context: {bool(research_context)}")
                print("====================================\n")

                if observation is not None:
                    observation.update(output={"research_context": research_context})

                return {"research_context": research_context}
            except Exception as exc:
                if observation is not None:
                    observation.update(
                        output={"error": str(exc)},
                        level="ERROR",
                        status_message=str(exc),
                    )
                raise


research_node = ResearchNode()