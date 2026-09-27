# import sys

# sys.path.append(
#     r"C:\Users\unmes\agent_dev\project_management"
# )

# from pprint import pprint

# from models.base_client import ServiceNowClient
# from models.context_manager import ContextManager


# class FetchRecords:

#     def __init__(self):
#         self.client = ServiceNowClient()
#         self.context_manager = ContextManager()

#     # =========================================================
#     # BUILD FILTER QUERY
#     # =========================================================

#     def _build_filter_query(
#         self,
#         field: str,
#         value
#     ) -> str:

#         if value is None:
#             return ""

#         # =====================================================
#         # BOOLEAN
#         # =====================================================

#         if isinstance(value, bool):

#             return (
#                 f"{field}="
#                 f"{str(value).lower()}"
#             )

#         # =====================================================
#         # STRING FILTERS
#         # =====================================================

#         if isinstance(value, str):

#             normalized = value.strip().lower()

#             # =================================================
#             # LAST CALENDAR WEEK
#             # =================================================

#             if normalized in {
#                 "last week",
#                 "onlast week",
#                 "onelast week",
#             }:

#                 return f"{field}ONLast week"

#             # =================================================
#             # ROLLING LAST 7 DAYS
#             # =================================================

#             if normalized in {
#                 "last 7 days",
#                 "last 1 week",
#                 "last 1 week's",
#                 "past 7 days",
#                 "past week",
#             }:

#                 return (
#                     f"{field}>=javascript:gs.daysAgoStart(7)"
#                     f"^{field}<=javascript:gs.nowDateTime()"
#                 )

#             # =================================================
#             # TODAY
#             # =================================================

#             if normalized in {
#                 "today",
#                 "ontoday",
#             }:

#                 return f"{field}ONTODAY"

#             # =================================================
#             # YESTERDAY
#             # =================================================

#             if normalized in {
#                 "yesterday",
#                 "onyesterday",
#             }:

#                 return f"{field}ONYESTERDAY"

#             # =================================================
#             # THIS WEEK
#             # =================================================

#             if normalized in {
#                 "this week",
#                 "onthis week",
#             }:

#                 return f"{field}ONThis week"

#             # =================================================
#             # THIS MONTH
#             # =================================================

#             if normalized in {
#                 "this month",
#                 "onthis month",
#             }:

#                 return f"{field}ONThis month"

#             # =================================================
#             # LAST MONTH
#             # =================================================

#             if normalized in {
#                 "last month",
#                 "onlast month",
#             }:

#                 return f"{field}ONLast month"

#             # =================================================
#             # LIKE SEARCH
#             # =================================================

#             if "*" in value:

#                 value = value.replace("*", "")

#                 return (
#                     f"{field}LIKE{value}"
#                 )

#         # =====================================================
#         # NORMAL EQUALITY
#         # =====================================================

#         return f"{field}={value}"

#     # =========================================================
#     # FETCH RECORDS
#     # =========================================================

#     def fetch(
#         self,
#         table_name: str,
#         filters: dict | None = None,
#         fields: list[str] | None = None,
#         limit: int = 10,
#         offset: int = 0,
#         sort_by: str = "sys_created_on",
#         descending: bool = True,
#     ):

#         try:

#             query = []

#             # =================================================
#             # FILTERS
#             # =================================================

#             if filters:

#                 for field, value in filters.items():

#                     filter_query = (
#                         self._build_filter_query(
#                             field,
#                             value
#                         )
#                     )

#                     if filter_query:
#                         query.append(
#                             filter_query
#                         )

#             # =================================================
#             # SORTING
#             # =================================================

#             if descending:

#                 query.append(
#                     f"ORDERBYDESC{sort_by}"
#                 )

#             else:

#                 query.append(
#                     f"ORDERBY{sort_by}"
#                 )

#             # =================================================
#             # PARAMETERS
#             # =================================================

#             params = {
#                 "sysparm_query": "^".join(query),
#                 "sysparm_limit": limit,
#                 "sysparm_offset": offset,
#             }

#             # =================================================
#             # OPTIONAL FIELDS
#             # =================================================

#             if fields:

#                 params["sysparm_fields"] = (
#                     ",".join(fields)
#                 )

#             # =================================================
#             # SERVICE NOW REQUEST
#             # =================================================

#             response = self.client.get_records(
#                 table_name=table_name,
#                 params=params,
#             )

#             # =================================================
#             # REQUEST FAILED
#             # =================================================

#             if not response["success"]:

#                 return {
#                     "success": False,
#                     "table": table_name,
#                     "query": params[
#                         "sysparm_query"
#                     ],
#                     "count": 0,
#                     "records": [],
#                     "error": response["error"],
#                 }

#             # =================================================
#             # RAW RECORDS
#             # =================================================

#             records = response["data"]

#             # =================================================
#             # CONTEXT MANAGER
#             # =================================================

#             if records:

#                 processed_records = (
#                     self.context_manager.prepare_context(
#                         table_name=table_name,
#                         records=records
#                     )
#                 )

#             else:

#                 processed_records = []

#             # =================================================
#             # RESULT
#             # =================================================

#             return {
#                 "success": True,
#                 "table": table_name,
#                 "query": params[
#                     "sysparm_query"
#                 ],
#                 "count": len(
#                     processed_records
#                 ),
#                 "records": processed_records,
#                 "error": None,
#             }

#         except Exception as e:

#             return {
#                 "success": False,
#                 "table": table_name,
#                 "query": (
#                     "^".join(query)
#                     if "query" in locals()
#                     else ""
#                 ),
#                 "count": 0,
#                 "records": [],
#                 "error": str(e),
#             }


# # =============================================================
# # TEST
# # =============================================================

# if __name__ == "__main__":

#     fetcher = FetchRecords()

#     result = fetcher.fetch(
#         table_name="incident",

#         filters={
#             "sys_created_on": "past 30 days"
#         },

#         limit=10,

#         sort_by="sys_created_on",

#         descending=True,
#     )

#     pprint(result)

import sys
sys.path.append(r'C:\Users\unmes\agent_dev\project_managementy')
from pprint import pprint
# from models.base_client import ServiceNowClient
from strands import Agent
from strands.models.litellm import LiteLLMModel

# system_prompt = ("You are a servicenow query builder."
# "Your task is to understand the user query and convert it to servicenow query"
# "The query should be generated in a key value pair"
# "Select the appropriate servicenow table according to the query"
# ) 

system_prompt="""
You are a ServiceNow query builder.

Your job is to understand the user's request and convert it
into a ServiceNow table and filter.

Rules:

1. Select the most appropriate ServiceNow table.
2. Convert the user's requirements into ServiceNow field/value filters.
3. Use ServiceNow field names, not natural language field names.
4. Return only the requested structured information.
5. Do not execute the query.
"""

class FetchRecords:

    def __init__(self):
        self.model = LiteLLMModel(
            model_id="ollama/qwen3:8b",
            params={
                "temperature": 0.2,
                # "max_tokens": 1000,
            }
        )
        self.agent = Agent(
            model=self.model,
            system_prompt= system_prompt
        )



    def create_filter_agent(self,user_query):
        """
        Create filters based on user query
         
        """
        response = self.agent(user_query)
        return response


if __name__ == "__main__":
    fr = FetchRecords()
    query = "Fetch me latest 5 incidents and tell me what are they about"
    filter = fr.create_filter_agent(user_query=query)
    pprint(filter)


        
