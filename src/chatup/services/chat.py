from __future__ import annotations

from functools import lru_cache

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI
from psycopg_pool import ConnectionPool

from chatup.config.settings import get_settings
from chatup.services.threads import assert_thread_belongs_to_user

SYSTEM_PROMPT = "You are ChatUp assistant. You are a helpful assistant."

# Short-term memory: (user_id, thread_id) -> list of messages in that thread.
# It only lives in this process, so it is lost when the server restarts.
_mem: dict[tuple[str, str], list[BaseMessage]] = {}


@lru_cache
def _get_chat_model() -> ChatOpenAI:
    settings = get_settings()
    return ChatOpenAI(
        model=settings.openai_chat_model,
        api_key=settings.openai_api_key,
    )


def chat_once(
    pool: ConnectionPool,
    user_id: str,
    thread_id: str,
    message: str,
) -> tuple[str, str]:
    """Send one message to the assistant and return `(reply_text, thread_id)`.

    Raises ThreadNotFoundError if the thread doesn't exist or isn't the user's.
    """
    # 1. Verify the thread exists and belongs to the user.
    assert_thread_belongs_to_user(pool, user_id, thread_id)

    # 2. Get this thread's history, or start a new one with the system message.
    key = (user_id, thread_id)
    history = _mem.setdefault(key, [SystemMessage(content=SYSTEM_PROMPT)])

    # 3. Add the user's message and send the whole history to the model.
    history.append(HumanMessage(content=message))
    try:
        reply = _get_chat_model().invoke(history).content
    except Exception:
        # Remove the unanswered message so a retry doesn't send it twice.
        history.pop()
        raise

    # 4. Make sure the reply is a string, then save it.
    text = reply if isinstance(reply, str) else str(reply)
    history.append(AIMessage(content=text))
    return text, thread_id