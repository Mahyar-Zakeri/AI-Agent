from fastapi import FastAPI

from router.zoody import router as zoody_router

app = FastAPI(
    title="FastAPI Project",
    description="A starting point for a FastAPI application with Docker, Routers, and Alembic.",
    version="0.2.0"
)

app.include_router(zoody_router, prefix="/api")


@app.get("/api", tags=["Root"])
def read_root():
    return {"message": "Welcome to the FastAPI Project!"}
