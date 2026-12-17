
import pytest
from unittest.mock import MagicMock, patch
from datetime import date, timedelta

from app.services.booking_conversation_service import (
    process_booking_message,
    get_missing_fields
)


def test_get_missing_fields():
    data = {
        "name": "Binu",
        "email": "binu@example.com"
    }

    missing = get_missing_fields(data)

    assert missing == ["interview_date", "interview_time"]


@patch("app.services.booking_conversation_service.save_booking_data")
@patch("app.services.booking_conversation_service.extract_booking_details")
@patch("app.services.booking_conversation_service.get_booking_data")
def test_booking_incomplete(
    mock_get,
    mock_extract,
    mock_save
):
    mock_get.return_value = {}
    mock_extract.return_value = {"name": "Binu"}

    result = process_booking_message(
        db=MagicMock(),
        session_id="test-session",
        message="My name is Binu"
    )

    assert result["status"] == "incomplete"
    assert "email" in result["message"].lower()
    assert result["missing_fields"] == [
        "email",
        "interview_date",
        "interview_time"
    ]
    mock_save.assert_called_once()


@patch("app.services.booking_conversation_service.clear_booking_data")
@patch("app.services.booking_conversation_service.create_booking")
@patch("app.services.booking_conversation_service.save_booking_data")
@patch("app.services.booking_conversation_service.extract_booking_details")
@patch("app.services.booking_conversation_service.get_booking_data")
def test_booking_completed(
    mock_get,
    mock_extract,
    mock_save,
    mock_create,
    mock_clear
):
    mock_get.return_value = {}
    
    tomorrow = (date.today() + timedelta(days=1)).isoformat()

    mock_extract.return_value = {
        "name": "Binu",
        "email": "binu@example.com",
        "interview_date": tomorrow,
        "interview_time": "14:30"
    }

    mock_booking = MagicMock()
    mock_booking.id = 1
    mock_booking.name = "Binu"
    mock_booking.email = "binu@example.com"
    mock_booking.interview_date = tomorrow
    mock_booking.interview_time = "14:30"

    mock_create.return_value = mock_booking

    result = process_booking_message(
        db=MagicMock(),
        session_id="test-session",
        message="Book my interview"
    )

    assert result["status"] == "completed"
    assert result["booking"]["name"] == "Binu"
    assert result["booking"]["email"] == "binu@example.com"

    mock_create.assert_called_once()
    mock_clear.assert_called_once_with("test-session")


@patch("app.services.booking_conversation_service.save_booking_data")
@patch("app.services.booking_conversation_service.extract_booking_details")
@patch("app.services.booking_conversation_service.get_booking_data")
def test_booking_invalid_email(
    mock_get,
    mock_extract,
    mock_save
):
    tomorrow = (date.today() + timedelta(days=1)).isoformat()

    mock_get.return_value = {}
    mock_extract.return_value = {
        "name": "Binu",
        "email": "invalid-email",
        "interview_date": tomorrow,
        "interview_time": "14:30"
    }

    result = process_booking_message(
        db=MagicMock(),
        session_id="test-session",
        message="Book my interview"
    )

    assert result["status"] == "invalid"
    assert "email" in result["invalid_fields"]
    assert "email" in result["message"].lower()
