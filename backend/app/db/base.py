from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


# Import model modules so SQLAlchemy metadata is fully registered.
from app.models import approvals, audit, inventory, rfq, tenant, user, workflow  # noqa: E402,F401

