from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from .exceptions import AppBaseException
from .routes import router


class ErrorResponse(BaseModel):
    """
    A basic Pydantic model corresponding to an error response with a message
    """

    message: str


app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)




@app.exception_handler(AppBaseException)
async def exception_handler(
    _request: Request, exception: AppBaseException
) -> JSONResponse:
    return JSONResponse(
        status_code=exception.status_code,
        content={"detail": exception.message},
    )
