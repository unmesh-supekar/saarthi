
import sys

sys.path.append(
    r"C:\Users\unmes\agent_dev\project_management"
)

import json

from strands import Agent

from utils.llm_manager import get_llm
from prompts.operational_agent_prompt import OPERATIONAL_PROMPT


class OperationalAgent:

    def __init__(self):
        self.agent = Agent(
            model=get_llm(),
            system_prompt=OPERATIONAL_PROMPT,
        )

    def generate_query(self, user_query: str) -> dict:
        response = self.agent(user_query)
        output = str(response).strip()

        # Remove Markdown code fences if present.
        if output.startswith("```"):
            output = output.split("\n", 1)[-1]
            output = output.removesuffix("```").strip()

        plan = json.loads(output)

        if not isinstance(plan, dict):
            raise ValueError("Expected a JSON object.")

        if not isinstance(plan.get("queries"), list):
            raise ValueError("Missing or invalid queries list.")

        return plan


if __name__ == "__main__":
    from models.services.fetch_records import FetchRecords

    agent = OperationalAgent()
    fetcher = FetchRecords()

    test_queries = [
        # "Find the latest 5 incident. Give only incident numbers no details",
        # "Find the latest 3 change requests. Give only their numbers, no details",
        # "Get incident INC0000601.",
        # "Find incidents related to SAP access issues.",
        "Summarize incident INC0000601.",
        # "Perform root cause analysis for CHG0000014.",
        # "Find similar incidents related to network connectivity.",
        # "Find the latest change request.",
        # "Find problems related to database performance.",
        # "Find incidents assigned to the Network team.",
    ]

    for user_query in test_queries:
        print("\n" + "=" * 70)
        print(f"User Query: {user_query}")
        print("=" * 70)

        try:
            # Step 1: Generate the operational query plan.
            plan = agent.generate_query(user_query)

            print("\nGenerated Plan:")
            print(json.dumps(plan, indent=4))

            # Step 2: Fetch records.
            queries = plan.get("queries", [])

            if not queries:
                print("\nNo queries generated. Skipping fetch.")
                continue

            for query in queries:
                table = query["table"]
                encoded_query = query.get("filter", "")
                limit = query.get("limit", 10)

                # Extract fields before normalizing them.
                fields = query.get("fields", [])

                # Normalize fields to a flat list of strings.
                if isinstance(fields, str):
                    fields = [fields]
                elif isinstance(fields, list):
                    fields = [
                        field
                        for item in fields
                        for field in (
                            item if isinstance(item, list) else [item]
                        )
                        if isinstance(field, str)
                    ]
                else:
                    fields = []

                print(f"\nFetching from table: {table}")
                print(f"Encoded query: {encoded_query}")
                print(f"Fields: {fields}")
                print(f"Limit: {limit}")

                result = fetcher.fetch(
                    table_name=table,
                    query=encoded_query,
                    limit=limit,
                    fields=fields,
                )

                if not result["success"]:
                    print(f"\nFetch failed: {result['error']}")
                    continue

                # Display only requested fields when appropriate.
                if fields == ["number"]:
                    print("\nIncident numbers:")
                    for record in result["records"]:
                        print(record.get("number", ""))
                else:
                    print("\nFetch Result:")
                    print(
                        json.dumps(
                            result,
                            indent=4,
                            default=str,
                        )
                    )

        except Exception as e:
            print(f"\nError: {type(e).__name__}: {e}")