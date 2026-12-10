import sys
sys.path.append(r"C:\Users\unmes\agent_dev\project_management")

from models.services.base_client import ServiceNowClient
from pprint import pprint
import time


class FetchRecords:

    def __init__(self):
        self.client = ServiceNowClient()

    def build_query(self, filters: dict | None = None):
        """
        Convert filters into a ServiceNow encoded query.

        Example:
            {
                "priority": "1",
                "active": "true"
            }

        becomes:

            priority=1^active=true
        """

        if not filters:
            return "ORDERBYDESCsys_created_on"

        query_parts = []

        for field, value in filters.items():

            if value is None:
                continue

            # Boolean
            if isinstance(value, bool):
                value = str(value).lower()

            # LIKE search
            if isinstance(value, str) and "*" in value:
                value = value.replace("*", "")
                query_parts.append(f"{field}LIKE{value}")
                continue

            # Normal equality
            query_parts.append(f"{field}={value}")

        # Always return latest records first
        query_parts.append("ORDERBYDESCsys_created_on")

        return "^".join(query_parts)

    def fetch(
        self,
        table_name: str,
        query: str = "",
        limit: int = 10,
        offset: int = 0,
        fields: list[str] | None = None,
        display_value: bool = True
    ):
        # Default to newest records first.
        if not query:
            query = "ORDERBYDESCsys_created_on"


        params = {
            "sysparm_query": query,
            "sysparm_limit": limit,
            "sysparm_offset": offset,
            "sysparm_display_value": "true" if display_value else "false",
            "sysparm_exclude_reference_link": "true",
        }
        
        # Return only the requested fields
        if fields:
            params["sysparm_fields"] = ",".join(fields)

        response = self.client.get_records(
            table_name=table_name,
            params=params,
        )

        if not response["success"]:

            return {
                "success": False,
                "table": table_name,
                "query": query,
                "count": 0,
                "records": [],
                "error": response["error"],
            }

        records = response["data"]

        return {
            "success": True,
            "table": table_name,
            "query": query,
            "count": len(records),
            "records": records,
            "error": None,
        }

if __name__ == "__main__":

    fetcher = FetchRecords()

    tables = [
        "incident",
        "change_request",
        "task",
        "problem"
    ]

    for table in tables:
        result = fetcher.fetch(
            table_name=table,
            limit=1
        )

        if result["success"]:
            print(f"✅ {table} table is accessible")
        else:
            print(f"❌ {table} table is NOT accessible")
            print(f"   Error: {result['error']}")

# if __name__ == "__main__":

#     fetcher = FetchRecords()

#     text_fields = ["description", "work_notes", "comments", "close_notes"]

#     fields = [
#         "number", "short_description", "state", "priority", "category",
#         "subcategory", "assignment_group", "assigned_to", "cmdb_ci",
#         "business_service", "close_code", "caused_by",
#     ] + text_fields

#     result = fetcher.fetch(
#         table_name="incident",
#         limit=20,
#         fields=fields,
#     )

#     if not result["success"]:
#         print(f"Fetch failed: {result['error']}")

#     else:
#         rows = []

#         for record in result["records"]:

#             lengths = {f: len(record.get(f) or "") for f in text_fields}

#             filled = sum(1 for f in fields if record.get(f))

#             rows.append({
#                 "number": record["number"],
#                 "short": (record.get("short_description") or "")[:40],
#                 "filled": filled,
#                 "total_text": sum(lengths.values()),
#                 **lengths,
#             })

#         # Richest first: most filled fields, then most text.
#         rows.sort(key=lambda r: (r["filled"], r["total_text"]), reverse=True)

#         print(f"\nFetched {len(rows)} incidents, richest first\n")
#         print(
#             f"{'NUMBER':<12}{'FILLED':<8}{'TEXT':<7}"
#             f"{'DESC':<6}{'WORK':<6}{'COMM':<6}{'CLOSE':<6}SHORT DESCRIPTION"
#         )

#         for r in rows:
#             print(
#                 f"{r['number']:<12}{r['filled']:<8}{r['total_text']:<7}"
#                 f"{r['description']:<6}{r['work_notes']:<6}"
#                 f"{r['comments']:<6}{r['close_notes']:<6}{r['short']}"
#             )