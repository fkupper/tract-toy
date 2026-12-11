from fastapi import FastAPI
from sqlalchemy import text

from app.database import SessionDep

app = FastAPI(title="FairToy API")


@app.get("/health")
def health(session: SessionDep) -> dict[str, str]:
    session.execute(text("SELECT 1"))
    return {"status": "ok"}
