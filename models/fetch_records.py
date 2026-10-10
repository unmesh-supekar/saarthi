import sys
sys.path.append(r"C:\Users\unmes\agent_dev\project_management")

from models.base_client import ServiceNowClient
from pprint import pprint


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

    # def fetch(
    #     self,
    #     table_name: str,
    #     filters: dict | None = None,
    #     limit: int = 10,
    #     offset: int = 0,
    # ):
    #     """
    #     Fetch records from a ServiceNow table.

    #     Parameters
    #     ----------
    #     table_name:
    #         ServiceNow table name.
    #         Example: incident

    #     filters:
    #         Dictionary containing ServiceNow filters.

    #         Example:
    #             {
    #                 "priority": "1",
    #                 "active": True
    #             }

    #     limit:
    #         Maximum number of records to return.

    #     offset:
    #         Pagination offset.
    #     """

    #     query = self.build_query(filters)

    #     params = {
    #         "sysparm_query": query,
    #         "sysparm_limit": limit,
    #         "sysparm_offset": offset,
    #     }

    #     response = self.client.get_records(
    #         table_name=table_name,
    #         params=params,
    #     )

    #     if not response["success"]:

    #         return {
    #             "success": False,
    #             "table": table_name,
    #             "query": query,
    #             "count": 0,
    #             "records": [],
    #             "error": response["error"],
    #         }

    #     records = response["data"]

    #     return {
    #         "success": True,
    #         "table": table_name,
    #         "query": query,
    #         "count": len(records),
    #         "records": records,
    #         "error": None,
    #     }

    def fetch(
        self,
        table_name: str,
        query: str = "",
        limit: int = 10,
        offset: int = 0,
    ):

        params = {
            "sysparm_query": query,
            "sysparm_limit": limit,
            "sysparm_offset": offset,
        }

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



            

    # result = fetcher.fetch(
    #     table_name="incident",
    #     filters={
    #         "priority": "1",
    #         "active": True,
    #     },
    #     limit=5,
    # )

    # print("\n" + "=" * 70)
    # print("FETCH RESULT")
    # print("=" * 70)

    # print(f"Table : {result['table']}")
    # print(f"Query : {result['query']}")
    # print(f"Count : {result['count']}")
    # print(f"Error : {result['error']}")

    # print("\nRecords:\n")

    # for record in result["records"]:
    #     pprint(record)
    #     print(f"No. of records fetched: {len(result["records"])}")