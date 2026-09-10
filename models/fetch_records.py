# import sys
# sys.path.append(r'C:\Users\unmes\agent_dev\project_management')

# from models.base_client import ServiceNowClient
# from pprint import pprint
# from datetime import datetime, timedelta
# from models.context_manager import ContextManager

# class FetchRecords:
#     def __init__(self):
#         self.client = ServiceNowClient()
#         self.context_manager = ContextManager()

#     def _build_filter_query(self, field: str, value) -> str:

#         if value is None:
#             return ""

#         # Boolean
#         if isinstance(value, bool):
#             return f"{field}={str(value).lower()}"

#         # String filters
#         if isinstance(value, str):

#             normalized = value.strip().lower()

#             # -----------------------------------------
#             # Relative date filters
#             # -----------------------------------------

#             if normalized in {
#                 "last week",
#                 "onlast week",
#                 "onelast week",
#                 "last 1 week",
#                 "last 1 week's",
#                 "past week",
#             }:

#                 end = datetime.now()
#                 start = end - timedelta(days=7)

#                 start_str = start.strftime("%Y-%m-%d %H:%M:%S")
#                 end_str = end.strftime("%Y-%m-%d %H:%M:%S")

#                 return (
#                     f"{field}>={start_str}"
#                     f"^{field}<={end_str}"
#                 )

#             # -----------------------------------------
#             # Today
#             # -----------------------------------------

#             if normalized in {"today", "ontoday"}:

#                 start = datetime.now().replace(
#                     hour=0,
#                     minute=0,
#                     second=0,
#                     microsecond=0,
#                 )

#                 end = start + timedelta(days=1)

#                 return (
#                     f"{field}>={start.strftime('%Y-%m-%d %H:%M:%S')}"
#                     f"^{field}<{end.strftime('%Y-%m-%d %H:%M:%S')}"
#                 )

#             # -----------------------------------------
#             # Yesterday
#             # -----------------------------------------

#             if normalized in {"yesterday", "onyesterday"}:

#                 end = datetime.now().replace(
#                     hour=0,
#                     minute=0,
#                     second=0,
#                     microsecond=0,
#                 )

#                 start = end - timedelta(days=1)

#                 return (
#                     f"{field}>={start.strftime('%Y-%m-%d %H:%M:%S')}"
#                     f"^{field}<{end.strftime('%Y-%m-%d %H:%M:%S')}"
#                 )

#             # -----------------------------------------
#             # LIKE
#             # -----------------------------------------

#             if "*" in value:
#                 value = value.replace("*", "")
#                 return f"{field}LIKE{value}"

#         # -----------------------------------------
#         # Normal equality
#         # -----------------------------------------

#         return f"{field}={value}"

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
#         """
#         Fetch records from any ServiceNow table.

#         Parameters
#         ----------
#         table_name : str
#             ServiceNow table name
#             Example: incident, change_request, task, problem

#         filters : dict
#             Dictionary of ServiceNow field-value pairs.

#             Example:
#             {
#                 "priority": 1,
#                 "state": 2,
#                 "active": True
#             }

#         fields : list
#             Fields to return.

#         limit : int
#             Maximum records.

#         offset : int
#             Pagination offset.

#         sort_by : str
#             Field to sort on.

#         descending : bool
#             True -> latest first.
#         """

#         try:

#             query = []

#             # -------------------------
#             # Dynamic Filters
#             # -------------------------

#             if filters:

#                 for field, value in filters.items():

#                     filter_query = self._build_filter_query(
#                         field,
#                         value
#                     )

#                     if filter_query:
#                         query.append(filter_query)

#             # if filters:

#             #     for field, value in filters.items():

#             #         if value is None:
#             #             continue

#             #         # Boolean conversion
#             #         if isinstance(value, bool):
#             #             value = str(value).lower()

#             #         # LIKE search
#             #         elif isinstance(value, str) and "*" in value:
#             #             value = value.replace("*", "")
#             #             query.append(f"{field}LIKE{value}")
#             #             continue

#             #         query.append(f"{field}={value}")
#             # if filters:

#             #     for field, value in filters.items():

#             #         filter_query = self._build_filter_query(
#             #             field,
#             #             value
#             #         )

#             #         if filter_query:
#             #             query.append(filter_query)

#             #         # if value is None:
#             #         #     continue

#             #         # --------------------------------
#             #         # Special date filters
#             #         # --------------------------------
#             #         if field == "sys_created_on":

#             #             if value == "last_week":
#             #                 query.append("sys_created_onONLast week")
#             #                 continue

#             #             if value == "today":
#             #                 query.append("sys_created_onONToday")
#             #                 continue

#             #             if value == "yesterday":
#             #                 query.append("sys_created_onONYesterday")
#             #                 continue

#             #         # --------------------------------
#             #         # Boolean
#             #         # --------------------------------
#             #         if isinstance(value, bool):
#             #             value = str(value).lower()

#             #         # --------------------------------
#             #         # LIKE search
#             #         # --------------------------------
#             #         elif isinstance(value, str) and "*" in value:
#             #             value = value.replace("*", "")
#             #             query.append(f"{field}LIKE{value}")
#             #             continue

#             #         # --------------------------------
#             #         # Exact match
#             #         # --------------------------------
#             #         query.append(f"{field}={value}")

#             # -------------------------
#             # Sorting
#             # -------------------------

#             if descending:
#                 query.append(f"ORDERBYDESC{sort_by}")
#             else:
#                 query.append(f"ORDERBY{sort_by}")

#             params = {
#                 "sysparm_query": "^".join(query),
#                 "sysparm_limit": limit,
#                 "sysparm_offset": offset,
#             }

#             # Optional fields
#             if fields:
#                 params["sysparm_fields"] = ",".join(fields)

#             response = self.client.get_records(
#                 table_name=table_name,
#                 params=params,
#             )

#             if not response["success"]:
#                 return {
#                     "success": False,
#                     "table": table_name,
#                     "query": params["sysparm_query"],
#                     "count": 0,
#                     "records": [],
#                     "error": response["error"],
#                 }

#             records = response["data"]

#             if records:
#                 processed_records = self.context_manager.prepare_context(
#                     table_name=table_name,
#                     records=records
#                 )
#                 print(type(processed_records))
#                 print("REPR----",repr(processed_records))
#             else:
#                 processed_records = []

#             return {
#                 "success": True,
#                 "table": table_name,
#                 "query": params["sysparm_query"],
#                 "count": len(processed_records),
#                 "records": processed_records,
#                 "error": None,
#             }

#         except Exception as e:

#             return {
#                 "success": False,
#                 "table": table_name,
#                 "query": "^".join(query) if "query" in locals() else "",
#                 "count": 0,
#                 "records": [],
#                 "error": str(e),
#             }


# if __name__ == "__main__":

#     # fetcher = FetchRecords()

#     # result = fetcher.fetch(
#     #     table_name="incident",
#     #     filters={
#     #         "priority": 1,
#     #         "active": True,
#     #     },
#     #     fields=[
#     #         "number",
#     #         "short_description",
#     #         "priority",
#     #         "state",
#     #         "sys_created_on",
#     #         "assignment_group"
#     #     ],
#     #     limit=5,
#     # )
#     fetcher = FetchRecords()

#     result = fetcher.fetch(
#         table_name="incident",
#         filters={
#             "sys_created_on": "ONELAST WEEK"
#         },
#         limit=10,
#         sort_by="sys_created_on",
#         descending=True,
#     )


#     pprint(result)


import sys

sys.path.append(
    r"C:\Users\unmes\agent_dev\project_management"
)

from pprint import pprint

from models.base_client import ServiceNowClient
from models.context_manager import ContextManager


class FetchRecords:

    def __init__(self):
        self.client = ServiceNowClient()
        self.context_manager = ContextManager()

    # =========================================================
    # BUILD FILTER QUERY
    # =========================================================

    def _build_filter_query(
        self,
        field: str,
        value
    ) -> str:

        if value is None:
            return ""

        # =====================================================
        # BOOLEAN
        # =====================================================

        if isinstance(value, bool):

            return (
                f"{field}="
                f"{str(value).lower()}"
            )

        # =====================================================
        # STRING FILTERS
        # =====================================================

        if isinstance(value, str):

            normalized = value.strip().lower()

            # =================================================
            # LAST CALENDAR WEEK
            # =================================================

            if normalized in {
                "last week",
                "onlast week",
                "onelast week",
            }:

                return f"{field}ONLast week"

            # =================================================
            # ROLLING LAST 7 DAYS
            # =================================================

            if normalized in {
                "last 7 days",
                "last 1 week",
                "last 1 week's",
                "past 7 days",
                "past week",
            }:

                return (
                    f"{field}>=javascript:gs.daysAgoStart(7)"
                    f"^{field}<=javascript:gs.nowDateTime()"
                )

            # =================================================
            # TODAY
            # =================================================

            if normalized in {
                "today",
                "ontoday",
            }:

                return f"{field}ONTODAY"

            # =================================================
            # YESTERDAY
            # =================================================

            if normalized in {
                "yesterday",
                "onyesterday",
            }:

                return f"{field}ONYESTERDAY"

            # =================================================
            # THIS WEEK
            # =================================================

            if normalized in {
                "this week",
                "onthis week",
            }:

                return f"{field}ONThis week"

            # =================================================
            # THIS MONTH
            # =================================================

            if normalized in {
                "this month",
                "onthis month",
            }:

                return f"{field}ONThis month"

            # =================================================
            # LAST MONTH
            # =================================================

            if normalized in {
                "last month",
                "onlast month",
            }:

                return f"{field}ONLast month"

            # =================================================
            # LIKE SEARCH
            # =================================================

            if "*" in value:

                value = value.replace("*", "")

                return (
                    f"{field}LIKE{value}"
                )

        # =====================================================
        # NORMAL EQUALITY
        # =====================================================

        return f"{field}={value}"

    # =========================================================
    # FETCH RECORDS
    # =========================================================

    def fetch(
        self,
        table_name: str,
        filters: dict | None = None,
        fields: list[str] | None = None,
        limit: int = 10,
        offset: int = 0,
        sort_by: str = "sys_created_on",
        descending: bool = True,
    ):

        try:

            query = []

            # =================================================
            # FILTERS
            # =================================================

            if filters:

                for field, value in filters.items():

                    filter_query = (
                        self._build_filter_query(
                            field,
                            value
                        )
                    )

                    if filter_query:
                        query.append(
                            filter_query
                        )

            # =================================================
            # SORTING
            # =================================================

            if descending:

                query.append(
                    f"ORDERBYDESC{sort_by}"
                )

            else:

                query.append(
                    f"ORDERBY{sort_by}"
                )

            # =================================================
            # PARAMETERS
            # =================================================

            params = {
                "sysparm_query": "^".join(query),
                "sysparm_limit": limit,
                "sysparm_offset": offset,
            }

            # =================================================
            # OPTIONAL FIELDS
            # =================================================

            if fields:

                params["sysparm_fields"] = (
                    ",".join(fields)
                )

            # =================================================
            # SERVICE NOW REQUEST
            # =================================================

            response = self.client.get_records(
                table_name=table_name,
                params=params,
            )

            # =================================================
            # REQUEST FAILED
            # =================================================

            if not response["success"]:

                return {
                    "success": False,
                    "table": table_name,
                    "query": params[
                        "sysparm_query"
                    ],
                    "count": 0,
                    "records": [],
                    "error": response["error"],
                }

            # =================================================
            # RAW RECORDS
            # =================================================

            records = response["data"]

            # =================================================
            # CONTEXT MANAGER
            # =================================================

            if records:

                processed_records = (
                    self.context_manager.prepare_context(
                        table_name=table_name,
                        records=records
                    )
                )

            else:

                processed_records = []

            # =================================================
            # RESULT
            # =================================================

            return {
                "success": True,
                "table": table_name,
                "query": params[
                    "sysparm_query"
                ],
                "count": len(
                    processed_records
                ),
                "records": processed_records,
                "error": None,
            }

        except Exception as e:

            return {
                "success": False,
                "table": table_name,
                "query": (
                    "^".join(query)
                    if "query" in locals()
                    else ""
                ),
                "count": 0,
                "records": [],
                "error": str(e),
            }


# =============================================================
# TEST
# =============================================================

if __name__ == "__main__":

    fetcher = FetchRecords()

    result = fetcher.fetch(
        table_name="incident",

        filters={
            "sys_created_on": "past 7 days"
        },

        limit=10,

        sort_by="sys_created_on",

        descending=True,
    )

    pprint(result)