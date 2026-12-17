
from app.services.chat_memory_service import (
    save_message,
    get_chat_history
)


session_id = "test-session-001"

# Save two messages
save_message(
    session_id,
    "user",
    "What design tools are mentioned in my CV?"
)

save_message(
    session_id,
    "assistant",
    "Your CV mentions Canva, Figma, Photoshop and CapCut."
)

# Retrieve conversation history
history = get_chat_history(session_id)

print("\nConversation History:")

for message in history:
    print(f"{message['role']}: {message['content']}")
