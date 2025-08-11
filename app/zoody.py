from contextlib import asynccontextmanager
from fastapi import FastAPI
from threading import Thread
from modules.telegram_bot import main
from router.zoody import router as zoody_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("start of application!")
    t = Thread(target=main)
    t.start()
    yield
    print("end of the project!")


app = FastAPI(
    title="FastAPI Project",
    description="A starting point for a FastAPI application with Docker, Routers, and Alembic.",
    version="0.2.0",
    lifespan=lifespan
)

app.include_router(zoody_router)


@app.get("/", tags=["Root"])
def read_root():
    return {"message": "Welcome to the FastAPI Project!"}
