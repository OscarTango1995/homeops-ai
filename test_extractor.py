from uuid import UUID

from app.database.session import SessionLocal
from app.ai.appliance.models import ApplianceLookup
from app.services.appliance_service import ApplianceService

db = SessionLocal()

service = ApplianceService(db)

lookup = ApplianceLookup(
    brand="Haier",
    appliance_type="Refrigerator",
)

result = service.find_matching(
    UUID("64fb51ec-f57e-44c2-94bf-8097f6c754fe"),
    lookup,
)

print(result)