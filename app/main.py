
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.schemas.lead import IncomingLead
from app.Workflow.graph import lead_graph
from app.services.scheduler_service import start_scheduler, stop_scheduler


@asynccontextmanager
async def lifespan(app: FastAPI):
    start_scheduler()

    yield

    stop_scheduler()


app = FastAPI(
    title="Real Estate AI Lead Automation",
    description="AI-powered real estate lead qualification and automation",
    version="2.0.0",
    lifespan=lifespan
)

STATIC_DIR = Path(__file__).resolve().parent / "static"
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/", include_in_schema=False)
def root():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.post("/leads")
def process_lead(lead: IncomingLead):

    result = lead_graph.invoke(lead.model_dump())

    return {
        "message": "Lead processed successfully",
        "crm_status": result.get("crm_status"),
        "crm_contact_id": result.get("crm_contact_id"),
        "score": result.get("score"),
        "priority": result.get("priority"),
        "notification_status": result.get("notification_status")
    }
