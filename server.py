"""Run with Python 3.11+; no third-party server dependencies."""

import argparse
import os
from pathlib import Path

from backflow.ai import OllamaAdapter
from backflow.domain import RenewalService
from backflow.http import create_server


def main():
    parser = argparse.ArgumentParser(description="Backflow Renew local educational prototype")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--db", default=os.environ.get("BACKFLOW_DB", "data/backflow.sqlite3"))
    parser.add_argument("--seed", action="store_true", help="Add synthetic examples only if the database is empty")
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    db_path = Path(args.db)
    if not db_path.is_absolute():
        db_path = root / db_path
    service = RenewalService(db_path)
    if args.seed:
        service.seed()
    server = create_server(service, OllamaAdapter(), root / "public", args.port)
    print(f"Backflow Renew: http://127.0.0.1:{args.port}", flush=True)
    print("Local synthetic-data prototype. Ctrl+C stops the server.", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
