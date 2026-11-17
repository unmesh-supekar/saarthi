import sys
sys.path.append(r'C:\Users\unmes\agent_dev\project_management')
from models.services.base_client import ServiceNowClient
from pprint import pprint


class UpdateRecord:

    def __init__(self):
        self.client = ServiceNowClient()

    def update(
        self,
        table_name: str,
        sys_id: str,
        data: dict,
        fields: list[str] | None = None,
    ):
        try:

            response = self.client.update_record(
                table_name=table_name,
                sys_id=sys_id,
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

    updater = UpdateRecord()

    result = updater.update(
        table_name="incident",
        sys_id="YOUR_SYS_ID",
        data={
            "priority": "1",
            "state": "2"
        }
    )

    pprint(result)