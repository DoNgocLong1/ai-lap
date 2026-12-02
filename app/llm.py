import logging
import os

from anthropic import AsyncAnthropic, omit
from anthropic.types import Message, MessageParam, ToolChoiceParam, ToolParam
from dotenv import load_dotenv

load_dotenv()
log = logging.getLogger(__name__)
client = AsyncAnthropic(max_retries=3, timeout=30)
DEFAULT_MODEL = os.getenv("LLM_MODEL", "claude-haiku-5-5")


async def call_llm(
    *,
    system_prompt: str,
    messages: list[MessageParam],
    max_tokens: int,
    model: str = DEFAULT_MODEL,
    tools: list[ToolParam] | None = None,
    tool_choice: ToolChoiceParam | None = None,
) -> Message:
    msg = await client.messages.create(
        model=model,
        max_tokens=max_tokens,
        system=system_prompt,
        tools=tools or omit,  # không có tool thì không gửi trường tools lên API
        tool_choice=tool_choice or omit,
        messages=messages,
    )

    log.info(
        "llm model=%s input_tokens=%d output_tokens=%d stop=%s",
        model,
        msg.usage.input_tokens,
        msg.usage.output_tokens,
        msg.stop_reason,
    )
    return msg
