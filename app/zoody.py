# main.py
from fastapi import FastAPI
from .database import engine, Base
from .routers import users, items

app = FastAPI(
    title="FastAPI Project",
    description="A starting point for a FastAPI application with Docker, Routers, and Alembic.",
    version="0.2.0",
)

# Include the routers
app.include_router(users.router)
app.include_router(items.router)


@app.get("/", tags=["Root"])
def read_root():
    """
    Root endpoint to welcome users.
    """
    return {"message": "Welcome to the FastAPI Project!"}
