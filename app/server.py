from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from .exceptions import ConstraintViolationException, MissingValueException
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


@app.exception_handler(MissingValueException)
def missing_value_handler(_request: Request, e: MissingValueException) -> ErrorResponse:
    return JSONResponse(status_code=404, content={"message": e.message})


@app.exception_handler(ConstraintViolationException)
def constraint_violation_handler(
    _request: Request, e: ConstraintViolationException
) -> ErrorResponse:
    return JSONResponse(status_code=400, content={"message": e.message})
