import sys
sys.path.append(r"C:\Users\unmes\agent_dev\project_management")

import json

from strands import Agent
from utils.llm_manager import get_llm
from prompts.analytical_responder_prompt import ANALYTICAL_RESPONDER_PROMPT


class AnalyticalResponder:

    def __init__(self):
        self.llm = get_llm(json_mode=True)

    # ---------------------------------------------------------
    # DERIVED METRICS (computed in Python, never trusted to the LLM)
    # ---------------------------------------------------------

    @staticmethod
    def _is_scalar_result(result: dict) -> bool:
        return (
            result.get("success")
            and not result.get("group_by")
            and len(result.get("rows", [])) == 1
            and "value" in result["rows"][0]
        )

    def compute_derived_metrics(self, results: list[dict]):
        """When exactly two scalar (non-grouped) results are present,
        pre-compute every plausible comparison number so the responder
        LLM never has to do arithmetic itself."""

        scalar_results = [r for r in results if self._is_scalar_result(r)]

        if len(scalar_results) != 2:
            return None

        first, second = scalar_results[0], scalar_results[1]
        a = first["rows"][0]["value"]
        b = second["rows"][0]["value"]

        if a is None or b is None:
            return None

        derived = {
            "label_a": first["label"],
            "value_a": a,
            "label_b": second["label"],
            "value_b": b,
            "difference": a - b,
        }

        if b != 0:
            derived["a_percent_of_b"] = round((a / b) * 100, 1)
        if a != 0:
            derived["b_percent_of_a"] = round((b / a) * 100, 1)
            derived["percent_change_a_to_b"] = round(((b - a) / a) * 100, 1)

        return derived

    # ---------------------------------------------------------
    # LLM CALL
    # ---------------------------------------------------------

    def ask_llm(self, payload: dict) -> dict:
        agent = Agent(
            model=self.llm,
            system_prompt=ANALYTICAL_RESPONDER_PROMPT,
            callback_handler=None,
        )

        output = str(agent(json.dumps(payload, default=str))).strip()

        if output.startswith("```"):
            output = output.split("\n", 1)[-1]
            output = output.removesuffix("```").strip()

        return json.loads(output)

    # ---------------------------------------------------------
    # RESPOND
    # ---------------------------------------------------------

    def respond(self, user_question: str, retrieval_result: dict) -> dict:

        results = retrieval_result.get("results", [])

        if not retrieval_result.get("success") or not results:
            return {
                "answer": "I couldn't retrieve the data needed to answer that.",
                "data": {},
                "visualization": {
                    "type": "none",
                    "title": "",
                    "x": None,
                    "y": None,
                },
            }

        derived_metrics = self.compute_derived_metrics(results)

        payload = {
            "question": user_question,
            "results": results,
            "derived_metrics": derived_metrics,
        }

        try:
            return self.ask_llm(payload)
        except Exception as e:
            return {
                "answer": "I retrieved the data but couldn't format a final answer.",
                "data": {"error": str(e)},
                "visualization": {
                    "type": "none",
                    "title": "",
                    "x": None,
                    "y": None,
                },
            }


if __name__ == "__main__":

    import time
    from models.agents.analytical_agent import AnalyticalAgent
    from models.retrievers.analytical_retriever import AnalyticalRetriever

    test_questions = [
        "How many incidents are currently open?",
        "Show me the number of incidents by priority.",
        "What are the top 3 incident categories by count?",
        "What percentage of incidents are still active?",
        "Compare the number of incidents created in Q3 and Q4 2026.",
    ]

    agent = AnalyticalAgent()
    retriever = AnalyticalRetriever()
    responder = AnalyticalResponder()

    for index, question in enumerate(test_questions):

        if index > 0:
            print("\nWaiting a few seconds before the next question...")
            time.sleep(5)

        print("\n" + "=" * 70)
        print("USER QUESTION")
        print("=" * 70)
        print(question)

        try:
            plan = agent.analyze_query(question)
            retrieval_result = retriever.retrieve(plan)

            print("\n--- Retrieved / Aggregated ---")
            print(json.dumps(retrieval_result, indent=4, default=str))

            final = responder.respond(question, retrieval_result)

            print("\n--- Final Response ---")
            print(json.dumps(final, indent=4, default=str))

        except Exception as e:
            print("\nERROR")
            print(f"{type(e).__name__}: {e}")