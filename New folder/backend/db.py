"""
MediCare Pro — db.py
Shared Excel database helpers.
All features use these functions to read/write their Excel files.

USAGE:
    from db import ExcelDB
    db = ExcelDB(Config.USERS_FILE, schema=USERS_SCHEMA)
    db.insert({'name': 'John', 'email': 'j@example.com', ...})
    users = db.find_all()
    user  = db.find_one('email', 'j@example.com')
    db.update('user_id', '123', {'name': 'Johnny'})
    db.delete('user_id', '123')
"""

import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd
from openpyxl import load_workbook


def _utcnow() -> str:
    """Return current UTC time as ISO string."""
    return datetime.now(timezone.utc).isoformat()


class ExcelDB:
    """
    A simple key-value style database backed by an Excel (.xlsx) file.
    Each row is a record. Each column is a field.

    Parameters
    ----------
    filepath : Path | str
        Path to the Excel file. Created automatically if it doesn't exist.
    schema : dict[str, type]
        Column definitions. Example:
            {'user_id': str, 'name': str, 'email': str, 'created_at': str}
        The file will be created with these columns if it doesn't exist.
    sheet_name : str
        Excel sheet name (default: 'data').
    id_column : str
        Name of the primary key column (default: 'id').
        Auto-generated UUIDs are used when inserting without an explicit id.
    """

    def __init__(
        self,
        filepath: Path | str,
        schema: dict[str, type],
        sheet_name: str = 'data',
        id_column: str = 'id',
    ):
        self.filepath   = Path(filepath)
        self.schema     = schema
        self.sheet_name = sheet_name
        self.id_column  = id_column
        self._ensure_file()

    # ── Internal helpers ──────────────────────────────────────────────────────

    def _ensure_file(self) -> None:
        """Create the Excel file with headers if it doesn't exist."""
        if not self.filepath.exists():
            df = pd.DataFrame(columns=list(self.schema.keys()))
            df.to_excel(self.filepath, index=False, sheet_name=self.sheet_name)

    def _read(self) -> pd.DataFrame:
        """Load the Excel sheet into a DataFrame."""
        try:
            df = pd.read_excel(self.filepath, sheet_name=self.sheet_name, dtype=str)
            # Ensure all schema columns exist (handles schema additions over time)
            for col in self.schema:
                if col not in df.columns:
                    df[col] = ''
            return df
        except Exception as e:
            raise RuntimeError(f"Failed to read {self.filepath}: {e}") from e

    def _write(self, df: pd.DataFrame) -> None:
        """Write the DataFrame back to the Excel file."""
        # Preserve column order from schema
        ordered_cols = [c for c in self.schema if c in df.columns]
        extra_cols   = [c for c in df.columns if c not in ordered_cols]
        df = df[ordered_cols + extra_cols]
        df.to_excel(self.filepath, index=False, sheet_name=self.sheet_name)

    def _row_to_dict(self, row: pd.Series) -> dict:
        """Convert a DataFrame row to a clean dict, replacing NaN with None."""
        return {k: (None if pd.isna(v) else v) for k, v in row.items()}

    # ── Public API ────────────────────────────────────────────────────────────

    def insert(self, record: dict[str, Any]) -> dict:
        """
        Insert a new record.
        Automatically adds id (UUID) and created_at if not provided.

        Returns the inserted record as a dict.
        """
        df = self._read()

        # Auto-fill id and timestamps
        if self.id_column not in record or not record[self.id_column]:
            record[self.id_column] = str(uuid.uuid4())
        if 'created_at' in self.schema and 'created_at' not in record:
            record['created_at'] = _utcnow()
        if 'updated_at' in self.schema:
            record['updated_at'] = _utcnow()

        new_row = pd.DataFrame([record])
        df = pd.concat([df, new_row], ignore_index=True)
        self._write(df)
        return record

    def find_all(self, filters: dict[str, Any] = None) -> list[dict]:
        """
        Return all records, optionally filtered by column=value pairs.

        Example:
            db.find_all({'role': 'patient'})
        """
        df = self._read()
        if filters:
            for col, val in filters.items():
                if col in df.columns:
                    df = df[df[col].astype(str) == str(val)]
        return [self._row_to_dict(row) for _, row in df.iterrows()]

    def find_one(self, column: str, value: Any) -> dict | None:
        """
        Return the first record where column == value, or None if not found.
        """
        df = self._read()
        if column not in df.columns:
            return None
        matches = df[df[column].astype(str) == str(value)]
        if matches.empty:
            return None
        return self._row_to_dict(matches.iloc[0])

    def update(self, id_value: Any, updates: dict[str, Any]) -> dict | None:
        """
        Update the record with id_column == id_value.
        Returns the updated record, or None if not found.
        """
        df = self._read()
        mask = df[self.id_column].astype(str) == str(id_value)
        if not mask.any():
            return None

        for col, val in updates.items():
            if col in df.columns:
                df.loc[mask, col] = val

        if 'updated_at' in df.columns:
            df.loc[mask, 'updated_at'] = _utcnow()

        self._write(df)
        return self._row_to_dict(df[mask].iloc[0])

    def delete(self, id_value: Any) -> bool:
        """
        Delete the record with id_column == id_value.
        Returns True if deleted, False if not found.
        """
        df = self._read()
        mask = df[self.id_column].astype(str) == str(id_value)
        if not mask.any():
            return False
        df = df[~mask]
        self._write(df)
        return True

    def count(self, filters: dict[str, Any] = None) -> int:
        """Return the number of records, optionally filtered."""
        return len(self.find_all(filters))

    def exists(self, column: str, value: Any) -> bool:
        """Return True if any record has column == value."""
        return self.find_one(column, value) is not None
