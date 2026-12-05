
"""
Mathematical Expression Analyzer

Module: history_manager.py
Purpose: Manages analysis history and record operations.
"""

from datetime import datetime
from uuid import uuid4

from storage.history_storage import HistoryStorage


class HistoryManager:

    def __init__(self, storage=None):

        self.storage = storage or HistoryStorage()

    # ---------------------------------------------------------
    # NORMALIZATION
    # ---------------------------------------------------------

    @staticmethod
    def _convert_result(result):

        if result is None:
            return {}

        if isinstance(result, dict):
            return result

        if hasattr(result, "to_dict"):
            converted = result.to_dict()

            if isinstance(converted, dict):
                return converted

        return {
            "value": str(result)
        }

    @staticmethod
    def _extract_errors(result_data):

        errors = result_data.get("errors", [])

        if errors is None:
            return []

        if not isinstance(errors, list):
            errors = [errors]

        messages = []

        for error in errors:

            if isinstance(error, dict):
                messages.append(
                    error.get("message", str(error))
                )

            elif hasattr(error, "message"):
                messages.append(error.message)

            else:
                messages.append(str(error))

        return messages

    # ---------------------------------------------------------
    # CREATE RECORD
    # ---------------------------------------------------------

    def add_record(
        self,
        expression,
        result=None,
        status=None,
        errors=None,
        metadata=None
    ):
        """
        Save one analysis.

        result may be a dictionary or an object implementing to_dict().
        """

        expression = str(expression).strip()

        if not expression:
            raise ValueError(
                "Cannot save an empty expression."
            )

        result_data = self._convert_result(result)

        if status is None:

            success = result_data.get(
                "success",
                False
            )

            status = (
                "SUCCESS"
                if success
                else "FAILED"
            )

        status = str(status).upper()

        if status not in ("SUCCESS", "FAILED"):
            raise ValueError(
                "Status must be SUCCESS or FAILED."
            )

        if errors is None:
            error_messages = self._extract_errors(result_data)
        else:
            error_messages = self._extract_errors({
                "errors": errors
            })

        record = {
            "id": str(uuid4()),
            "timestamp": datetime.now().astimezone().isoformat(
                timespec="seconds"
            ),
            "expression": expression,
            "status": status,
            "result": result_data,
            "errors": error_messages,
            "metadata": metadata or {}
        }

        return self.storage.add(record)

    # ---------------------------------------------------------
    # RETRIEVAL
    # ---------------------------------------------------------

    def get_all_records(self):

        records = self.storage.load_all()

        return sorted(
            records,
            key=lambda record: record.get("timestamp", ""),
            reverse=True
        )

    def get_record(self, record_id):

        return self.storage.get_by_id(record_id)

    # ---------------------------------------------------------
    # SEARCH
    # ---------------------------------------------------------

    def search_records(self, query):

        query = str(query).strip().lower()

        records = self.get_all_records()

        if not query:
            return records

        matches = []

        for record in records:

            expression = record.get(
                "expression",
                ""
            ).lower()

            status = record.get(
                "status",
                ""
            ).lower()

            errors = " ".join(
                record.get("errors", [])
            ).lower()

            if (
                query in expression
                or query in status
                or query in errors
            ):
                matches.append(record)

        return matches

    # ---------------------------------------------------------
    # DELETE OPERATIONS
    # ---------------------------------------------------------

    def delete_record(self, record_id):

        return self.storage.delete(record_id)

    def clear_history(self):

        self.storage.clear()

    # ---------------------------------------------------------
    # STATISTICS
    # ---------------------------------------------------------

    def get_statistics(self):

        records = self.get_all_records()

        total = len(records)

        successful = sum(
            1
            for record in records
            if record.get("status") == "SUCCESS"
        )

        failed = sum(
            1
            for record in records
            if record.get("status") == "FAILED"
        )

        success_rate = (
            (successful / total) * 100
            if total
            else 0.0
        )

        return {
            "total": total,
            "successful": successful,
            "failed": failed,
            "success_rate": round(success_rate, 2)
        }
