from fastapi import Depends, FastAPI
from sqlalchemy import text

from app.database.connection import DbSession
from app.routes import auth, suppliers, toys
from app.schemas import ErrorMessage
from app.services.token_service import get_finisher_id

app = FastAPI(title="FairToy API")
app.include_router(auth.router)

# Everything below needs a token, even a route that forgets to ask for it (R16).
for router in (toys.router, suppliers.router):
    app.include_router(
        router,
        dependencies=[Depends(get_finisher_id)],
        responses={401: {"model": ErrorMessage}},
    )


@app.get("/health")
def health(db: DbSession) -> dict[str, str]:
    db.execute(text("SELECT 1"))
    return {"status": "ok"}
