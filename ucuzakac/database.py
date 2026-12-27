"""SQLite veritabanı: takip edilen rotalar, fiyat geçmişi ve gönderilen bildirimler."""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from typing import Any

from ucuzakac.config import DB_PATH, ensure_app_dirs


def _connect() -> sqlite3.Connection:
    ensure_app_dirs()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with _connect() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS tracked_routes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                origin TEXT NOT NULL,
                destination TEXT NOT NULL,
                depart_date TEXT NOT NULL,
                return_date TEXT,
                target_price_try REAL NOT NULL,
                max_stops INTEGER DEFAULT 2,
                notes TEXT DEFAULT '',
                active INTEGER DEFAULT 1,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS price_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                route_id INTEGER,
                origin TEXT NOT NULL,
                destination TEXT NOT NULL,
                depart_date TEXT NOT NULL,
                price_try REAL NOT NULL,
                airline TEXT DEFAULT '',
                stops INTEGER DEFAULT 0,
                source TEXT DEFAULT 'google_flights',
                checked_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS alert_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                kind TEXT NOT NULL,
                title TEXT NOT NULL,
                recipient TEXT DEFAULT '',
                payload_json TEXT DEFAULT '{}',
                created_at TEXT NOT NULL
            );
            """
        )


def add_tracked_route(
    origin: str,
    destination: str,
    depart_date: str,
    target_price_try: float,
    return_date: str | None = None,
    max_stops: int = 2,
    notes: str = "",
) -> dict[str, Any]:
    init_db()
    now = datetime.now(timezone.utc).isoformat()
    with _connect() as conn:
        cur = conn.execute(
            """
            INSERT INTO tracked_routes
            (origin, destination, depart_date, return_date, target_price_try, max_stops, notes, active, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, 1, ?)
            """,
            (
                origin.upper(),
                destination.upper(),
                depart_date,
                return_date,
                target_price_try,
                max_stops,
                notes,
                now,
            ),
        )
        route_id = cur.lastrowid
    return {
        "id": route_id,
        "origin": origin.upper(),
        "destination": destination.upper(),
        "depart_date": depart_date,
        "return_date": return_date,
        "target_price_try": target_price_try,
        "max_stops": max_stops,
        "notes": notes,
        "active": True,
        "created_at": now,
    }


def list_tracked_routes(active_only: bool = True) -> list[dict[str, Any]]:
    init_db()
    query = "SELECT * FROM tracked_routes"
    if active_only:
        query += " WHERE active = 1"
    query += " ORDER BY id DESC"
    with _connect() as conn:
        rows = conn.execute(query).fetchall()
    return [dict(r) for r in rows]


def delete_tracked_route(route_id: int) -> bool:
    init_db()
    with _connect() as conn:
        cur = conn.execute("DELETE FROM tracked_routes WHERE id = ?", (route_id,))
        return cur.rowcount > 0


def record_price_point(
    origin: str,
    destination: str,
    depart_date: str,
    price_try: float,
    airline: str = "",
    stops: int = 0,
    source: str = "google_flights",
    route_id: int | None = None,
) -> None:
    init_db()
    now = datetime.now(timezone.utc).isoformat()
    with _connect() as conn:
        conn.execute(
            """
            INSERT INTO price_history
            (route_id, origin, destination, depart_date, price_try, airline, stops, source, checked_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (route_id, origin.upper(), destination.upper(), depart_date, price_try, airline, stops, source, now),
        )


def get_price_history(origin: str, destination: str, limit: int = 30) -> list[dict[str, Any]]:
    init_db()
    with _connect() as conn:
        rows = conn.execute(
            """
            SELECT * FROM price_history
            WHERE origin = ? AND destination = ?
            ORDER BY id DESC LIMIT ?
            """,
            (origin.upper(), destination.upper(), limit),
        ).fetchall()
    return [dict(r) for r in rows]


def log_alert(kind: str, title: str, recipient: str = "", payload: dict[str, Any] | None = None) -> None:
    init_db()
    now = datetime.now(timezone.utc).isoformat()
    with _connect() as conn:
        conn.execute(
            """
            INSERT INTO alert_logs (kind, title, recipient, payload_json, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (kind, title, recipient, json.dumps(payload or {}, ensure_ascii=False), now),
        )


def list_recent_alerts(limit: int = 20) -> list[dict[str, Any]]:
    init_db()
    with _connect() as conn:
        rows = conn.execute(
            "SELECT * FROM alert_logs ORDER BY id DESC LIMIT ?",
            (limit,),
        ).fetchall()
    return [dict(r) for r in rows]
