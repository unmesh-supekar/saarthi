# from litellm import Router

# from config import (
#     GROQ_API_KEY,
#     OLLAMA_BASE_URL,
#     ACTIVE_MODEL,
#     GROQ_MODEL,
#     OLLAMA_MODEL
# )


# ROUTER_MODELS = [

#     {
#         "model_name": "tools",
#         "litellm_params": {
#             "model": GROQ_MODEL,
#             "api_key": GROQ_API_KEY,
#         },
#     },

#     {
#         "model_name": "offline",
#         "litellm_params": {
#             "model": OLLAMA_MODEL,
#             "api_base": OLLAMA_BASE_URL,
#         },
#     }
# ]


# router = Router(
#     model_list=ROUTER_MODELS,
#     routing_strategy="simple-shuffle",
#     fallbacks=[
#         {
#             "tools": ["offline"]
#             # "offline": ["tools"]
#         }
#     ],
#     num_retries=2,
# )


# def get_llm_response(messages):

#     response = router.completion(
#         model=ACTIVE_MODEL,
#         messages=messages,
#         temperature=0,
#     )

#     return response


# if __name__ == "__main__":

#     messages = [
#         {
#             "role": "system",
#             "content": "You are a helpful assistant."
#         },
#         {
#             "role": "user",
#             "content": "Hello, how are you?"
#         }
#     ]

#     print(f"\nUsing model: {ACTIVE_MODEL}")

#     try:

#         response = get_llm_response(messages)

#         print("\n" + "=" * 70)
#         print("LLM RESPONSE")
#         print("=" * 70)

#         print(response.choices[0].message.content)

#         print("\n" + "=" * 70)
#         print("USAGE")
#         print("=" * 70)

#         print(response.usage)

#     except Exception as e:

#         print("\nLLM FAILED")
#         print("=" * 70)
#         print(e)

from strands.models.litellm import LiteLLMModel

from config import (
    ACTIVE_MODEL,
    GROQ_API_KEY,
    GROQ_MODEL,
    OLLAMA_MODEL,
    OLLAMA_BASE_URL
)


# def get_llm():

#     print(f"\nUsing Model : {ACTIVE_MODEL}\n")

#     if ACTIVE_MODEL == "tools":

#         return LiteLLMModel(
#             model_id=GROQ_MODEL,
#             params={
#                 "temperature": 0,
#                 # "max_tokens": 8000,
#                 "api_key": GROQ_API_KEY,
#                 "response_format": {"type": "json_object"},
#             }
#         )

#     elif ACTIVE_MODEL == "offline":

#         return LiteLLMModel(
#             model_id=OLLAMA_MODEL,
#             params={
#                 "temperature": 0,
#                 # "max_tokens": 8000,
#                 "api_base": OLLAMA_BASE_URL,
#             }
#         )

#     else:

#         raise ValueError(
#             f"Unsupported ACTIVE_MODEL: {ACTIVE_MODEL}"
#         )

def get_llm(json_mode: bool = True):

    print(f"\nUsing Model : {ACTIVE_MODEL} | json_mode={json_mode}\n")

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

    else:

        raise ValueError(f"Unsupported ACTIVE_MODEL: {ACTIVE_MODEL}")