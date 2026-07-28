from enum import Enum


class Agent(str, Enum):
    APPLIANCE = "appliance"
    MANUAL = "manual"
    MAINTENANCE = "maintenance"
    RESEARCH = "research"
    REMINDER = "reminder"
    ASSET = "asset"


class Intent(str, Enum):
    DIAGNOSIS = "diagnosis"
    MAINTENANCE = "maintenance"
    INFORMATION = "information"
    REMINDER = "reminder"
    CREATE = "create"
    UNKNOWN = "unknown"