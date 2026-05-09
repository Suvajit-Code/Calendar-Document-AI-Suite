"""Database client initialization - Demo mode without Supabase."""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from typing import Any

from .config import get_settings

settings = get_settings()


@dataclass
class MockResponse:
    """Small response object that mimics the Supabase client shape."""

    data: list[dict[str, Any]]
    error: Any = None


class MockQuery:
    """Chainable in-memory query builder."""

    def __init__(self, client: "MockDB", table_name: str):
        self.client = client
        self.table_name = table_name
        self.operation = "select"
        self.insert_payload: list[dict[str, Any]] = []
        self.update_payload: dict[str, Any] = {}
        self.filters: list[tuple[str, str, Any]] = []
        self.order_by: str | None = None
        self.order_desc = False
        self.group_column: str | None = None
        self.return_single = False

    def select(self, *args, **kwargs):
        self.operation = "select"
        return self

    def insert(self, data):
        self.operation = "insert"
        self.insert_payload = data if isinstance(data, list) else [data]
        return self

    def update(self, data):
        self.operation = "update"
        self.update_payload = data
        return self

    def delete(self):
        self.operation = "delete"
        return self

    def eq(self, column: str, value):
        self.filters.append((column, "eq", value))
        return self

    def gte(self, column: str, value):
        self.filters.append((column, "gte", value))
        return self

    def lte(self, column: str, value):
        self.filters.append((column, "lte", value))
        return self

    def order(self, column: str, desc: bool = False):
        self.order_by = column
        self.order_desc = desc
        return self

    def group_by(self, column: str):
        self.group_column = column
        return self

    def single(self):
        self.return_single = True
        return self

    def _coerce_compare(self, left: Any, right: Any) -> tuple[Any, Any]:
        if isinstance(left, str) and isinstance(right, str):
            return left, right
        return left, right

    def _matches(self, row: dict[str, Any]) -> bool:
        for column, operator, value in self.filters:
            left = row.get(column)
            left, right = self._coerce_compare(left, value)
            if operator == "eq" and left != right:
                return False
            if operator == "gte" and (left is None or left < right):
                return False
            if operator == "lte" and (left is None or left > right):
                return False
        return True

    def _select_rows(self) -> list[dict[str, Any]]:
        rows = [row.copy() for row in self.client._tables.get(self.table_name, []) if self._matches(row)]
        if self.order_by:
            rows.sort(key=lambda row: row.get(self.order_by), reverse=self.order_desc)
        if self.group_column:
            grouped: dict[Any, int] = {}
            for row in rows:
                key = row.get(self.group_column)
                grouped[key] = grouped.get(key, 0) + 1
            return [{self.group_column: key, "count": count} for key, count in grouped.items()]
        return rows

    def execute(self):
        if self.operation == "insert":
            rows = self.client._tables.setdefault(self.table_name, [])
            for item in self.insert_payload:
                rows.append(item.copy())
            return MockResponse(data=[item.copy() for item in self.insert_payload])

        if self.operation == "update":
            rows = self.client._tables.setdefault(self.table_name, [])
            updated_rows: list[dict[str, Any]] = []
            for row in rows:
                if self._matches(row):
                    row.update(self.update_payload)
                    updated_rows.append(row.copy())
            return MockResponse(data=updated_rows)

        if self.operation == "delete":
            rows = self.client._tables.setdefault(self.table_name, [])
            remaining_rows: list[dict[str, Any]] = []
            deleted_rows: list[dict[str, Any]] = []
            for row in rows:
                if self._matches(row):
                    deleted_rows.append(row.copy())
                else:
                    remaining_rows.append(row)
            self.client._tables[self.table_name] = remaining_rows
            return MockResponse(data=deleted_rows)

        rows = self._select_rows()
        if self.return_single:
            rows = rows[:1]
        return MockResponse(data=rows)


class MockDB:
    """Mock database client for demo/testing."""

    _instance = None

    def __init__(self):
        self._tables: dict[str, list[dict[str, Any]]] = {}

    @classmethod
    def get_client(cls):
        """Get or create mock DB client."""
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    @classmethod
    def close(cls):
        """Close the database connection."""
        cls._instance = None

    def table(self, table_name: str):
        """Mock table access."""
        return MockQuery(self, table_name)


def get_supabase_client():
    """Dependency for getting database client (mock version)."""
    return MockDB.get_client()
