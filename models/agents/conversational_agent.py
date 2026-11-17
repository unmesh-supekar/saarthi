import sys
sys.path.append(r"C:\Users\unmes\agent_dev\project_management")

from strands import Agent
from utils.llm_manager import get_llm
from prompts.conversation_agent_prompt import CONVERSATION_PROMPT


class ConversationAgent:
    """Single-call conversational agent. Handles chit-chat, general
    ServiceNow knowledge, follow-up/clarification, and ambiguous
    fallback questions. Never fetches or states live instance data."""

    def __init__(self):
        self.llm = get_llm(json_mode=False)

    @staticmethod
    def build_context(history: list[dict]) -> str:
        """history: a list of {"role": "user"|"assistant", "text": str},
        oldest first. Only the last few turns are kept to stay light."""

        if not history:
            return "(no prior conversation)"

        recent = history[-6:]
        lines = [f"{turn.get('role', 'user')}: {turn.get('text', '')}" for turn in recent]
        return "\n".join(lines)

    def respond(self, user_question: str, history: list[dict] = None) -> dict:

        context = self.build_context(history or [])

        agent = Agent(
            model=self.llm,
            system_prompt=CONVERSATION_PROMPT,
            callback_handler=None,
        )

        user_message = (
            f"RECENT CONVERSATION:\n{context}\n\n"
            f"CURRENT MESSAGE:\n{user_question}"
        )

        answer = str(agent(user_message)).strip()

        return {"answer": answer}


if __name__ == "__main__":

    import time

    conversation_agent = ConversationAgent()

    history = []

    test_turns = [
        "hi, what can you do?",
        "what's the difference between an incident and a problem in ServiceNow?",
        "can you explain that last answer more simply?",
        "how many incidents are open right now?",
        "tell me something",
    ]

    for index, question in enumerate(test_turns):

        if index > 0:
            print("\nWaiting a few seconds before the next message...")
            time.sleep(3)

        print("\n" + "=" * 70)
        print("USER MESSAGE")
        print("=" * 70)
        print(question)

        try:
            result = conversation_agent.respond(question, history)

            print("\n--- Response ---")
            print(result["answer"])

            history.append({"role": "user", "text": question})
            history.append({"role": "assistant", "text": result["answer"]})

        except Exception as e:
            print("\nERROR")
            print(f"{type(e).__name__}: {e}")