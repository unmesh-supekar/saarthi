import sys
sys.path.append(r'C:\Users\unmes\agent_dev\project_management')

import requests
from requests.auth import HTTPBasicAuth

from config import (   
    SN_USERNAME,
    SN_PASSWORD,
    BASE_URL
)


class ServiceNowClient:

    def __init__(self):
        self.auth = HTTPBasicAuth(
            SN_USERNAME,
            SN_PASSWORD
        )

        self.headers = {
            "Accept": "application/json"
        }

    def get_records(
        self,
        table_name: str,
        params: dict = None
    ):
        if params is None:
            params = {}

        if "sysparm_query" not in params:
            params["sysparm_query"] = "ORDERBYDESCsys_created_on"

        url = f"{BASE_URL}/{table_name}"

        try:
            response = requests.get(
                url,
                auth=self.auth,
                headers=self.headers,
                params=params,
                timeout=30
            )

            response.raise_for_status()

            return {
                "success": True,
                "data": response.json().get("result", [])
            }

        except requests.exceptions.RequestException as e:
            return {
                "success": False,
                "error": str(e)
            }
    

if __name__ == "__main__":

    client = ServiceNowClient()

    incidents = client.get_records(
        table_name="incident",
        params={"sysparm_limit": 5}
    )

    print("\nRetrieved Incidents:\n")

    for incident in incidents:
        print(incident)