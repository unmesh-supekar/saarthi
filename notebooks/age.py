import sys
sys.path.append(r'C:\Users\unmes\agent_dev\project_management')

from strands import Agent
# from litellm import Router
from strands.models.litellm import LiteLLMModel
from config import GROQ_API_KEY,GROQ_MODEL, MODEL_CONFIG,FALLBACK_CONFIG, OLLAMA_BASE_URL



groq = LiteLLMModel(
    model_id=GROQ_MODEL,
    client_args={
        "api_key": GROQ_API_KEY,
    },    
)

qwen = LiteLLMModel(
    model_id="ollama/qwen3:8b",
    client_args={
        "api_base": OLLAMA_BASE_URL,
    },
    params={
        "think": False,
    },
)

llama = LiteLLMModel(
    model_id="ollama/llama3.1:8b",
    client_args={
        "api_base": OLLAMA_BASE_URL,
    },
    params={
        "think": False,
    },
)

def run_agent(prompt: str):
    models = [
        ("Groq", groq),
        ("Qwen", qwen),
        ("Llama", llama),
    ]

    last_error = None

    for name, model in models:
        try:
            print(f"Trying {name}...")

            agent = Agent(model=model)

            response = agent(prompt)

            print(f"Success: {name}")

            return response

        except Exception as e:
            print(f"{name} failed: {e}")
            last_error = e

    raise RuntimeError(
        "All models failed"
    ) from last_error


response = run_agent("Hello! Introduce yourself.")

print(response)