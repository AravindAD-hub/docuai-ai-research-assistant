import hashlib
import secrets
import sqlite3
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

from ..config import SQLITE_PATH


class AuthError(ValueError):
    pass


class AuthService:
    def __init__(self, db_path: str | Path = SQLITE_PATH):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize_db()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        return connection

    @staticmethod
    def _utc_now() -> str:
        return datetime.now(timezone.utc).isoformat()

    def _initialize_db(self) -> None:
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    user_id TEXT PRIMARY KEY,
                    full_name TEXT NOT NULL,
                    email TEXT NOT NULL UNIQUE,
                    password_salt TEXT NOT NULL,
                    password_hash TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS auth_tokens (
                    token_hash TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    expires_at TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY(user_id) REFERENCES users(user_id)
                )
                """
            )

    @staticmethod
    def _hash_password(password: str, salt: str) -> str:
        return hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt.encode("utf-8"),
            600_000,
        ).hex()

    def register(self, full_name: str, email: str, password: str) -> dict:
        full_name = full_name.strip()
        email = email.strip().lower()
        if not full_name:
            raise AuthError("Full name is required.")
        if "@" not in email or "." not in email:
            raise AuthError("Enter a valid email address.")
        if len(password) < 8:
            raise AuthError("Password must be at least 8 characters.")

        user_id = f"user_{uuid.uuid4().hex}"
        salt = secrets.token_hex(16)
        password_hash = self._hash_password(password, salt)
        try:
            with self._connect() as connection:
                connection.execute(
                    """
                    INSERT INTO users
                    (user_id, full_name, email, password_salt, password_hash, created_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        user_id,
                        full_name,
                        email,
                        salt,
                        password_hash,
                        self._utc_now(),
                    ),
                )
        except sqlite3.IntegrityError as exc:
            raise AuthError("An account with this email already exists.") from exc

        return self._create_session(user_id)

    def login(self, email: str, password: str) -> dict:
        email = email.strip().lower()
        with self._connect() as connection:
            user = connection.execute(
                "SELECT * FROM users WHERE email = ?",
                (email,),
            ).fetchone()

        if not user:
            raise AuthError("Invalid email or password.")
        expected = self._hash_password(password, user["password_salt"])
        if not secrets.compare_digest(expected, user["password_hash"]):
            raise AuthError("Invalid email or password.")
        return self._create_session(user["user_id"])

    def _create_session(self, user_id: str) -> dict:
        token = secrets.token_urlsafe(32)
        token_hash = hashlib.sha256(token.encode("utf-8")).hexdigest()
        expires_at = (
            datetime.now(timezone.utc) + timedelta(days=7)
        ).isoformat()
        with self._connect() as connection:
            connection.execute(
                """
                INSERT INTO auth_tokens
                (token_hash, user_id, expires_at, created_at)
                VALUES (?, ?, ?, ?)
                """,
                (token_hash, user_id, expires_at, self._utc_now()),
            )
            user = connection.execute(
                "SELECT user_id, full_name, email, created_at FROM users WHERE user_id = ?",
                (user_id,),
            ).fetchone()
        return {"access_token": token, "expires_at": expires_at, "user": dict(user)}

    def get_user_by_token(self, token: str) -> dict:
        token_hash = hashlib.sha256(token.encode("utf-8")).hexdigest()
        with self._connect() as connection:
            row = connection.execute(
                """
                SELECT u.user_id, u.full_name, u.email, u.created_at, t.expires_at
                FROM auth_tokens t
                JOIN users u ON u.user_id = t.user_id
                WHERE t.token_hash = ?
                """,
                (token_hash,),
            ).fetchone()
        if not row:
            raise AuthError("Authentication is required.")
        if datetime.fromisoformat(row["expires_at"]) <= datetime.now(timezone.utc):
            raise AuthError("Your session has expired. Please sign in again.")
        return {
            "user_id": row["user_id"],
            "full_name": row["full_name"],
            "email": row["email"],
            "created_at": row["created_at"],
        }

    def logout(self, token: str) -> None:
        token_hash = hashlib.sha256(token.encode("utf-8")).hexdigest()
        with self._connect() as connection:
            connection.execute(
                "DELETE FROM auth_tokens WHERE token_hash = ?",
                (token_hash,),
            )
