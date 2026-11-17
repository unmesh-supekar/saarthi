import sys
sys.path.append(r'C:\Users\unmes\agent_dev\project_management')
from models.services.base_client import ServiceNowClient
from pprint import pprint


class CreateRecord:

    def __init__(self):
        self.client = ServiceNowClient()

    def create(
        self,
        table_name: str,
        data: dict,
        fields: list[str] | None = None,
    ):
        try:

            response = self.client.create_record(
                table_name=table_name,
                data=data,
                fields=fields,
            )

            if not response["success"]:
                return {
                    "success": False,
                    "table": table_name,
                    "record": None,
                    "error": response["error"],
                }

            return {
                "success": True,
                "table": table_name,
                "record": response["data"],
                "error": None,
            }

        except Exception as e:

            return {
                "success": False,
                "table": table_name,
                "record": None,
                "error": str(e),
            }


if __name__ == "__main__":

    creator = CreateRecord()

    result = creator.create(
        table_name="incident",
        data={
            "short_description": "VPN is not working",
            "description": "Unable to connect from home",
            "priority": "2",
            "category": "network"
        }
    )

    pprint(result)