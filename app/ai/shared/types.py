from enum import Enum


class Agent(str, Enum):
    APPLIANCE = "appliance"
    MANUAL = "manual"
    MAINTENANCE = "maintenance"
    RESEARCH = "research"
    PLANNER = "planner"


class Intent(str, Enum):
    DIAGNOSIS = "diagnosis"
    MAINTENANCE = "maintenance"
    INFORMATION = "information"
    REMINDER = "reminder"
    UNKNOWN = "unknown"