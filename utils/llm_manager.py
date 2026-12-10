from strands.models.litellm import LiteLLMModel

from config import (
    ACTIVE_MODEL,
    GROQ_API_KEY,
    GROQ_MODEL,
    OLLAMA_MODEL,
    OLLAMA_BASE_URL
)


def get_llm(json_mode: bool = True):

    if ACTIVE_MODEL == "tools":

        params = {
            "temperature": 0,
            "api_key": GROQ_API_KEY,
        }

        if json_mode:
            params["response_format"] = {"type": "json_object"}

        return LiteLLMModel(
            model_id=GROQ_MODEL,
            params=params,
        )

    elif ACTIVE_MODEL == "offline":

        return LiteLLMModel(
            model_id=OLLAMA_MODEL,
            params={
                "temperature": 0,
                "api_base": OLLAMA_BASE_URL,
            }
        )

    raise ValueError(f"Unsupported ACTIVE_MODEL: {ACTIVE_MODEL}")