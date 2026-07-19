from enum import Enum


class Agent(str, Enum):
    APPLIANCE = "appliance"
    MANUAL = "manual"
    RESEARCH = "research"
    MAINTENANCE = "maintenance"
    REMINDER = "reminder"


class Intent(str, Enum):
    DIAGNOSIS = "diagnosis"
    MAINTENANCE = "maintenance"
    INFORMATION = "information"
    REMINDER = "reminder"
    UNKNOWN = "unknown"