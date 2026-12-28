import secrets
import hashlib
import os
import jwt
from datetime import datetime, timedelta, timezone
from pwdlib import PasswordHash
password_hash = PasswordHash.recommended()

SECRET_KEY = os.getenv("JWT_SECRET_KEY")
if not SECRET_KEY:
    raise RuntimeError("JWT_SECRET_KEY environment variable is not set")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
REFRESH_TOKEN_EXPIRE_DAYS = 7

def hash_password(password:str):
    return password_hash.hash(password)

def verify_password(plain_password:str, hashed_password:str)->bool:
    return password_hash.verify(plain_password, hashed_password)

def create_access_token(data:dict):
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes = ACCESS_TOKEN_EXPIRE_MINUTES )
    to_encode.update(
        {"exp": expire}
    )

    encoded_jwt = jwt.encode(
        to_encode,
        SECRET_KEY,
        algorithm = ALGORITHM
    )
    return encoded_jwt

def verify_access_token(token:str):

    try:
        payload =jwt.decode(
            token,
            SECRET_KEY,
            algorithms = [ALGORITHM]
        )

        user_id = payload.get("sub")

        if user_id is None:
            raise ValueError("Invalid Token")

        return payload

    except jwt.InvalidTokenError:
        raise ValueError("Could not validate credentials")

def generate_refresh_token():
    return secrets.token_urlsafe(64)

def hash_refresh_token(token: str):
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


