from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class APIMessage(BaseModel):
    message: str


class Timestamped(BaseModel):
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
