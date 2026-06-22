import sqlite3
import hashlib

# ======================
# HASH PASSWORD
# ======================

def hash_password(password):
    return hashlib.sha256(
        password.encode()
    ).hexdigest()

# ======================
# REGISTER USER
# ======================

def register_user(
    username,
    email,
    password
):

    conn = sqlite3.connect(
        "document_ai.db"
    )

    cursor = conn.cursor()

    try:

        cursor.execute("""
        INSERT INTO users(
            username,
            email,
            password
        )
        VALUES(?,?,?)
        """,
        (
            username,
            email,
            hash_password(password)
        ))

        conn.commit()

        return True

    except:

        return False

    finally:

        conn.close()

# ======================
# LOGIN USER
# ======================

def login_user(
    email,
    password
):

    conn = sqlite3.connect(
        "document_ai.db"
    )

    cursor = conn.cursor()

    cursor.execute("""
    SELECT id,username,password
    FROM users
    WHERE email=?
    """,
    (email,)
    )

    user = cursor.fetchone()

    conn.close()

    if user:

        if user[2] == hash_password(
            password
        ):

            return (
                user[0],
                user[1]
            )

    return None