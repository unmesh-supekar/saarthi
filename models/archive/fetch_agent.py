import sys
sys.path.append(r'C:\Users\unmes\agent_dev\project_management')

from deepagents import create_deep_agent
from langchain.agents import create_agent
from models.services.fetch_records import FetchRecords
from typing import Optional
from langchain_core.tools import tool
from models.services.fetch_records import FetchRecords
from pprint import pprint
from utils.llm_manager import get_llm
from prompts.fetch_agent_prompt import system_prompt
from langfuse.langchain import CallbackHandler

fetcher = FetchRecords()
langfuse_handler = CallbackHandler()

# @tool
# def fetchrecord_tool(
#     table_name: str,
#     filters: Optional[dict] = None,
#     limit: int = 10,
#     offset: int = 0,
#     sort_by: str = "sys_created_on",
#     # descending: bool = True,
# ):
#     """
#     Fetch records from ServiceNow.

#     Use for incidents, changes, problems, tasks, and requests.

#     filters must contain ServiceNow field names."""

#     print("\n" + "=" * 60)
#     print("SERVICE NOW TOOL CALLED")
#     print(f"table_name : {table_name}")
#     print(f"filters    : {filters}")
#     print(f"limit      : {limit}")
#     print(f"offset     : {offset}")
#     print(f"sort_by    : {sort_by}")
#     print("=" * 60)

#     # fetched =  fetcher.fetch(
#     #     table_name=table_name,
#     #     filters=filters,
#     #     limit=limit,
#     #     offset=offset,
#     #     sort_by=sort_by,
#     #     descending=True,
#     # )

#     # return fetched

#     try:
#         result = fetcher.fetch(
#             table_name=table_name,
#             filters=filters,
#             limit=limit,
#             offset=offset,
#             sort_by=sort_by,
#             descending=True,
#         )

#         print("\nSERVICE NOW RESULT:")
#         pprint(result)

#         return result

#     except Exception as e:
#         print(f"\nSERVICE NOW ERROR: {e}")

#         return {
#             "success": False,
#             "table": table_name,
#             "records": [],
#             "error": str(e),
#         }

@tool
def fetchrecord_tool(
    table_name: str,
    filters: dict | None = None,
    fields: list[str] | None = None,
    limit: int = 10,
    offset: int = 0,
    sort_by: str = "sys_created_on",
    descending: bool = True,
):
    """
    Fetch records from ServiceNow using filters, sorting and pagination.
    Returns the complete fetch result including records, count, query and errors.
    """

    try:
        fetcher = FetchRecords()

        result = fetcher.fetch(
            table_name=table_name,
            filters=filters,
            fields=fields,
            limit=limit,
            offset=offset,
            sort_by=sort_by,
            descending=descending,
        )

        return result

    except Exception as e:

        return {
            "success": False,
            "table": table_name,
            "query": "",
            "count": 0,
            "records": [],
            "error": str(e),
        }

llm = get_llm()
# llm = llm.bind_tools([fetchrecord_tool])

agent = create_agent(
    model=llm,
    tools= [fetchrecord_tool],
    system_prompt= system_prompt
)


if __name__ == "__main__":
    print("agent")
    try:
        res = agent.invoke(
            {"messages": [{"role": "user",
                            "content": "Fetch the latest 50 incidents from the last month. Group them by priority and state, identify the top 5 recurring issue types, calculate the percentage of incidents that are still active, and summarize the major operational problems."}]},
            config={"callbacks": [langfuse_handler]}
        )
    except Exception as e:
        print("LLM FAILED:", e)   

    for i, msg in enumerate(res["messages"], 1):

        print(f"\n{'=' * 70}")
        print(f"MESSAGE {i}")
        print(f"{'=' * 70}")

        print("Type:", type(msg).__name__)
        print("Content:", repr(msg.content))

        if hasattr(msg, "tool_calls"):
            print("Tool calls:", msg.tool_calls)

        if hasattr(msg, "usage_metadata"):
            print("Usage:", msg.usage_metadata)
    # for i, msg in enumerate(res["messages"], 1):
    #     print(f"\nMessage {i}")
    #     print("-" * 50)
    #     print(type(msg).__name__)
    #     pprint(msg)
    print("\n" + "=" * 70)
    print("FINAL RESPONSE")
    print("=" * 70)

    final_message = res["messages"][-1]

    print(final_message.content)

    print("=" * 70)