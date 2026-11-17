import sys
sys.path.append(r'C:\Users\unmes\agent_dev\project_management')

from models.services.base_client import ServiceNowClient
from pprint import pprint


class DeleteRecord:

    def __init__(self):
        self.client = ServiceNowClient()

    def delete(
        self,
        table_name: str,
        sys_id: str,
    ):
        try:

            response = self.client.delete_record(
                table_name=table_name,
                sys_id=sys_id,
            )

            if not response["success"]:
                return {
                    "success": False,
                    "table": table_name,
                    "error": response["error"],
                }

            return {
                "success": True,
                "table": table_name,
                "message": "Record deleted successfully.",
                "error": None,
            }

        except Exception as e:

            return {
                "success": False,
                "table": table_name,
                "error": str(e),
            }


if __name__ == "__main__":

    deleter = DeleteRecord()

    result = deleter.delete(
        table_name="incident",
        sys_id="YOUR_SYS_ID",
    )

    pprint(result)