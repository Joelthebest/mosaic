from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import approvals, audit, chat, dev, health, inventory, quotes, rfqs, workflow
from app.core.config import settings

app = FastAPI(title=settings.app_name, version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=r"https?://(localhost|127\.0\.0\.1)(:\d+)?",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(health.router, tags=["health"])
app.include_router(rfqs.router, prefix="/v1/rfqs", tags=["rfqs"])
app.include_router(quotes.router, prefix="/v1/quotes", tags=["quotes"])
app.include_router(inventory.router, prefix="/v1/inventory", tags=["inventory"])
app.include_router(workflow.router, prefix="/v1/workflow", tags=["workflow"])
app.include_router(approvals.router, prefix="/v1/approvals", tags=["approvals"])
app.include_router(chat.router, prefix="/v1/chat", tags=["chat"])
app.include_router(audit.router, prefix="/v1", tags=["audit"])
app.include_router(dev.router, prefix="/v1/dev", tags=["dev"])
