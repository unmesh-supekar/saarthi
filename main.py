
import json

from models.agents.categorization_agent import categorize_query
from models.agents.conversational_agent import ConversationAgent
from models.agents.analytical_agent import AnalyticalAgent
from models.agents.operational_agent import OperationalAgent

from models.retrievers.analytical_retriever import AnalyticalRetriever
from models.retrievers.operational_retriever import OperationalRetriever

from models.responders.analytical_responder import AnalyticalResponder
from models.responders.operational_responder import OperationalResponder
from langfuse import get_client,observe,propagate_attributes
# from langsmith import traceable

class ServiceNowAssistant:

    def __init__(self):

        print("\nInitializing ServiceNow Assistant...")

        # Agents
        self.conversation_agent = ConversationAgent()
        self.analytical_agent = AnalyticalAgent()
        self.operational_agent = OperationalAgent()

        # Retrievers
        self.analytical_retriever = AnalyticalRetriever()
        self.operational_retriever = OperationalRetriever()

        # Responders
        self.analytical_responder = AnalyticalResponder()
        self.operational_responder = OperationalResponder()

        # Conversation history
        self.history = []

        print("All components initialized successfully.")

    # --------------------------------------------------
    # CATEGORIZATION
    # --------------------------------------------------

    @staticmethod
    def extract_category(response) -> str:

        message = getattr(response, "message", response)

        if isinstance(message, dict):

            content = message.get("content", [])

            if isinstance(content, list):
                text_blocks = [
                    block["text"]
                    for block in content
                    if isinstance(block, dict) and "text" in block
                ]
            else:
                text_blocks = [str(content)]

        elif isinstance(message, str):
            text_blocks = [message]

        else:
            text_blocks = [str(message)]

        for text in text_blocks:

            text = text.strip()

            if text.startswith("```"):
                text = text.split("\n", 1)[-1]
                text = text.removesuffix("```").strip()

            try:
                data = json.loads(text)

                if isinstance(data, dict):

                    category = data.get("category", "").lower()

                    if category in (
                        "conversation",
                        "analytical",
                        "operational",
                    ):
                        return category

            except json.JSONDecodeError:
                continue

        raise ValueError(
            "Could not extract a valid category from categorization agent."
        )

    # --------------------------------------------------
    # QUERY EXECUTION
    # --------------------------------------------------
    # @traceable(name="process_query", run_type="chain")
    @observe(name="saarthi.process_query", as_type="agent")
    def process_query(self, user_query: str) -> dict:

        try:

            # Step 1: Categorize query
            category_response = categorize_query(user_query)

            category = self.extract_category(category_response)

            print(f"\n[Category] {category.upper()}")

            # --------------------------------------------------
            # CONVERSATION
            # --------------------------------------------------

            if category == "conversation":

                result = self.conversation_agent.respond(
                    user_question=user_query,
                    history=self.history,
                )

                answer = result["answer"]

                self.history.extend([
                    {"role": "user", "text": user_query},
                    {"role": "assistant", "text": answer},
                ])

                # Keep recent conversation history
                self.history = self.history[-20:]

                return {
                    "success": True,
                    "category": category,
                    "answer": answer,
                }

            # --------------------------------------------------
            # ANALYTICAL
            # --------------------------------------------------

            elif category == "analytical":

                # Generate retrieval plan
                plan = self.analytical_agent.analyze_query(user_query)

                if not plan:
                    raise ValueError(
                        "Analytical agent returned an empty plan."
                    )

                print("[Analytical] Retrieval plan generated.")

                # Retrieve and aggregate data
                retrieval_result = self.analytical_retriever.retrieve(plan)

                print("[Analytical] Retrieval completed.")

                # Generate final response
                response = self.analytical_responder.respond(
                    user_question=user_query,
                    retrieval_result=retrieval_result,
                )

                return {
                    "success": True,
                    "category": category,
                    "answer": response.get("answer", ""),
                    "data": response.get("data", {}),
                    "visualization": response.get("visualization", {}),
                }

            # --------------------------------------------------
            # OPERATIONAL
            # --------------------------------------------------

            elif category == "operational":

                # Generate retrieval plan
                plan = self.operational_agent.generate_query(user_query)

                if not plan:
                    raise ValueError(
                        "Operational agent returned an empty plan."
                    )

                print("[Operational] Retrieval plan generated.")

                # Fetch ServiceNow records
                retrieval_result = self.operational_retriever.retrieve(plan)

                print("[Operational] Retrieval completed.")

                # Generate final response
                response = self.operational_responder.respond(
                    user_question=user_query,
                    retrieval_result=retrieval_result,
                )

                return {
                    "success": True,
                    "category": category,
                    "answer": response.get("answer", ""),
                    "operation": response.get("operation", ""),
                    "records_used": response.get("records_used", 0),
                }

        except Exception as e:

            print(f"\n[Execution Error] {type(e).__name__}: {e}")

            return {
                "success": False,
                "category": "error",
                "answer": f"{type(e).__name__}: {e}",
            }

    # --------------------------------------------------
    # TERMINAL CHAT
    # --------------------------------------------------

    def chat(self):

        print("\n" + "=" * 65)
        print("             SERVICENOW AI ASSISTANT")
        print("=" * 65)

        print("\nAsk questions about your ServiceNow instance.")
        print("Type 'exit' or 'quit' to stop.")

        while True:

            try:

                user_query = input("\nYou: ").strip()

                if not user_query:
                    continue

                if user_query.lower() in ("exit", "quit"):
                    print("\nAssistant: Goodbye!")
                    break

                result = self.process_query(user_query)

                print("\nAssistant:")
                print("-" * 65)

                print(result["answer"])

                if not result["success"]:
                    print("\n[Execution failed]")

                print("-" * 65)

            except KeyboardInterrupt:

                print("\n\nAssistant: Session terminated.")
                break


# --------------------------------------------------
# APPLICATION ENTRY POINT
# --------------------------------------------------

def main():

    try:

        assistant = ServiceNowAssistant()
        assistant.chat()

    except Exception as e:

        print("\nApplication initialization failed.")
        print(f"{type(e).__name__}: {e}")


if __name__ == "__main__":
    main()
