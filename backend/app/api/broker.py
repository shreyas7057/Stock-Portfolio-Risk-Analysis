from fastapi import APIRouter, HTTPException

from backend.app.services.angel_one_service import (
    AngelOneService
)


router = APIRouter(
    prefix="/api/v1/broker",
    tags=["Broker Integration"]
)


@router.post("/angel-one/connect")
def connect_angel_one():

    try:
        service = AngelOneService()

        result = service.connect()

        return result

    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=str(exc)
        ) from exc