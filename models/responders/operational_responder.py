import sys
sys.path.append(r"C:\Users\unmes\agent_dev\project_management")

import json

from strands import Agent

from utils.llm_manager import get_llm
from models.services.context_manager import ContextManager
from prompts.operational_responder_prompt import (
    OPERATIONAL_RESPONDER_PROMPT,
    OPERATION_GUIDANCE,
    DEFAULT_GUIDANCE,
    COMBINE_PROMPT,
)
from models.agents.operational_agent import OperationalAgent
from models.retrievers.operational_retriever import OperationalRetriever


class OperationalResponder:
    """Turn retrieved ServiceNow records into the final answer."""

    def __init__(self):
        # Plain-text model (no forced JSON output).
        self.llm = get_llm(json_mode=False)

        self.context_manager = ContextManager(
            model_context_limit=8000,
            reserved_output_tokens=1500,
        )

    # ---------------------------------------------------------
    # HELPERS
    # ---------------------------------------------------------

    @staticmethod
    def simplify_value(value):
        """
        ServiceNow reference fields come back as
        {"link": "...", "value": "<sys_id>"} (or with display_value).
        Collapse them to a plain string.
        """

        if isinstance(value, dict):
            return value.get("display_value") or value.get("value") or ""

        return value

    def simplify_records(self, records: list) -> list:
        return [
            {key: self.simplify_value(val) for key, val in record.items()}
            for record in records
        ]

    @staticmethod
    def guidance_for(operation: str) -> str:
        return OPERATION_GUIDANCE.get(operation, DEFAULT_GUIDANCE)

    def ask_llm(self, system_prompt: str, user_message: str) -> str:
        """Run one fresh LLM call (new agent each time, so no chat history builds up)."""

        agent = Agent(
            model=self.llm,
            system_prompt=system_prompt,
            callback_handler=None,
        )

        return str(agent(user_message)).strip()

    # ---------------------------------------------------------
    # BUILD CONTEXT WINDOWS
    # ---------------------------------------------------------

    def build_windows(self, retrieval_result: dict) -> list[dict]:
        """
        Trim and split records into token-limited windows.
        Each item: {"table": str, "records": list}
        """

        windows = []

        for result in retrieval_result.get("results", []):

            if not result.get("success") or not result.get("records"):
                continue

            table = result["table"]
            records = self.simplify_records(result["records"])

            table_windows = self.context_manager.get_context_windows(
                records=records,
                table_name=table,
            )

            for window in table_windows:
                windows.append({"table": table, "records": window})

        return windows

    # ---------------------------------------------------------
    # RESPOND
    # ---------------------------------------------------------

    def respond(self, user_question: str, retrieval_result: dict) -> dict:
        """
        Returns:
            {
                "answer": str,
                "operation": str,
                "records_used": int,
            }
        """

        operation = retrieval_result.get("operation", "")
        total_records = retrieval_result.get("total_records", 0)

        # Nothing worked: report the problem without calling the LLM.
        if not retrieval_result.get("success"):
            errors = "; ".join(retrieval_result.get("errors", [])) or "Unknown error."

            return {
                "answer": f"I couldn't retrieve the records from ServiceNow. {errors}",
                "operation": operation,
                "records_used": 0,
            }

        # Query worked but matched nothing: no LLM needed.
        if total_records == 0:
            return {
                "answer": "No matching records were found in ServiceNow.",
                "operation": operation,
                "records_used": 0,
            }

        windows = self.build_windows(retrieval_result)

        if not windows:
            return {
                "answer": "Records were found, but none contained usable data.",
                "operation": operation,
                "records_used": 0,
            }

        guidance = self.guidance_for(operation)

        system_prompt = OPERATIONAL_RESPONDER_PROMPT.format(
            operation_guidance=guidance
        )

        search_topic = retrieval_result.get("search_topic", "")

        # -----------------------------------------------------
        # One window: answer directly.
        # -----------------------------------------------------

        if len(windows) == 1:

            answer = self.ask_llm(
                system_prompt,
                self._build_user_message(
                    user_question, operation, search_topic, windows[0]
                ),
            )

        # -----------------------------------------------------
        # Several windows: summarize each, then combine.
        # -----------------------------------------------------

        else:

            partials = []

            for index, window in enumerate(windows, start=1):

                partial = self.ask_llm(
                    system_prompt,
                    self._build_user_message(
                        user_question, operation, search_topic, window
                    ),
                )

                partials.append(f"Partial summary {index}:\n{partial}")

            answer = self.ask_llm(
                COMBINE_PROMPT.format(operation_guidance=guidance),
                f"User question: {user_question}\n\n" + "\n\n".join(partials),
            )

        return {
            "answer": answer,
            "operation": operation,
            "records_used": sum(len(w["records"]) for w in windows),
        }

    @staticmethod
    def _build_user_message(
        user_question: str,
        operation: str,
        search_topic: str,
        window: dict,
    ) -> str:

        return (
            f"User question: {user_question}\n"
            f"Operation: {operation}\n"
            f"Topic: {search_topic}\n"
            f"Table: {window['table']}\n\n"
            f"Records:\n"
            f"{json.dumps(window['records'], indent=2, ensure_ascii=False, default=str)}"
        )


if __name__ == "__main__":



    user_question = "Summarize incident INC0000038."

    # Step 1: plan
    plan = OperationalAgent().generate_query(user_question)

    print("\n--- Plan ---")
    print(json.dumps(plan, indent=4))

    # Step 2: retrieve
    retrieval_result = OperationalRetriever().retrieve(plan)

    print("\n--- Retrieved ---")
    print(
        f"Success: {retrieval_result['success']} | "
        f"Records: {retrieval_result['total_records']}"
    )

    # Step 3: respond
    response = OperationalResponder().respond(user_question, retrieval_result)

    print("\n--- Final Answer ---")
    print(response["answer"])