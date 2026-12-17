
import json

from app.core.redis_service import get_redis_client


# Keep conversation history for 24 hours
CHAT_HISTORY_TTL = 86400


def save_message(
    session_id: str,
    role: str,
    content: str
) -> None:

    if role not in ("user", "assistant"):
        raise ValueError("Role must be user or assistant.")

    client = get_redis_client()

    key = f"chat:{session_id}:history"

    message = {
        "role": role,
        "content": content
    }

    # Add the message to the conversation history
    client.rpush(key, json.dumps(message))

    # Refresh the expiration time
    client.expire(key, CHAT_HISTORY_TTL)


def get_chat_history(
    session_id: str
) -> list[dict[str, str]]:

    client = get_redis_client()

    key = f"chat:{session_id}:history"

    messages = client.lrange(key, 0, -1)

    return [
        json.loads(message)
        for message in messages
    ]


def save_booking_data(
    session_id: str,
    booking_data: dict
) -> None:
    client = get_redis_client()

    key = f"chat:{session_id}:booking"

    client.set(
        key,
        json.dumps(booking_data),
        ex=CHAT_HISTORY_TTL
    )


def get_booking_data(
    session_id: str
) -> dict:
    client = get_redis_client()

    key = f"chat:{session_id}:booking"

    data = client.get(key)

    if not data:
        return {}

    return json.loads(data)


def clear_booking_data(session_id: str) -> None:
    client = get_redis_client()

    key = f"chat:{session_id}:booking"

    client.delete(key)
