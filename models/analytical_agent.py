import sys

sys.path.append(
    r"C:\Users\unmes\agent_dev\project_management"
)

from strands import Agent
import json

from utils.llm_manager import get_llm
from prompts.analytical_agent_prompt import ANALYTICAL_PROMPT


llm = get_llm()


agent = Agent(
    model=llm,
    system_prompt=ANALYTICAL_PROMPT,
)


def analyze_query(user_query: str):

    response = agent(user_query)

    return response


if __name__ == "__main__":

    test_queries = [
        "How many incidents were created last month?",
        "Show me the 5 latest P1 incidents",
        "Compare P1 incidents in Q3 vs Q4",
        "What are the top 5 recurring incident types?",
        "Show me incidents assigned to the Network team",
        "How many incidents are currently open?",
        "Show me the latest 10 incidents updated yesterday",
    ]

    for query in test_queries:

        print("\n" + "=" * 70)
        print("USER QUERY")
        print("=" * 70)

        print(query)

        try:

            result = analyze_query(query)

            response = result.message

            query_json = response["content"][1]["text"]

            query_data = json.loads(query_json)

            print("\nQUERY PLAN")
            print("=" * 70)

            print(
                json.dumps(
                    query_data,
                    indent=4
                )
            )

        except Exception as e:

            print("\nERROR")
            print("=" * 70)

            print(e)