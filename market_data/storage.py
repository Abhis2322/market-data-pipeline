"""Persist immutable run snapshots and an indexed SQLite run history."""
import json
import sqlite3
from pathlib import Path
from uuid import uuid4
from datetime import datetime, timezone


def persist(root, ticker, raw, result, metadata):
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)
    run_id = uuid4().hex
    folder = root / run_id
    folder.mkdir()
    raw.to_parquet(folder / "raw.parquet")
    result["clean_data"].to_parquet(folder / "processed.parquet")
    result["clean_data"].to_csv(folder / "processed.csv")
    payload = {k: v for k, v in result.items() if k != "clean_data"}
    payload.update(run_id=run_id, ticker=ticker, metadata=metadata,
                   created_at=datetime.now(timezone.utc).isoformat())
    (folder / "quality.json").write_text(json.dumps(payload, indent=2, allow_nan=False), encoding="utf-8")
    with sqlite3.connect(root / "runs.sqlite") as db:
        db.execute("CREATE TABLE IF NOT EXISTS runs (id TEXT PRIMARY KEY, ticker TEXT, created TEXT, score REAL, accepted INTEGER)")
        db.execute("INSERT INTO runs VALUES (?, ?, ?, ?, ?)",
                   (run_id, ticker, payload["created_at"], result["quality_score"], int(result["accepted"])))
    return folder
