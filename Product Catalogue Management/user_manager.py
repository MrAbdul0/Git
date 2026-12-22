from lead_tracker_mini import get_connection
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

