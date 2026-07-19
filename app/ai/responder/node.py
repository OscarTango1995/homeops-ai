from app.ai.responder.service import ResponderService
from app.ai.state import HomeOpsState


class ResponderNode:
    def __init__(self):
        self.service = ResponderService()

    def __call__(self, state: HomeOpsState):
        print("\n========== RESPONDER ==========")

        response = self.service.respond(state)

        print(response)

        print("===============================\n")

        return {
            "response": response,
        }


responder_node = ResponderNode()