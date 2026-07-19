from app.ai.state import HomeOpsState


def appliance_node(state: HomeOpsState) -> dict:
    """
    Temporary appliance node.
    """

    print("Appliance Node Executed")

    return {
        "response": "The user currently owns 3 appliances."
    }