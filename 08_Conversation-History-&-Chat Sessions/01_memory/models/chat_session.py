
from dataclasses import dataclass, field
from datetime import datetime
from uuid import uuid4

from google.genai.chats import Chat


# ============================================================
# STEP 1: Define conversation statistics
# ============================================================

@dataclass
class ChatStatistics:

    # Number of successfully completed conversation turns.
    turns: int = 0

    # Number of failed generation operations.
    failed_requests: int = 0

    # Recorded token consumption.
    input_tokens: int = 0

    output_tokens: int = 0

    thinking_tokens: int = 0

    total_tokens: int = 0

    # Successful requests without token metadata.
    missing_usage_count: int = 0


# ============================================================
# STEP 2: Define chat session model
# ============================================================

@dataclass
class ChatSession:

    # Human-readable conversation name.
    title: str

    # Gemini SDK chat object.
    chat: Chat

    # Generate a unique identifier for each session.
    session_id: str = field(
        default_factory=lambda: str(uuid4())
    )

    # Record session creation time.
    created_at: datetime = field(
        default_factory=datetime.now
    )

    # Track when the session was last updated.
    updated_at: datetime = field(
        default_factory=datetime.now
    )

    # Create independent statistics for each session.
    statistics: ChatStatistics = field(
        default_factory=ChatStatistics
    )
