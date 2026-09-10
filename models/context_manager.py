
import sys
sys.path.append(r"C:\Users\unmes\agent_dev\project_management")

from copy import deepcopy
import json
import math

from utils.field_maps import FIELD_MAPS
from utils.chunker import CHUNK_CONFIG


class ContextManager:
    """
    Context Manager for ServiceNow records.

    Responsibilities:
    ------------------
    1. Normalize ServiceNow records.
    2. Reorder important fields.
    3. Preserve remaining fields.
    4. Chunk large text fields.
    5. Estimate token usage.
    6. Determine whether the context exceeds the model budget.
    7. Split records into LLM-sized context windows.

    NOTE:
    This class does NOT call the LLM.
    It only prepares and manages context.
    """

    def __init__(
        self,
        model_context_limit: int = 8000,
        reserved_output_tokens: int = 1500,
        safety_margin: int = 500,
    ):

        self.model_context_limit = model_context_limit
        self.reserved_output_tokens = reserved_output_tokens
        self.safety_margin = safety_margin

        self.available_tokens = (
            model_context_limit
            - reserved_output_tokens
            - safety_margin
        )

    # =========================================================
    # TOKEN ESTIMATION
    # =========================================================

    def estimate_tokens(self, data) -> int:
        """
        Rough token estimation.

        Approximation:
            1 token ~= 4 characters

        This is intentionally lightweight.
        Actual token usage will later be tracked through Langfuse.
        """

        if isinstance(data, str):
            text = data

        else:
            text = json.dumps(
                data,
                ensure_ascii=False,
                separators=(",", ":"),
                default=str,
            )

        return math.ceil(len(text) / 4)

    # =========================================================
    # NORMALIZE RECORDS
    # =========================================================

    def normalize_records(self, records):
        """
        Convert different possible record structures into:

            list[dict]

        Handles:

        list[dict]
        [[dict]]
        JSON string containing list
        JSON string containing dict
        dict containing records
        """

        # -----------------------------------------------------
        # None
        # -----------------------------------------------------

        if records is None:
            return []

        # -----------------------------------------------------
        # JSON string
        # -----------------------------------------------------

        if isinstance(records, str):

            try:
                parsed = json.loads(records)
                return self.normalize_records(parsed)

            except json.JSONDecodeError:
                print(
                    "WARNING: Received string record that is "
                    "not valid JSON. Ignoring it."
                )
                return []

        # -----------------------------------------------------
        # Dictionary
        # -----------------------------------------------------

        if isinstance(records, dict):

            # Response wrapper:
            # {"records": [...]}

            if "records" in records:

                return self.normalize_records(
                    records["records"]
                )

            return [records]

        # -----------------------------------------------------
        # List
        # -----------------------------------------------------

        if isinstance(records, list):

            normalized = []

            for item in records:

                # Nested list
                if isinstance(item, list):

                    normalized.extend(
                        self.normalize_records(item)
                    )

                # Dictionary
                elif isinstance(item, dict):

                    normalized.append(item)

                # JSON string
                elif isinstance(item, str):

                    normalized.extend(
                        self.normalize_records(item)
                    )

                else:

                    print(
                        f"WARNING: Ignoring unsupported record type: "
                        f"{type(item).__name__}"
                    )

            return normalized

        # -----------------------------------------------------
        # Unsupported
        # -----------------------------------------------------

        print(
            f"WARNING: Unsupported records type: "
            f"{type(records).__name__}"
        )

        return []

    # =========================================================
    # TEXT CHUNKING
    # =========================================================

    def _chunk_text(
        self,
        text: str,
        chunk_size: int,
        max_chunks: int,
    ):
        """
        Split a large text field into smaller pieces.
        """

        if not text:
            return text

        chunks = [
            text[i:i + chunk_size]
            for i in range(
                0,
                len(text),
                chunk_size
            )
        ]

        return chunks[:max_chunks]

    # =========================================================
    # PROCESS ONE RECORD
    # =========================================================

    def _process_record(
        self,
        record: dict,
        table_name: str,
    ):
        """
        Optimize one ServiceNow record.
        """

        # Safety check
        if not isinstance(record, dict):

            print(
                "WARNING: Skipping invalid record of type "
                f"{type(record).__name__}"
            )

            return None

        optimized = {}

        priority_fields = FIELD_MAPS.get(
            table_name,
            []
        )

        # -----------------------------------------------------
        # IMPORTANT FIELDS FIRST
        # -----------------------------------------------------

        for field in priority_fields:

            if field not in record:
                continue

            value = deepcopy(record[field])

            # -----------------------------------------------
            # Chunk configured text fields
            # -----------------------------------------------

            if (
                field in CHUNK_CONFIG
                and isinstance(value, str)
                and value
            ):

                cfg = CHUNK_CONFIG[field]

                print(
                    f"  Chunking field: {field}"
                )

                value = self._chunk_text(
                    text=value,
                    chunk_size=cfg["chunk_size"],
                    max_chunks=cfg["max_chunks"],
                )

            optimized[field] = value

        # -----------------------------------------------------
        # REMAINING FIELDS
        # -----------------------------------------------------

        # for field, value in record.items():

        #     if field in optimized:
        #         continue

        #     value = deepcopy(value)

        #     # -----------------------------------------------
        #     # Chunk additional text fields
        #     # -----------------------------------------------

        #     if (
        #         field in CHUNK_CONFIG
        #         and isinstance(value, str)
        #         and value
        #     ):

        #         cfg = CHUNK_CONFIG[field]

        #         print(
        #             f"  Chunking extra field: {field}"
        #         )

        #         value = self._chunk_text(
        #             text=value,
        #             chunk_size=cfg["chunk_size"],
        #             max_chunks=cfg["max_chunks"],
        #         )

        #     optimized[field] = value

        return optimized

    # =========================================================
    # PROCESS ALL RECORDS
    # =========================================================

    def prepare_context(
        self,
        table_name: str,
        records,
    ):
        """
        Prepare ServiceNow records for LLM consumption.

        Returns:
            list[dict]
        """

        print("\n")
        print("=" * 45)
        print("CONTEXT MANAGER")
        print("=" * 45)
        print(f"Table : {table_name}")

        # -----------------------------------------------------
        # NORMALIZE INPUT
        # -----------------------------------------------------

        records = self.normalize_records(records)

        print(
            f"Records : {len(records)}"
        )

        print("=" * 45)

        processed = []

        # -----------------------------------------------------
        # PROCESS RECORDS
        # -----------------------------------------------------

        for idx, record in enumerate(
            records,
            start=1
        ):

            print(
                f"\nProcessing Record "
                f"{idx} / {len(records)}"
            )

            processed_record = self._process_record(
                record=record,
                table_name=table_name,
            )

            if processed_record is not None:

                processed.append(
                    processed_record
                )

        print("\n")
        print(
            "Context preparation completed."
        )

        # -----------------------------------------------------
        # TOKEN ANALYSIS
        # -----------------------------------------------------

        analysis = self.analyze(
            processed
        )

        print("\n")
        print("=" * 45)
        print("CONTEXT ANALYSIS")
        print("=" * 45)

        print(
            f"Records              : "
            f"{analysis['record_count']}"
        )

        print(
            f"Estimated tokens     : "
            f"{analysis['estimated_tokens']}"
        )

        print(
            f"Model context limit  : "
            f"{analysis['context_limit']}"
        )

        print(
            f"Available for context: "
            f"{analysis['available_tokens']}"
        )

        print(
            f"Sliding window       : "
            f"{analysis['requires_sliding_window']}"
        )

        print(
            f"Chunks required      : "
            f"{analysis['chunk_count']}"
        )

        print("=" * 45)

        return processed

    # =========================================================
    # CREATE SLIDING WINDOW CHUNKS
    # =========================================================

    def create_chunks(
        self,
        records,
    ):
        """
        Divide records into LLM-sized context windows.

        Each chunk stays below available_tokens.

        Returns:
            [
                [record1, record2],
                [record3, record4],
                ...
            ]
        """

        records = self.normalize_records(records)

        chunks = []

        current_chunk = []
        current_tokens = 0

        for record in records:

            record_tokens = self.estimate_tokens(
                record
            )

            # -------------------------------------------------
            # Record itself exceeds context budget
            # -------------------------------------------------

            if record_tokens > self.available_tokens:

                print(
                    "\nWARNING:"
                )

                print(
                    "A single record exceeds "
                    "the available context budget."
                )

                print(
                    f"Record tokens : {record_tokens}"
                )

                print(
                    f"Available     : "
                    f"{self.available_tokens}"
                )

                # Put it into its own chunk.
                # Later we can add field-level
                # sliding windows for this case.

                if current_chunk:

                    chunks.append(
                        current_chunk
                    )

                    current_chunk = []
                    current_tokens = 0

                chunks.append(
                    [record]
                )

                continue

            # -------------------------------------------------
            # Would exceed current window
            # -------------------------------------------------

            if (
                current_chunk
                and
                current_tokens + record_tokens
                > self.available_tokens
            ):

                chunks.append(
                    current_chunk
                )

                current_chunk = []
                current_tokens = 0

            # -------------------------------------------------
            # Add record
            # -------------------------------------------------

            current_chunk.append(
                record
            )

            current_tokens += record_tokens

        # -----------------------------------------------------
        # Last chunk
        # -----------------------------------------------------

        if current_chunk:

            chunks.append(
                current_chunk
            )

        return chunks

    # =========================================================
    # ANALYZE CONTEXT
    # =========================================================

    def analyze(
        self,
        records,
    ):
        """
        Analyze total context size and determine
        whether sliding-window processing is required.
        """

        records = self.normalize_records(
            records
        )

        total_tokens = self.estimate_tokens(
            records
        )

        chunks = self.create_chunks(
            records
        )

        return {
            "record_count": len(records),

            "estimated_tokens": total_tokens,

            "context_limit": (
                self.model_context_limit
            ),

            "reserved_output_tokens": (
                self.reserved_output_tokens
            ),

            "safety_margin": (
                self.safety_margin
            ),

            "available_tokens": (
                self.available_tokens
            ),

            "requires_sliding_window": (
                total_tokens
                > self.available_tokens
            ),

            "chunk_count": len(chunks),

            "chunks": chunks,
        }

    # =========================================================
    # GET NEXT CHUNK
    # =========================================================

    def get_chunks(
        self,
        records,
    ):
        """
        Prepare records and return LLM context windows.

        This is the method that the agent layer can later use.

        Example:

            chunks = manager.get_chunks(records)

            for index, chunk in enumerate(chunks):
                ...
        """

        processed = self.prepare_context(
            table_name="incident",
            records=records,
        )

        chunks = self.create_chunks(
            processed
        )

        print("\n")
        print("=" * 45)
        print("SLIDING WINDOW PLAN")
        print("=" * 45)

        print(
            f"Total chunks: {len(chunks)}"
        )

        for index, chunk in enumerate(
            chunks,
            start=1
        ):

            tokens = self.estimate_tokens(
                chunk
            )

            print(
                f"Chunk {index} / "
                f"{len(chunks)} "
                f"| Records: {len(chunk)} "
                f"| Tokens: {tokens}"
            )

        print("=" * 45)

        return chunks


# =============================================================
# TEST
# =============================================================

if __name__ == "__main__":

    from pprint import pprint
    from models.fetch_records import FetchRecords

    fetcher = FetchRecords()

    response = fetcher.fetch(
        table_name="incident",
        limit=10,
    )

    if response["success"]:

        manager = ContextManager(
            model_context_limit=8000,
            reserved_output_tokens=1500,
            safety_margin=500,
        )

        # ---------------------------------------------
        # Prepare context
        # ---------------------------------------------

        context = manager.prepare_context(
            table_name="incident",
            records=response["records"],
        )

        # ---------------------------------------------
        # Analyze
        # ---------------------------------------------

        analysis = manager.analyze(
            context
        )

        print("\n")
        print("=" * 45)
        print("FINAL RESULT")
        print("=" * 45)

        print(
            f"Records        : "
            f"{analysis['record_count']}"
        )

        print(
            f"Tokens         : "
            f"{analysis['estimated_tokens']}"
        )

        print(
            f"Context limit  : "
            f"{analysis['context_limit']}"
        )

        print(
            f"Available      : "
            f"{analysis['available_tokens']}"
        )

        print(
            f"Sliding window : "
            f"{analysis['requires_sliding_window']}"
        )

        print(
            f"Chunks         : "
            f"{analysis['chunk_count']}"
        )

        # ---------------------------------------------
        # Show chunk plan
        # ---------------------------------------------

        for index, chunk in enumerate(
            analysis["chunks"],
            start=1,
        ):

            print("\n")
            print(
                f"========== "
                f"CHUNK {index} / "
                f"{analysis['chunk_count']} "
                f"=========="
            )

            print(
                f"Records: {len(chunk)}"
            )

            print(
                f"Estimated tokens: "
                f"{manager.estimate_tokens(chunk)}"
            )

            pprint(chunk)

    else:

        print(
            response["error"]
        )