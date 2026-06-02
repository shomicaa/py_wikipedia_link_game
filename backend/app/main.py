import time
import uvicorn
from contextlib import asynccontextmanager

from app.utils.routes import api
from app.utils.db import DatabaseEngine

from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI, Request

DB_PATH = "game.db"

@asynccontextmanager
async def lifespan(app: FastAPI):
    db = DatabaseEngine(DB_PATH)
    await db.connect()
    app.state.db = db
    yield
    await db.close()

app = FastAPI(lifespan=lifespan)

@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = f"{time.time() - start_time:.2f}"
    response.headers["X-Process-Time"] = process_time
    return response


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api, prefix="/backend")

if __name__ == "__main__":
    uvicorn.run(app, port=8080, log_level="info")