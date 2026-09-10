from litellm import Router
from langchain_litellm import ChatLiteLLMRouter

from config import (
    OLLAMA_MODEL,
    GROQ_MODEL,
    GROQ_API_KEY,
    OLLAMA_BASE_URL,
    ACTIVE_MODEL
)
from langchain_ollama import ChatOllama
from langchain_groq import ChatGroq


# def get_llm():

#     provider = LLM_PROVIDER.lower()

#     if provider == "ollama":

#         print(f"\nUsing Ollama : {OLLAMA_MODEL}\n")

#         return ChatOllama(
#             model=OLLAMA_MODEL,
#             temperature=0
#         )

#     elif provider == "groq":

#         print(f"\nUsing Groq : {GROQ_MODEL}\n")

#         return ChatGroq(
#             model=GROQ_MODEL,
#             api_key=GROQ_API_KEY,
#             temperature=0
#         )

#     raise ValueError(f"Unknown provider : {provider}")

ROUTER_MODELS = [

    # ----------------------------
    # Tool Calling (Groq only)
    # ----------------------------
    {
        "model_name": "tools",
        "litellm_params": {
            "model": "groq/qwen/qwen3.6-27b",
            "api_key": GROQ_API_KEY,
        },
    },

    # ----------------------------
    # Offline
    # ----------------------------
    {
        "model_name": "offline",
        "litellm_params": {
            "model": "ollama/qwen3:8b",
            "api_base": OLLAMA_BASE_URL,
        },
    }
]

router = Router(

    model_list=ROUTER_MODELS,

    routing_strategy="simple-shuffle",

    fallbacks=[
        {
            "tools": ["offline"]
        }
    ],

    num_retries=2,

    # timeout=60,
)

def get_llm():

    print(f"\nUsing Model : {ACTIVE_MODEL}\n")

    return ChatLiteLLMRouter(
        router=router,
        model=ACTIVE_MODEL,
        temperature=0,
    )