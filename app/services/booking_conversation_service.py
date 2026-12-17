
from pydantic import ValidationError
from sqlalchemy.orm import Session

from app.core.llm_service import extract_booking_details
from app.schemas.booking import BookingCreate
from app.services.booking_service import create_booking
from app.services.chat_memory_service import (
    get_booking_data,
    save_booking_data,
    clear_booking_data
)


REQUIRED_FIELDS = [
    "name",
    "email",
    "interview_date",
    "interview_time"
]


FIELD_QUESTIONS = {
    "name": "May I have your full name?",
    "email": "What is your email address?",
    "interview_date": "Which date would you prefer for your interview? Please use YYYY-MM-DD format.",
    "interview_time": "What time would you prefer? Please use 24-hour HH:MM format."
}


def get_missing_fields(booking_data: dict) -> list[str]:
    return [
        field
        for field in REQUIRED_FIELDS
        if not booking_data.get(field)
    ]


def process_booking_message(
    db: Session,
    session_id: str,
    message: str
) -> dict:

    # Get previously collected booking information
    existing_data = get_booking_data(session_id)

    # Extract details from the latest user message
    extracted_data = extract_booking_details(
        message=message,
        existing_data=existing_data
    )

    # Merge new information with previously collected information
    booking_data = existing_data.copy()

    for field in REQUIRED_FIELDS:
        value = extracted_data.get(field)

        if value:
            booking_data[field] = value

    # Save the updated information in Redis
    save_booking_data(session_id, booking_data)

    # Check for missing information
    missing_fields = get_missing_fields(booking_data)

    if missing_fields:
        next_field = missing_fields[0]

        return {
            "status": "incomplete",
            "message": FIELD_QUESTIONS[next_field],
            "missing_fields": missing_fields
        }

    # Validate all booking information
    try:
        validated_data = BookingCreate(**booking_data)

    except ValidationError as error:
        invalid_fields = list(dict.fromkeys(
            str(item["loc"][0])
            for item in error.errors()
            if item.get("loc")
        ))

        first_invalid = invalid_fields[0] if invalid_fields else "name"

        return {
            "status": "invalid",
            "message": (
                f"Some booking information is invalid. "
                f"Please provide a valid {first_invalid.replace('_', ' ')}."
            ),
            "invalid_fields": invalid_fields
        }

    # Save the completed booking in SQLite
    booking = create_booking(
        db=db,
        name=validated_data.name,
        email=str(validated_data.email),
        interview_date=validated_data.interview_date.isoformat(),
        interview_time=validated_data.interview_time.isoformat()
    )

    # Clear temporary booking information
    clear_booking_data(session_id)

    return {
        "status": "completed",
        "message": "Your interview booking has been saved successfully!",
        "booking": {
            "id": booking.id,
            "name": booking.name,
            "email": booking.email,
            "interview_date": booking.interview_date,
            "interview_time": booking.interview_time
        }
    }
