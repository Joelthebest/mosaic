from pydantic import BaseModel


class DemoSeedResponse(BaseModel):
    tenant_id: str
    tenant_name: str
    user_id: str
    user_email: str
