"""Lista usuarios en la base local. Uso: python scripts/check_users.py"""

import sqlite3
import sys
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "sindicato.db"


def main() -> None:
    if not DB_PATH.exists():
        print(f"No existe {DB_PATH}")
        print("Levantá la app al menos una vez: uvicorn api.main:app --reload")
        sys.exit(1)

    conn = sqlite3.connect(DB_PATH)
    rows = conn.execute(
        "SELECT email, nickname, es_admin FROM usuarios ORDER BY email"
    ).fetchall()
    conn.close()

    if not rows:
        print("La base existe pero no hay usuarios.")
        print("Verificá que SEED_ADMIN=true en .env y reiniciá la app.")
        sys.exit(1)

    print(f"Usuarios en {DB_PATH}:\n")
    for email, nickname, es_admin in rows:
        rol = "admin" if es_admin else "usuario"
        print(f"  - {email} ({nickname}) [{rol}]")


if __name__ == "__main__":
    main()
