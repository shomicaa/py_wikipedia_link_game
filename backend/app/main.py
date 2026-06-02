import time
import uvicorn

from uuid import uuid4

from app.utils.routes import api

from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI, Request, responses, status
from starlette.middleware.base import BaseHTTPMiddleware


app = FastAPI(default_response_class=responses.ORJSONResponse)

@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    # logger.info(f"Request path: {request.url.path}")
    start_time = time.time()
    response = await call_next(request)
    end_time = time.time()
    process_time = f"{end_time - start_time:.2f}"
    # logger.info(f"Completed in {process_time} seconds with status code: {response.status_code}")
    response.headers["X-Process-Time"] = str(process_time)
    return response


app.add_middleware(CORSMiddleware,
                   allow_origins=["*"],
                   allow_credentials=True,
                   allow_methods=["*"],
                   allow_headers=["*"])

app.include_router(api, prefix="/backend")


if __name__ == "__main__":
    uvicorn.run(app, port=8080, log_level="info")

