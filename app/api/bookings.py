
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.databases.database import get_db
from app.schemas.booking import BookingCreate, BookingResponse
from app.services.booking_service import (
    create_booking,
    get_all_bookings
)


router = APIRouter(
    prefix="/bookings",
    tags=["Bookings"]
)


@router.post("/", response_model=BookingResponse)
def book_interview(
    request: BookingCreate,
    db: Session = Depends(get_db)
):
    try:
        booking = create_booking(
            db=db,
            name=request.name,
            email=str(request.email),
            interview_date=request.interview_date.isoformat(),
            interview_time=request.interview_time.isoformat()
        )

        return booking

    except Exception as error:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Could not create booking: {str(error)}"
        )


@router.get("/", response_model=list[BookingResponse])
def list_bookings(
    db: Session = Depends(get_db)
):
    return get_all_bookings(db)
