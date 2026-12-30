"""Authentication helpers: password hashing and signed JWT."""
import os, time
import jwt
from werkzeug.security import generate_password_hash, check_password_hash
from database import connect

JWT_SECRET = os.environ.get("JWT_SECRET", "local-development-secret-change-me")
JWT_ALGORITHM = "HS256"
TOKEN_MINUTES = 60

def register(username, password, db_path):
    username = username.strip()
    if len(username) < 3 or len(password) < 8:
        raise ValueError("Username must be 3+ characters and password at least 8 characters.")
    try:
        with connect(db_path) as con:
            con.execute("INSERT INTO users(username,password_hash) VALUES(?,?)",
                        (username, generate_password_hash(password)))
        return True
    except Exception as exc:
        if "UNIQUE" in str(exc):
            raise ValueError("That username is already registered.") from exc
        raise

def login(username, password, db_path):
    with connect(db_path) as con:
        row = con.execute("SELECT * FROM users WHERE username=?", (username.strip(),)).fetchone()
    if not row or not check_password_hash(row["password_hash"], password):
        return None
    now = int(time.time())
    token = jwt.encode({"sub": str(row["id"]), "role": row["role"],
                        "iat": now, "exp": now + TOKEN_MINUTES * 60}, JWT_SECRET,
                       algorithm=JWT_ALGORITHM)
    return token

def verify_token(token):
    try:
        claims = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        return int(claims["sub"])
    except (jwt.InvalidTokenError, KeyError, ValueError, TypeError):
        return None
