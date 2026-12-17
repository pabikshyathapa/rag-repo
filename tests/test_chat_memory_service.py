
import json
import pytest
from unittest.mock import MagicMock, patch

from app.services.chat_memory_service import (
    save_message,
    get_chat_history,
    save_booking_data,
    get_booking_data,
    clear_booking_data,
    CHAT_HISTORY_TTL
)


@patch("app.services.chat_memory_service.get_redis_client")
def test_save_message(mock_redis):
    client = MagicMock()
    mock_redis.return_value = client

    save_message("session1", "user", "Hello")

    client.rpush.assert_called_once()
    client.expire.assert_called_once_with(
        "chat:session1:history",
        CHAT_HISTORY_TTL
    )


@patch("app.services.chat_memory_service.get_redis_client")
def test_save_message_invalid_role(mock_redis):
    with pytest.raises(ValueError):
        save_message("session1", "admin", "Hello")

    mock_redis.assert_not_called()


@patch("app.services.chat_memory_service.get_redis_client")
def test_get_chat_history(mock_redis):
    client = MagicMock()
    mock_redis.return_value = client

    client.lrange.return_value = [
        json.dumps({"role": "user", "content": "Hello"}),
        json.dumps({"role": "assistant", "content": "Hi!"})
    ]

    result = get_chat_history("session1")

    assert len(result) == 2
    assert result[0]["content"] == "Hello"
    assert result[1]["content"] == "Hi!"


@patch("app.services.chat_memory_service.get_redis_client")
def test_save_and_get_booking_data(mock_redis):
    client = MagicMock()
    mock_redis.return_value = client

    booking = {
        "name": "Binu",
        "email": "binu@example.com"
    }

    save_booking_data("session1", booking)

    client.set.assert_called_once_with(
        "chat:session1:booking",
        json.dumps(booking),
        ex=CHAT_HISTORY_TTL
    )

    client.get.return_value = json.dumps(booking)

    result = get_booking_data("session1")

    assert result == booking


@patch("app.services.chat_memory_service.get_redis_client")
def test_get_booking_data_when_empty(mock_redis):
    client = MagicMock()
    mock_redis.return_value = client
    client.get.return_value = None

    result = get_booking_data("session1")

    assert result == {}


@patch("app.services.chat_memory_service.get_redis_client")
def test_clear_booking_data(mock_redis):
    client = MagicMock()
    mock_redis.return_value = client

    clear_booking_data("session1")

    client.delete.assert_called_once_with(
        "chat:session1:booking"
    )
