import sys
import json

sys.path.append(
    r"C:\Users\unmes\agent_dev\project_management"
)

from strands import Agent
from utils.llm_manager import get_llm
from prompts.analytical_agent_prompt import ANALYTICAL_PROMPT


class AnalyticalAgent:

    def __init__(self):
        # self.agent = Agent(
        #     model=get_llm(),
        #     system_prompt=ANALYTICAL_PROMPT,
        # )
        self.agent = Agent(
        model=get_llm(json_mode=False),
        system_prompt=ANALYTICAL_PROMPT
)

    def analyze_query(self, user_query: str) -> dict:
        """Convert a user's analytical question into a retrieval plan."""

        response = self.agent(user_query)
        output = str(response).strip()

        # Remove Markdown code fences if present.
        if output.startswith("```"):
            output = output.split("\n", 1)[-1]
            output = output.removesuffix("```").strip()

        plan = json.loads(output)

        if not isinstance(plan, dict):
            raise ValueError("Expected a JSON object.")

        if not isinstance(plan.get("queries"), list) or not plan["queries"]:
            raise ValueError("Missing or invalid queries list.")

        return plan


if __name__ == "__main__":

    analytical_agent = AnalyticalAgent()

    test_queries = [
        "Show me the number of incidents by priority.",
        "How many incidents are currently open?",
        "How many active incidents are assigned to each assignment group?",
        "What percentage of incidents are still active?",
    ]

    for query in test_queries:

        print("\n" + "=" * 70)
        print("USER QUERY")
        print("=" * 70)
        print(query)

        try:
            query_plan = analytical_agent.analyze_query(query)

            print("\nQUERY PLAN")
            print("=" * 70)
            print(json.dumps(query_plan, indent=4))

        except Exception as e:
            print("\nERROR")
            print("=" * 70)
            print(e)