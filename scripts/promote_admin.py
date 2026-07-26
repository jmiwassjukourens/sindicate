"""Promueve un usuario a admin por email. Uso: python scripts/promote_admin.py admin@test.com"""

import sqlite3
import sys
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "sindicato.db"


def main() -> None:
    if len(sys.argv) != 2:
        print("Uso: python scripts/promote_admin.py <email>")
        sys.exit(1)

    email = sys.argv[1]
    if not DB_PATH.exists():
        print(f"No existe la base de datos: {DB_PATH}")
        print("Levantá la app al menos una vez para que se cree sindicato.db")
        sys.exit(1)

    conn = sqlite3.connect(DB_PATH)
    cur = conn.execute("UPDATE usuarios SET es_admin = 1 WHERE email = ?", (email,))
    conn.commit()
    if cur.rowcount == 0:
        print(f"No se encontró usuario con email: {email}")
        sys.exit(1)
    print(f"OK: {email} ahora es admin.")


if __name__ == "__main__":
    main()
