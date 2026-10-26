from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.exc import OperationalError

from app.api.v1.router import api_router
from app.ml.model_calling import router as model_calling_router

app = FastAPI(
    title="AGRIPrice AI",
    description="Farmer-to-Consumer Dynamic Pricing Engine for Perishable Agricultural Products",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router)
app.include_router(model_calling_router)



@app.exception_handler(OperationalError)
async def database_unavailable_handler(_request: Request, _exc: OperationalError) -> JSONResponse:
    return JSONResponse(
        status_code=503,
        content={"detail": "Database is unavailable. Start Postgres with `docker compose up -d`."},
    )


@app.get("/")
def root() -> dict[str, str]:
    return {
        "name": "AGRIPrice AI",
        "message": "Farmer-to-Consumer Dynamic Pricing Engine for Perishable Agricultural Products",
        "version": "0.1.0",
    }


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
