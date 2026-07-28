"""LLM clients: DeepSeek for chat, local model for embeddings."""

from openai import AsyncOpenAI

from app.core.config import settings

# DeepSeek client for chat
chat_client = AsyncOpenAI(
    api_key=settings.deepseek_api_key,
    base_url=settings.deepseek_base_url,
)


async def chat_completion(
    system_prompt: str,
    user_message: str,
    temperature: float = 0.7,
    max_tokens: int = 1500,
) -> str:
    """Chat completion using DeepSeek."""
    response = await chat_client.chat.completions.create(
        model=settings.chat_model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message},
        ],
        temperature=temperature,
        max_tokens=max_tokens,
    )
    return response.choices[0].message.content or ""
