import sys

sys.path.append(
    r"C:\Users\unmes\agent_dev\project_management"
)

from strands import Agent
import json
from utils.llm_manager import get_llm
from prompts.categorization_agent_prompt import CATEGORIZATION_PROMPT


llm = get_llm()


agent = Agent(
    model=llm,
    system_prompt=CATEGORIZATION_PROMPT,
)


def categorize_query(user_query: str):

    response = agent(user_query) 

    return response


if __name__ == "__main__":

    test_queries = [
        "Hi",
        "How are you?",
        "Compare P1 incidents in Q3 vs Q4",
        "How many incidents were created last month?",
        "What are the top 5 recurring incident types?",
        "What is INC123000 about?",
        "Give me the RCA for INC123000",
        "Summarize incident INC123000",
    ]

    for query in test_queries:

        print("\n" + "=" * 70)
        print("USER QUERY")
        print("=" * 70)

        # print(query)

        try:
            result = categorize_query(query)

            response = result.message

            category_json = response["content"][1]["text"]

            category_data = json.loads(category_json)

            category = category_data["category"]

            print(category)
            if category == "conversation":
                print("→ Route to Conversation Agent")

            elif category == "analytical":
                print("→ Route to Analytical Agent")

            elif category == "operational":
                print("→ Route to Operational Agent")

            else:
                print(f"→ Unknown category: {category}")

            # response = categorize_query(query)

            # print("\nCATEGORY RESPONSE")
            # print("=" * 70)

            # print(response.message)

        except Exception as e:

            print("\nERROR")
            print("=" * 70)

            print(e)