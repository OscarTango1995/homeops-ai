import unittest
from types import SimpleNamespace

from app.ai.responder.node import responder_node
from app.ai.supervisor.node import supervisor_node


class LangfuseNodeTestCase(unittest.TestCase):
    def test_supervisor_node_uses_observation_without_trace(self):
        supervisor_node.service.plan = lambda user_message: SimpleNamespace(
            intent=SimpleNamespace(value="plan"),
            agents=[SimpleNamespace(value="planner")],
            reasoning="reasoning",
        )

        result = supervisor_node({"messages": [SimpleNamespace(content="hello")]})

        self.assertEqual(result["intent"].value, "plan")
        self.assertEqual(result["selected_agents"][0].value, "planner")

    def test_responder_node_uses_observation_without_trace(self):
        responder_node.service.respond = lambda state: "ok"

        result = responder_node({"messages": [SimpleNamespace(content="hello")]})

        self.assertEqual(result["response"], "ok")


if __name__ == "__main__":
    unittest.main()
