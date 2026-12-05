from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from .exceptions import (
    AppBaseException,
    AuthenticationException,
    AuthorizationException,
    ConstraintViolationException,
    MissingValueException,
    ResourceConflictException,
)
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

# dictionary to track exceptions
_SET_OF_EXCEPTIONS: dict[type[AppBaseException], int] = {
    MissingValueException: 404,
    ResourceConflictException: 409,
    ConstraintViolationException: 400,
    AuthenticationException: 401,
    AuthorizationException: 403,
    AppBaseException: 400,
}


for _exception, _errorcode in _SET_OF_EXCEPTIONS.items():
    # refer to https://fastapi.tiangolo.com/tutorial/handling-errors/#override-request-validation-exceptions
    async def _handler(
        _request: Request, exception: AppBaseException, _errorcode: int = _errorcode
    ) -> JSONResponse:
        return JSONResponse(
            status_code=_errorcode,
            # did both cause i can't remember which one frontend takes
            content={"detail": exception.message, "message": exception.message},
        )
