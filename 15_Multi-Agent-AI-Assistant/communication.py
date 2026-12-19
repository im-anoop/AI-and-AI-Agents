
# ============================================================
# AGENT COMMUNICATION MODULE
# ============================================================
# This module provides a common message format that agents
# can use to exchange task instructions and responses.
# ============================================================


def create_agent_message(
    sender: str,
    recipient: str,
    task: str,
    status: str,
    content: str
) -> dict:

    """
    Create a structured message between two AI agents.

    sender    : Agent sending the message.
    recipient : Agent receiving the message.
    task      : Description of the assigned task.
    status    : Current status of the task.
    content   : Actual instruction or result.
    """

    message = {
        "sender": sender,
        "recipient": recipient,
        "task": task,
        "status": status,
        "content": content
    }

    return message


def validate_agent_message(message: dict) -> bool:

    """
    Validate whether the message contains all required fields.
    """

    required_fields = [
        "sender",
        "recipient",
        "task",
        "status",
        "content"
    ]

    # Check that the message is a dictionary.
    if not isinstance(message, dict):
        return False

    # Check that all required fields are present.
    for field in required_fields:
        if field not in message:
            return False

    return True
