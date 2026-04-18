"""
Run this once to initialise the database and seed test data.
Usage: python init_db.py
"""
import sqlite3
from werkzeug.security import generate_password_hash

DATABASE = 'users.db'

schema = """
CREATE TABLE IF NOT EXISTS roles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    description TEXT
);

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    login TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    last_name TEXT,
    first_name TEXT NOT NULL,
    middle_name TEXT,
    role_id INTEGER REFERENCES roles(id) ON DELETE SET NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS visits (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER REFERENCES users(id) ON DELETE set NULL,
    url TEXT NOT NULL,
    visited_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    number_of_times INTEGER DEFAULT 0
);
"""

seed_roles = [
    ('Администратор', 'Полный доступ к системе'),
    ('Редактор', 'Может создавать и редактировать записи'),
    ('Пользователь', 'Базовый уровень доступа'),
]

# login / password / last / first / middle / role_id
seed_users = [
    ('admin',   'Admin123!',   'Иванов',   'Иван',    'Иванович',   1),
    ('editor1', 'Editor123!',  'Петрова',  'Мария',   'Сергеевна',  2),
    ('user01',  'User1234!',   None,       'Алексей', 'Борисович',  3),
    ('guest',   'Guest123!',   'Сидоров',  'Пётр',    None,         None),
]

conn = sqlite3.connect(DATABASE)
conn.execute("PRAGMA foreign_keys = ON")
conn.executescript(schema)

for name, desc in seed_roles:
    conn.execute('INSERT OR IGNORE INTO roles (name, description) VALUES (?, ?)', (name, desc))

for login, pw, ln, fn, mn, rid in seed_users:
    pw_hash = generate_password_hash(pw)
    conn.execute('''
        INSERT OR IGNORE INTO users (login, password_hash, last_name, first_name, middle_name, role_id)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (login, pw_hash, ln, fn, mn, rid))

conn.commit()
conn.close()

print("Database initialised successfully.")
print()
print("Test accounts:")
print("  admin   / Admin123!   (Администратор)")
print("  editor1 / Editor123!  (Редактор)")
print("  user01  / User1234!   (Пользователь)")
print("  guest   / Guest123!   (no role)")
