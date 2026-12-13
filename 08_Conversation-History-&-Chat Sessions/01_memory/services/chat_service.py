
import os
import logging
import httpx

from datetime import datetime

from dotenv import load_dotenv
from google import genai
from google.genai import types, errors

from models.chat_session import ChatSession


# ============================================================
# STEP 1: Configure module logger
# ============================================================

logger = logging.getLogger(__name__)


# ============================================================
# STEP 2: Define custom service exception
# ============================================================

class ChatServiceError(Exception):

    """Represents a conversation service failure."""

    pass


# ============================================================
# STEP 3: Define reusable chat service
# ============================================================

class ChatService:

    def __init__(
        self,
        model="gemini-3.5-flash-lite"
    ):

        load_dotenv()

        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:

            raise ChatServiceError(
                "GEMINI_API_KEY is missing."
            )

        self.model = model

        # Initialize Gemini with explicit timeout
        # and a bounded SDK retry configuration.
        self.client = genai.Client(
            api_key=api_key,
            http_options=types.HttpOptions(
                timeout=30000,
                retry_options=types.HttpRetryOptions(
                    attempts=1
                )
            )
        )

        # Store all active chat sessions in memory.
        self.sessions: dict[str, ChatSession] = {}

        self.config = types.GenerateContentConfig(
            system_instruction="""
            You are a senior software development instructor.

            Maintain conversation context.

            Provide accurate technical explanations
            with practical examples.

            Use previous conversation messages when
            answering follow-up questions.
            """,
            temperature=1.0,
            max_output_tokens=2048
        )


    # ========================================================
    # STEP 4: Create a new chat session
    # ========================================================

    def create_session(self, title):

        if not title.strip():

            raise ChatServiceError(
                "Session title cannot be empty."
            )

        chat = self.client.chats.create(
            model=self.model,
            config=self.config
        )

        session = ChatSession(
            title=title.strip(),
            chat=chat
        )

        # Store the session using its unique identifier.
        self.sessions[session.session_id] = session

        logger.info(
            "Chat session created: %s",
            session.session_id
        )

        return session


    # ========================================================
    # STEP 5: Retrieve a specific session
    # ========================================================

    def get_session(self, session_id):

        session = self.sessions.get(session_id)

        if session is None:

            raise ChatServiceError(
                "Chat session not found."
            )

        return session


    # ========================================================
    # STEP 6: Retrieve all sessions
    # ========================================================

    def list_sessions(self):

        return list(self.sessions.values())


    # ========================================================
    # STEP 7: Retrieve conversation history
    # ========================================================

    def get_history(self, session_id):

        session = self.get_session(session_id)

        return session.chat.get_history(
            curated=True
        )


    # ========================================================
    # STEP 8: Reset conversation context
    # ========================================================

    def clear_history(self, session_id):

        session = self.get_session(session_id)

        # Replace the chat object with a fresh conversation.
        session.chat = self.client.chats.create(
            model=self.model,
            config=self.config
        )

        session.updated_at = datetime.now()

        # Lifetime usage statistics are intentionally retained.
        # Clearing history does not undo API consumption.

        logger.info(
            "Conversation cleared: %s",
            session_id
        )


    # ========================================================
    # STEP 9: Delete a chat session
    # ========================================================

    def delete_session(self, session_id):

        self.get_session(session_id)

        del self.sessions[session_id]

        logger.info(
            "Session deleted: %s",
            session_id
        )


    # ========================================================
    # STEP 10: Update token statistics
    # ========================================================

    def update_statistics(self, session, usage):

        stats = session.statistics

        stats.turns += 1

        session.updated_at = datetime.now()

        if usage is None:

            stats.missing_usage_count += 1

            return

        stats.input_tokens += (
            usage.prompt_token_count or 0
        )

        stats.output_tokens += (
            usage.candidates_token_count or 0
        )

        stats.thinking_tokens += (
            usage.thoughts_token_count or 0
        )

        stats.total_tokens += (
            usage.total_token_count or 0
        )


    # ========================================================
    # STEP 11: Restore a previous conversation state
    # ========================================================

    def restore_history(self, session, history):

        session.chat = self.client.chats.create(
            model=self.model,
            config=self.config,
            history=history
        )


    # ========================================================
    # STEP 12: Generate a normal conversational response
    # ========================================================

    def send_message(self, session_id, prompt):

        session = self.get_session(session_id)

        if not prompt.strip():

            raise ChatServiceError(
                "Prompt cannot be empty."
            )

        # Capture existing history for failure recovery.
        previous_history = list(
            session.chat.get_history(curated=True)
        )

        try:

            response = session.chat.send_message(prompt)

            # Validate visible text and completion status.
            if (
                not response.text
                or not response.candidates
                or response.candidates[0].finish_reason
                != types.FinishReason.STOP
            ):

                raise ChatServiceError(
                    "Incomplete or invalid AI response."
                )

            self.update_statistics(
                session,
                response.usage_metadata
            )

            return response.text

        except (
            errors.APIError,
            httpx.TransportError,
            ChatServiceError
        ) as error:

            session.statistics.failed_requests += 1

            self.restore_history(
                session,
                previous_history
            )

            logger.warning(
                "Chat generation failed: %s",
                type(error).__name__
            )

            raise ChatServiceError(
                "Unable to generate a complete response."
            ) from error

        except KeyboardInterrupt:

            self.restore_history(
                session,
                previous_history
            )

            raise


    # ========================================================
    # STEP 13: Generate a streaming conversational response
    # ========================================================

    def stream_message(self, session_id, prompt):

        session = self.get_session(session_id)

        if not prompt.strip():

            raise ChatServiceError(
                "Prompt cannot be empty."
            )

        previous_history = list(
            session.chat.get_history(curated=True)
        )

        usage = None

        finish_reason = None

        received_text = False

        completed = False

        stream = None

        try:

            stream = session.chat.send_message_stream(
                prompt
            )

            for chunk in stream:

                if chunk.usage_metadata is not None:

                    usage = chunk.usage_metadata

                if chunk.candidates:

                    reason = chunk.candidates[0].finish_reason

                    if reason is not None:

                        finish_reason = reason

                if chunk.text:

                    received_text = True

                    # Yield the current text chunk to the
                    # application instead of printing it.
                    #
                    # This keeps the service independent
                    # of the user interface.

                    yield chunk.text

            if (
                not received_text
                or finish_reason != types.FinishReason.STOP
            ):

                raise ChatServiceError(
                    "Streaming response was incomplete."
                )

            self.update_statistics(
                session,
                usage
            )

            completed = True

        except (
            errors.APIError,
            httpx.TransportError,
            ChatServiceError
        ) as error:

            session.statistics.failed_requests += 1

            raise ChatServiceError(
                "Streaming generation failed."
            ) from error

        finally:

            try:

                if stream is not None:

                    close = getattr(stream, "close", None)

                    if callable(close):

                        close()

            finally:

                # Restore valid history if the stream failed,
                # was cancelled, or was closed prematurely.

                if not completed:

                    self.restore_history(
                        session,
                        previous_history
                    )


    # ========================================================
    # STEP 14: Release Gemini client resources
    # ========================================================

    def close(self):

        self.client.close()
