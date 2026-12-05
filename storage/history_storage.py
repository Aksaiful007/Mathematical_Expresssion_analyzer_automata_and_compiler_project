
"""
Mathematical Expression Analyzer

Module: history_storage.py
Purpose: Provides persistent JSON storage for analysis history.
"""

import json
import os
from pathlib import Path
from threading import RLock


class HistoryStorageError(Exception):
    """Raised when history storage operations fail."""


class HistoryStorage:

    def __init__(self, file_path=None):

        project_root = Path(__file__).resolve().parent.parent

        self.file_path = (
            Path(file_path)
            if file_path is not None
            else project_root / "data" / "analysis_history.json"
        )

        self.file_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        self._lock = RLock()

        if not self.file_path.exists():
            self._write_records([])

    # ---------------------------------------------------------
    # INTERNAL OPERATIONS
    # ---------------------------------------------------------

    def _read_records(self):

        with self._lock:

            if not self.file_path.exists():
                return []

            try:
                with self.file_path.open(
                    "r",
                    encoding="utf-8"
                ) as file:

                    records = json.load(file)

                if not isinstance(records, list):
                    raise HistoryStorageError(
                        "History file must contain a JSON list."
                    )

                return records

            except json.JSONDecodeError as error:
                raise HistoryStorageError(
                    f"History file contains invalid JSON: {error}"
                ) from error

            except OSError as error:
                raise HistoryStorageError(
                    f"Could not read history file: {error}"
                ) from error

    def _write_records(self, records):

        with self._lock:

            temporary_path = self.file_path.with_suffix(
                self.file_path.suffix + ".tmp"
            )

            try:

                with temporary_path.open(
                    "w",
                    encoding="utf-8"
                ) as file:

                    json.dump(
                        records,
                        file,
                        indent=4,
                        ensure_ascii=False
                    )

                    file.flush()
                    os.fsync(file.fileno())

                os.replace(
                    temporary_path,
                    self.file_path
                )

            except OSError as error:

                try:
                    if temporary_path.exists():
                        temporary_path.unlink()
                except OSError:
                    pass

                raise HistoryStorageError(
                    f"Could not save history file: {error}"
                ) from error

    # ---------------------------------------------------------
    # PUBLIC API
    # ---------------------------------------------------------

    def load_all(self):
        """Return all stored analysis records."""

        return self._read_records()

    def save_all(self, records):
        """Replace the complete history collection."""

        if not isinstance(records, list):
            raise TypeError("Records must be provided as a list.")

        self._write_records(records)

    def add(self, record):
        """Append one analysis record."""

        if not isinstance(record, dict):
            raise TypeError("A history record must be a dictionary.")

        with self._lock:

            records = self._read_records()
            records.append(record)
            self._write_records(records)

        return record

    def get_by_id(self, record_id):
        """Retrieve one record by its unique identifier."""

        for record in self._read_records():

            if record.get("id") == record_id:
                return record

        return None

    def delete(self, record_id):
        """Delete one record and return whether it existed."""

        with self._lock:

            records = self._read_records()

            updated_records = [
                record
                for record in records
                if record.get("id") != record_id
            ]

            if len(updated_records) == len(records):
                return False

            self._write_records(updated_records)

        return True

    def clear(self):
        """Remove all stored analysis records."""

        self._write_records([])

    def count(self):
        """Return the total number of stored records."""

        return len(self._read_records())
