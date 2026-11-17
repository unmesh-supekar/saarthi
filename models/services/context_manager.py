import sys
sys.path.append(r"C:\Users\unmes\agent_dev\project_management")
import json
import math

from utils.field_maps import FIELD_MAPS
from utils.chunker import CHUNK_CONFIG

from models.services.fetch_records import FetchRecords


class ContextManager:

    def __init__(
        self,
        model_context_limit=8000,
        reserved_output_tokens=1500
    ):
        self.model_context_limit = model_context_limit
        self.reserved_output_tokens = reserved_output_tokens

        # Tokens available for records/context
        self.available_tokens = (
            model_context_limit - reserved_output_tokens
        )

    # ---------------------------------------------------------
    # TOKEN ESTIMATION
    # ---------------------------------------------------------

    def estimate_tokens(self, data):

        if isinstance(data, str):
            text = data

        else:
            text = json.dumps(
                data,
                ensure_ascii=False,
                separators=(",", ":"),
                default=str
            )

        # Simple approximation
        return math.ceil(len(text) / 4)

    # ---------------------------------------------------------
    # CHUNK TEXT FIELD
    # ---------------------------------------------------------

    def chunk_text(self, text, field_name):

        if not text:
            return text

        config = CHUNK_CONFIG.get(field_name)

        if not config:
            return text

        chunk_size = config["chunk_size"]
        max_chunks = config["max_chunks"]

        chunks = []

        for i in range(0, len(text), chunk_size):

            chunk = text[i:i + chunk_size]

            chunks.append(chunk)

            if len(chunks) >= max_chunks:
                break

        return chunks

    # ---------------------------------------------------------
    # PREPARE ONE RECORD
    # ---------------------------------------------------------

    def prepare_record(self, record, table_name):

        fields = FIELD_MAPS.get(table_name, [])

        prepared_record = {}

        for field in fields:

            if field not in record:
                continue

            value = record[field]

            # Chunk only configured long-text fields
            if (
                field in CHUNK_CONFIG
                and isinstance(value, str)
                and value
            ):
                value = self.chunk_text(
                    value,
                    field
                )

            prepared_record[field] = value

        return prepared_record

    # ---------------------------------------------------------
    # PREPARE ALL RECORDS
    # ---------------------------------------------------------

    def prepare_context(self, records, table_name):

        prepared_records = []

        for record in records:

            prepared_record = self.prepare_record(
                record,
                table_name
            )

            prepared_records.append(
                prepared_record
            )

        return prepared_records

    # ---------------------------------------------------------
    # CREATE CONTEXT WINDOWS
    # ---------------------------------------------------------

    def create_windows(self, records):

        windows = []

        current_window = []
        current_tokens = 0

        for record in records:

            record_tokens = self.estimate_tokens(record)

            # If adding this record exceeds the limit
            if (
                current_window
                and
                current_tokens + record_tokens
                > self.available_tokens
            ):

                windows.append(current_window)

                current_window = []
                current_tokens = 0

            current_window.append(record)

            current_tokens += record_tokens

        # Add final window
        if current_window:
            windows.append(current_window)

        return windows

    # ---------------------------------------------------------
    # GET CONTEXT WINDOWS
    # ---------------------------------------------------------

    def get_context_windows(
        self,
        records,
        table_name
    ):

        prepared_records = self.prepare_context(
            records,
            table_name
        )

        windows = self.create_windows(
            prepared_records
        )

        print("\nContext Manager")
        print("-" * 40)

        print(
            f"Model limit      : {self.model_context_limit}"
        )

        print(
            f"Available tokens : {self.available_tokens}"
        )

        print(
            f"Records           : {len(prepared_records)}"
        )

        print(
            f"Windows           : {len(windows)}"
        )

        print("-" * 40)

        for index, window in enumerate(
            windows,
            start=1
        ):

            tokens = self.estimate_tokens(window)

            print(
                f"Window {index}/{len(windows)} "
                f"| Records: {len(window)} "
                f"| Tokens: {tokens}"
            )

        return windows


if __name__ == "__main__":

    # ---------------------------------------------------------
    # 1. FETCH RECORDS FROM SERVICENOW
    # ---------------------------------------------------------

    fetcher = FetchRecords()

    response = fetcher.fetch(
        table_name="incident",
        limit=10
    )

    if not response["success"]:

        print("Failed to fetch records")
        print(response["error"])

    else:

        print("\nRecords fetched successfully")
        print(
            f"Records fetched: {len(response['records'])}"
        )

        # -----------------------------------------------------
        # 2. PASS FETCHED RECORDS TO CONTEXT MANAGER
        # -----------------------------------------------------

        manager = ContextManager(
            model_context_limit=8000,
            reserved_output_tokens=1500
        )

        windows = manager.get_context_windows(
            records=response["records"],
            table_name="incident"
        )

        # -----------------------------------------------------
        # 3. SHOW FINAL CONTEXT
        # -----------------------------------------------------

        print("\n")
        print("=" * 50)
        print("FINAL CONTEXT")
        print("=" * 50)

        for index, window in enumerate(
            windows,
            start=1
        ):

            print(
                f"\n--- Window {index}/{len(windows)} ---"
            )

            print(
                f"Records: {len(window)}"
            )

            print(
                f"Tokens: "
                f"{manager.estimate_tokens(window)}"
            )

            for record in window:

                print("\nRecord:")
                print(record)


