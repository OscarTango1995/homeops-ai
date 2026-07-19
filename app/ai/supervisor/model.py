from enum import Enum

from pydantic import BaseModel, Field
from app.ai.shared.types import Agent, Intent

class SupervisorDecision(BaseModel):
    intent: Intent
    agents: list[Agent]
    reasoning: str
