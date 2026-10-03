from dotenv import load_dotenv
import os

load_dotenv()

SN_INSTANCE = os.getenv("SN_INSTANCE")
SN_USERNAME = os.getenv("SN_USERNAME")
SN_PASSWORD = os.getenv("SN_PASSWORD")

BASE_URL = f"https://{SN_INSTANCE}.service-now.com/api/now/table"


# LLM_PROVIDER = "ollama"
# LLM_PROVIDER = "groq"
ACTIVE_MODEL = "tools"

OLLAMA_MODEL = "ollama/qwen3:8b"
OLLAMA_BASE_URL = "http://localhost:11434"

GROQ_MODEL = "groq/openai/gpt-oss-20b"
GROQ_API_KEY = os.getenv("GROQ_KEY")

LANGFUSE_PUBLIC_KEY=os.getenv("LANGFUSE_PUBLIC_KEY")
LANGFUSE_SECRET_KEY=os.getenv("LANGFUSE_SECRET_KEY")
LANGFUSE_BASE_URL=os.getenv("LANGFUSE_BASE_URL")


MODEL_CONFIG = [
    {
        "model_name": "qwen-primary",
        "litellm_params": {
            "model": "groq/qwen/qwen3-27b",
            "api_key": GROQ_API_KEY,
        },
    },
    {
        "model_name": "qwen-local",
        "litellm_params": {
            "model": "ollama/qwen3:8b",
            "api_base": "http://localhost:11434",
        },
    },
    {
        "model_name": "llama-local",
        "litellm_params": {
            "model": "ollama/llama3.1:8b",
            "api_base": "http://localhost:11434",
        },
    },
]

FALLBACK_CONFIG = [
    {
        "qwen-primary": [
            "qwen-local",
            "llama-local",
        ]
    }
]
