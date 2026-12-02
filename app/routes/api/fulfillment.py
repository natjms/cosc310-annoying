from typing import Annotated

from fastapi import APIRouter, Depends, Header, HTTPException, Response, status

from app.services.auth import guard_authorization
from app.exceptions import ConstraintViolationException, MissingValueException
from app.services import fulfillment as fulfillment_service

router = APIRouter(prefix="/fulfillment")


@router.post("/checkout", summary="Check out the active cart")
def checkout(x_token: Annotated[str, Header()], response: Response):
    """
    Create an order of the user's active cart

    Constraints:
    - the price of items and the total must be calculated at the moment the
      order is placed (no stashed subtotals)
    - The cart must be cleared after an order is placed
    """
    (user, *_) = guard_authorization(x_token, {"customer"})

    try:
        order = fulfillment_service.checkout(user.id)
        response.status_code = status.HTTP_201_CREATED
        return order
    except ConstraintViolationException as e:
        raise HTTPException(status_code=400, detail=e.message)
    except MissingValueException as e:
        raise HTTPException(status_code=404, detail=e.message)
