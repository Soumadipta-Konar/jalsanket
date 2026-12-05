"""
Station Service: reads metadata, return-period thresholds, configured villages,
and optional superadmin threshold overrides stored in SQLite.
"""

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from app.db import Database

STATIONS_PATH = Path("data/stations.json")


class StationService:
    def __init__(self, stations_path: Path = STATIONS_PATH, db: Optional[Database] = None):
        self.stations_path = stations_path
        self._db = db
        self._stations: Dict[str, Dict[str, Any]] = {}
        self.load()

    def _get_db(self) -> Database:
        if self._db is None:
            self._db = Database()
        return self._db

    def load(self) -> None:
        if not self.stations_path.exists():
            raise FileNotFoundError(f"Missing stations file at {self.stations_path}")
        with open(self.stations_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            self._stations = {st["id"]: st for st in data}

    def _apply_override(self, st: Dict[str, Any]) -> Dict[str, Any]:
        st_copy = json.loads(json.dumps(st))
        try:
            db = self._get_db()
            with db.connect() as conn:
                row = conn.execute(
                    "SELECT * FROM threshold_overrides WHERE station_id = ?", (st["id"],)
                ).fetchone()
            if row:
                st_copy["thresholds"] = {
                    **st_copy.get("thresholds", {}),
                    "watch": float(row["watch"]),
                    "warning": float(row["warning"]),
                    "danger": float(row["danger"]),
                    "rising_fast_24h": float(row["rising_fast_24h"]),
                    "override_note": row["note"],
                    "override_by": row["updated_by"],
                    "override_at": row["updated_at"],
                }
        except Exception:
            pass
        return st_copy

    def list_stations(self) -> List[Dict[str, Any]]:
        return [self._apply_override(st) for st in self._stations.values()]

    def get_station(self, station_id: str) -> Optional[Dict[str, Any]]:
        st = self._stations.get(station_id)
        if not st:
            return None
        return self._apply_override(st)

    def set_threshold_override(
        self,
        station_id: str,
        watch: float,
        warning: float,
        danger: float,
        rising_fast_24h: float,
        updated_by: str,
        note: Optional[str] = None,
    ) -> Dict[str, Any]:
        if station_id not in self._stations:
            raise KeyError(f"Unknown station: {station_id}")
        if not (0 < watch < warning < danger) or rising_fast_24h <= 0:
            raise ValueError("Thresholds must satisfy 0 < watch < warning < danger and rising_fast_24h > 0")
        now_utc = datetime.now(timezone.utc).isoformat()
        db = self._get_db()
        with db.connect() as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO threshold_overrides
                (station_id, watch, warning, danger, rising_fast_24h, note, updated_by, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    station_id,
                    float(watch),
                    float(warning),
                    float(danger),
                    float(rising_fast_24h),
                    note or "Superadmin operational override",
                    updated_by,
                    now_utc,
                ),
            )
        return self.get_station(station_id)  # type: ignore[return-value]
