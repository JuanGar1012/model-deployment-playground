from __future__ import annotations

import json
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any


class RequestStore:
    def __init__(self, db_path: Path):
        self._db_path = db_path
        self._db_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self._db_path)

    def _initialize(self) -> None:
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS inference_requests (
                    request_id TEXT PRIMARY KEY,
                    requested_at TEXT NOT NULL,
                    model_id TEXT NOT NULL,
                    model_version TEXT,
                    status TEXT NOT NULL,
                    latency_ms REAL,
                    input_text TEXT NOT NULL,
                    output_json TEXT,
                    error_message TEXT
                )
                """
            )

    def ping(self) -> bool:
        with self._connect() as connection:
            cursor = connection.execute("SELECT 1")
            return cursor.fetchone()[0] == 1

    def record_success(
        self,
        *,
        request_id: str,
        requested_at: datetime,
        model_id: str,
        model_version: str | None,
        latency_ms: float,
        input_text: str,
        output: dict[str, Any],
    ) -> None:
        self._insert_record(
            request_id=request_id,
            requested_at=requested_at,
            model_id=model_id,
            model_version=model_version,
            status="success",
            latency_ms=latency_ms,
            input_text=input_text,
            output_json=json.dumps(output),
            error_message=None,
        )

    def record_error(
        self,
        *,
        request_id: str,
        requested_at: datetime,
        model_id: str,
        model_version: str | None,
        latency_ms: float,
        input_text: str,
        error_message: str,
    ) -> None:
        self._insert_record(
            request_id=request_id,
            requested_at=requested_at,
            model_id=model_id,
            model_version=model_version,
            status="error",
            latency_ms=latency_ms,
            input_text=input_text,
            output_json=None,
            error_message=error_message,
        )

    def _insert_record(
        self,
        *,
        request_id: str,
        requested_at: datetime,
        model_id: str,
        model_version: str | None,
        status: str,
        latency_ms: float,
        input_text: str,
        output_json: str | None,
        error_message: str | None,
    ) -> None:
        with self._connect() as connection:
            connection.execute(
                """
                INSERT OR REPLACE INTO inference_requests (
                    request_id,
                    requested_at,
                    model_id,
                    model_version,
                    status,
                    latency_ms,
                    input_text,
                    output_json,
                    error_message
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    request_id,
                    requested_at.isoformat(),
                    model_id,
                    model_version,
                    status,
                    latency_ms,
                    input_text,
                    output_json,
                    error_message,
                ),
            )

    def list_recent(self, limit: int) -> list[dict[str, Any]]:
        with self._connect() as connection:
            cursor = connection.execute(
                """
                SELECT request_id, requested_at, model_id, model_version, status, latency_ms, input_text, output_json, error_message
                FROM inference_requests
                ORDER BY requested_at DESC
                LIMIT ?
                """,
                (limit,),
            )
            rows = cursor.fetchall()

        items = []
        for row in rows:
            items.append(
                {
                    "request_id": row[0],
                    "requested_at": row[1],
                    "model_id": row[2],
                    "model_version": row[3],
                    "status": row[4],
                    "latency_ms": row[5],
                    "input_text": row[6],
                    "output": json.loads(row[7]) if row[7] else None,
                    "error_message": row[8],
                }
            )
        return items
