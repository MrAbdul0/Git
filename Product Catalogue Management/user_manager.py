from datetime import datetime, timedelta, timezone
from lead_tracker_mini import get_connection
from security import hash_refresh_token, REFRESH_TOKEN_EXPIRE_DAYS
from security import hash_password, verify_password
from psycopg.errors import UniqueViolation

def create_user(username, email, password):
    username = username.strip().lower()
    email = email.strip().lower()

    if not username:
        raise ValueError("Username cannot be empty")

    if not email:
        raise ValueError("Email cannot be empty")

    if not password:
        raise ValueError("Password cannot be empty")

    if len(password) < 8:
        raise ValueError("Password must be at least 8 characters")

    hashed_password = hash_password(password)
    conn = get_connection()

    try:
        cursor = conn.execute(
            """
            INSERT INTO users(username, email, hashed_password)
            VALUES(%s, %s, %s)
            RETURNING id
            """,
            (username, email, hashed_password)
        )

        user_id = cursor.fetchone()[0]

        conn.commit()
    except UniqueViolation:
        conn.rollback()
        raise ValueError("Username or email already exists")

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()
    return user_id

def get_user_by_email(email):
    email = email.strip().lower()

    conn = get_connection()

    try:
        row = conn.execute(
            """
            SELECT id, username, email, hashed_password
            FROM users
            WHERE email = %s
            """,
            (email,)
        ).fetchone()

    finally:
        conn.close()

    return row

def authenticate_user(email, password):
    user = get_user_by_email(email)
    if user is None:
        raise ValueError("Incorrect email or password")

    hashed_password = user[3]

    if not verify_password(password, hashed_password):
        raise ValueError("Incorrect email or password")

    return user

def store_refresh_token(user_id, refresh_token):
    token_hash = hash_refresh_token(refresh_token)

    expires_at = datetime.now(timezone.utc) + timedelta(days = REFRESH_TOKEN_EXPIRE_DAYS)

    conn = get_connection()

    try:
        conn.execute(
            """
            INSERT INTO refresh_tokens (user_id, token_hash, expires_at)
            VALUES  (%s, %s, %s)
            """,
            (user_id, token_hash, expires_at)
        )

        conn.commit()
    except Exception:
        conn.rollback()
        raise 

    finally:
        conn.close()


def get_valid_refresh_token(refresh_token):

    token_hash = hash_refresh_token(refresh_token)

    conn = get_connection()

    try:
        row = conn.execute(
            """
            SELECT user_id
            FROM refresh_tokens
            WHERE token_hash = %s
              AND expires_at > NOW()
              AND revoked_at IS NULL
            """,
            (token_hash,)
        ).fetchone()

    finally:
        conn.close()

    return row

def revoke_refresh_token(refresh_token):

    token_hash = hash_refresh_token(refresh_token)

    conn = get_connection()

    try:
        conn.execute(
            """
            UPDATE refresh_tokens
            SET revoked_at = NOW()
            WHERE token_hash = %s
                AND revoked_at IS NULL
            """,
            (token_hash,)
        )

        conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()

def rotate_refresh_token(old_refresh_token, new_refresh_token):

    old_token_hash = hash_refresh_token(old_refresh_token)
    new_token_hash = hash_refresh_token(new_refresh_token)

    expires_at = datetime.now(timezone.utc) + timedelta(
        days=REFRESH_TOKEN_EXPIRE_DAYS
    )

    conn = get_connection()

    try:
        row = conn.execute(
            """
            SELECT rt.id, rt.user_id, u.username
            FROM refresh_tokens AS rt
            JOIN users AS u ON u.id = rt.user_id
            WHERE rt.token_hash = %s
              AND rt.expires_at > NOW()
              AND rt.revoked_at IS NULL
            FOR UPDATE OF rt
            """,
            (old_token_hash,)
        ).fetchone()

        if row is None:
            conn.rollback()
            return None

        token_id = row[0]
        user_id = row[1]
        username = row[2]

        conn.execute(
            """
            UPDATE refresh_tokens
            SET revoked_at = NOW()
            WHERE id = %s
            """,
            (token_id,)
        )

        conn.execute(
            """
            INSERT INTO refresh_tokens (
                user_id,
                token_hash,
                expires_at
            )
            VALUES (%s, %s, %s)
            """,
            (user_id, new_token_hash, expires_at)
        )

        conn.commit()

        return user_id, username

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()
