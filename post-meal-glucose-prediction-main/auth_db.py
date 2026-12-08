import sqlite3
import os
import hashlib
import secrets
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "users.db")


def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def hash_password(password: str, salt: bytes = None) -> tuple[str, str]:
    if salt is None:
        salt = secrets.token_bytes(16)
    hashed = hashlib.pbkdf2_hmac(
        'sha256',
        password.encode('utf-8'),
        salt,
        100000
    )
    return hashed.hex(), salt.hex()


def verify_password(password: str, stored_hash_hex: str, stored_salt_hex: str) -> bool:
    salt = bytes.fromhex(stored_salt_hex)
    computed_hash_hex, _ = hash_password(password, salt)
    return secrets.compare_digest(computed_hash_hex, stored_hash_hex)


def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            salt TEXT NOT NULL,
            role TEXT DEFAULT 'patient',
            created_at TEXT NOT NULL,
            last_login TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS prediction_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_email TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            bg_before REAL NOT NULL,
            prediction REAL NOT NULL,
            status TEXT NOT NULL,
            carbs REAL NOT NULL,
            protein REAL NOT NULL,
            calories REAL NOT NULL,
            shared_with_doctor_email TEXT,
            doctor_notes TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS chat_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sender_email TEXT NOT NULL,
            receiver_email TEXT NOT NULL,
            sender_name TEXT NOT NULL,
            sender_role TEXT NOT NULL,
            message TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            is_read INTEGER DEFAULT 0
        )
    """)

    conn.commit()
    conn.close()


def register_user(full_name: str, email: str, password: str, role: str = "patient") -> tuple[bool, str]:
    email_clean = email.strip().lower()
    full_name_clean = full_name.strip()

    if not full_name_clean:
        return False, "Full name is required."
    if not email_clean or "@" not in email_clean:
        return False, "A valid email address is required."
    if not password or len(password) < 6:
        return False, "Password must be at least 6 characters long."

    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("SELECT id FROM users WHERE lower(email) = ?", (email_clean,))
        if cursor.fetchone():
            conn.close()
            return False, "An account with this email address already exists."

        pwd_hash, salt_hex = hash_password(password)
        now = datetime.now().isoformat()

        cursor.execute("""
            INSERT INTO users (full_name, email, password_hash, salt, role, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (full_name_clean, email_clean, pwd_hash, salt_hex, role, now))

        conn.commit()
        conn.close()
        return True, "Account created successfully!"
    except Exception as e:
        conn.close()
        return False, f"Registration error: {str(e)}"


def authenticate_user(email: str, password: str) -> tuple[bool, dict | str]:
    email_clean = email.strip().lower()
    if not email_clean or not password:
        return False, "Email and password are required."

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, full_name, email, password_hash, salt, role, created_at, last_login
        FROM users
        WHERE lower(email) = ?
    """, (email_clean,))

    user = cursor.fetchone()

    if not user:
        conn.close()
        return False, "Invalid email or password."

    stored_hash = user["password_hash"]
    stored_salt = user["salt"]

    if verify_password(password, stored_hash, stored_salt):
        now = datetime.now().isoformat()
        cursor.execute("UPDATE users SET last_login = ? WHERE id = ?", (now, user["id"]))
        conn.commit()
        
        user_info = {
            "id": user["id"],
            "full_name": user["full_name"],
            "email": user["email"],
            "role": user["role"],
            "created_at": user["created_at"]
        }
        conn.close()
        return True, user_info

    conn.close()
    return False, "Invalid email or password."


def reset_password(email: str, new_password: str) -> tuple[bool, str]:
    email_clean = email.strip().lower()
    if not email_clean:
        return False, "Email address is required."
    if not new_password or len(new_password) < 6:
        return False, "New password must be at least 6 characters long."

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT id FROM users WHERE lower(email) = ?", (email_clean,))
    user = cursor.fetchone()

    if not user:
        conn.close()
        return False, "No account found with this email address."

    pwd_hash, salt_hex = hash_password(new_password)
    cursor.execute("""
        UPDATE users
        SET password_hash = ?, salt = ?
        WHERE id = ?
    """, (pwd_hash, salt_hex, user["id"]))

    conn.commit()
    conn.close()
    return True, "Password has been successfully updated!"


# ============================================================
# PREDICTION HISTORY & REPORT SHARING DATABASE METHODS
# ============================================================

def save_prediction(user_email: str, bg_before: float, prediction: float, status: str, carbs: float, protein: float, calories: float) -> int:
    conn = get_db_connection()
    cursor = conn.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    cursor.execute("""
        INSERT INTO prediction_history (user_email, timestamp, bg_before, prediction, status, carbs, protein, calories)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (user_email.lower(), now, bg_before, prediction, status, carbs, protein, calories))
    conn.commit()
    history_id = cursor.lastrowid
    conn.close()
    return history_id


def get_user_history(user_email: str) -> list[dict]:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT h.id, h.user_email, h.timestamp, h.bg_before, h.prediction, h.status, h.carbs, h.protein, h.calories,
               h.shared_with_doctor_email, h.doctor_notes, u.full_name as doctor_name
        FROM prediction_history h
        LEFT JOIN users u ON lower(h.shared_with_doctor_email) = lower(u.email)
        WHERE lower(h.user_email) = ?
        ORDER BY h.id DESC
    """, (user_email.lower(),))
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_doctor_shared_history(doctor_email: str) -> list[dict]:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT h.id, h.user_email, h.timestamp, h.bg_before, h.prediction, h.status, h.carbs, h.protein, h.calories,
               h.shared_with_doctor_email, h.doctor_notes, u.full_name as patient_name
        FROM prediction_history h
        LEFT JOIN users u ON lower(h.user_email) = lower(u.email)
        WHERE lower(h.shared_with_doctor_email) = ?
        ORDER BY h.id DESC
    """, (doctor_email.lower(),))
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def share_report_with_doctor(history_id: int, doctor_email: str) -> bool:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE prediction_history
        SET shared_with_doctor_email = ?
        WHERE id = ?
    """, (doctor_email.lower(), history_id))
    conn.commit()
    conn.close()
    return True


def add_doctor_notes(history_id: int, notes: str) -> bool:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE prediction_history
        SET doctor_notes = ?
        WHERE id = ?
    """, (notes.strip(), history_id))
    conn.commit()
    conn.close()
    return True


def get_all_clinicians() -> list[dict]:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, full_name, email, role
        FROM users
        WHERE lower(role) = 'clinician' OR lower(role) = 'doctor'
        ORDER BY full_name ASC
    """)
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_formatted_clinicians() -> list[dict]:
    clinicians = get_all_clinicians()
    formatted = []
    for c in clinicians:
        name = c["full_name"].strip()
        if name.lower().endswith(".ai"):
            name = name[:-3].strip()
        if not name.lower().startswith("dr.") and not name.lower().startswith("doctor"):
            name = f"Dr. {name.capitalize()}"
        formatted.append({
            "id": c["id"],
            "full_name": c["full_name"],
            "display_name": f"🩺 {name} (Clinical Specialist)",
            "short_name": name,
            "email": c["email"]
        })
    return formatted


def send_chat_message(sender_email: str, receiver_email: str, sender_name: str, sender_role: str, message: str) -> bool:
    if not message.strip():
        return False
    conn = get_db_connection()
    cursor = conn.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    cursor.execute("""
        INSERT INTO chat_messages (sender_email, receiver_email, sender_name, sender_role, message, timestamp)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (sender_email.lower(), receiver_email.lower(), sender_name, sender_role, message.strip(), now))
    conn.commit()
    conn.close()
    return True


def get_conversation(user_email_1: str, user_email_2: str) -> list[dict]:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM chat_messages
        WHERE (lower(sender_email) = lower(?) AND lower(receiver_email) = lower(?))
           OR (lower(sender_email) = lower(?) AND lower(receiver_email) = lower(?))
        ORDER BY id ASC
    """, (user_email_1, user_email_2, user_email_2, user_email_1))
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_chat_patients_for_doctor(doctor_email: str) -> list[dict]:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT DISTINCT u.email, u.full_name
        FROM users u
        WHERE u.email IN (
            SELECT sender_email FROM chat_messages WHERE lower(receiver_email) = lower(?)
            UNION
            SELECT receiver_email FROM chat_messages WHERE lower(sender_email) = lower(?)
            UNION
            SELECT user_email FROM prediction_history WHERE lower(shared_with_doctor_email) = lower(?)
        )
        AND lower(u.role) != 'clinician'
        ORDER BY u.full_name ASC
    """, (doctor_email.lower(), doctor_email.lower(), doctor_email.lower()))
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]


# Auto-initialize database on import
init_db()
