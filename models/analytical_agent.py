import sys

sys.path.append(
    r"C:\Users\unmes\agent_dev\project_management"
)

from strands import Agent
import json
from pprint import pprint
from utils.llm_manager import get_llm
from prompts.analytical_agent_prompt import ANALYTICAL_PROMPT
from models.fetch_records import FetchRecords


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

        # # 1. Simple count
        # "How many incidents are currently open?",

        # # 2. Count + time filter
        # "How many incidents were created last month?",

        # # 3. Count + filter
        # "How many P1 incidents are currently open?",

        # 4. Group by
        "Show me the number of incidents by priority.",

        # # 5. Top N
        # "What are the top 5 incident categories by count?",

        # # 6. Group by + filter
        # "How many active incidents are assigned to each assignment group?",

        # # 7. Time comparison
        # "Compare the number of incidents created in Q3 and Q4.",

        # # 8. Average
        # "What is the average resolution time for incidents?",
    ]

    fetcher = FetchRecords()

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

            # --------------------------------
            # 2. EXTRACT QUERY INFORMATION
            # --------------------------------

            table_name = query_data["table"]

            service_now_query = query_data["filter"]

            limit = query_data["limit"]

            aggregation = query_data["aggregation"]

            # --------------------------------
            # 3. HIT SERVICENOW PDI
            # --------------------------------

            fetch_result = fetcher.fetch(
                table_name=table_name,
                query=service_now_query,
                limit=limit,
            )

            # --------------------------------
            # 4. PRINT RESULT
            # --------------------------------

            print("\nFETCH RESULT")
            print("=" * 70)

            print(f"Table : {fetch_result['table']}")
            print(f"Query : {fetch_result['query']}")
            print(f"Count : {fetch_result['count']}")
            print(f"Aggregation : {aggregation}")
            print(f"Error : {fetch_result['error']}")

            # --------------------------------
            # 4. CALCULATE ANALYTICAL RESULT
            # --------------------------------

            if fetch_result["success"]:

                records = fetch_result["records"]

                if aggregation == "count":

                    group_by = query_data["group_by"]

                    if group_by:

                        counts = {}

                        for record in records:

                            key = tuple(
                                record.get(field, "Unknown")
                                for field in group_by
                            )

                            counts[key] = counts.get(key, 0) + 1

                        print("\nANALYTICAL RESULT")
                        print("=" * 70)

                        for key, count in sorted(counts.items()):
                            print(f"{key[0]} : {count} incidents")

                    else:
                        print(f"Total incidents: {len(records)}")

            else:
                print("ServiceNow error:", fetch_result["error"])

        except Exception as e:

            print("\nERROR")
            print("=" * 70)

            print(e)