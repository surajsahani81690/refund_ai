from contextlib import closing
import hashlib
import hmac
import secrets
import sqlite3

DB_PATH = "database.db"


def hash_password(password: str, salt: bytes | None = None) -> str:
  salt = salt or secrets.token_bytes(16)
  digest = hashlib.scrypt(
      password.encode("utf-8"), salt=salt, n=2**14, r=8, p=1
  )
  return f"{salt.hex()}:{digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
  salt_hex, digest_hex = stored.split(":", 1)
  candidate = hash_password(password, bytes.fromhex(salt_hex)).split(":", 1)[1]
  return hmac.compare_digest(candidate, digest_hex)


def init_db() -> None:
  with closing(sqlite3.connect(DB_PATH)) as conn, conn:
    conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                pass_hash TEXT NOT NULL
            )
        """)
    users = [
            ("Suraj","5178"),
            ("Rehan","1234"),
            ("Musaif","3214"),
            ("Rishu","5432"),
            ("Siddharth","9876")
        ]
    conn.executemany(
        "INSERT OR IGNORE INTO users (name, pass_hash) VALUES (?, ?)",
        ((name, hash_password(pw)) for name, pw in users),
    )


def authenticate(name: str, password: str) -> bool:
  with closing(sqlite3.connect(DB_PATH)) as conn:
    row = conn.execute(
        "SELECT pass_hash FROM users WHERE name = ?",
        (name,),
    ).fetchone()

  return bool(row and verify_password(password, row[0]))


def welcome() -> str | None:
  name = input("give the name: ").strip()
  password = input("give the password: ")

  if authenticate(name, password):
    return "Welcome to the portal"
  return None


if __name__ == "__main__":
  init_db()
  message = welcome()
  print(message or "Invalid username or password")
