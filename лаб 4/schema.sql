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

INSERT OR IGNORE INTO roles (name, description) VALUES
    ('Администратор', 'Полный доступ к системе'),
    ('Редактор', 'Может создавать и редактировать записи'),
    ('Пользователь', 'Базовый уровень доступа');

-- Default admin: login=admin, password=Admin123!
INSERT OR IGNORE INTO users (login, password_hash, last_name, first_name, middle_name, role_id)
VALUES (
    'admin',
    'scrypt:32768:8:1$salt$hash',
    'Иванов', 'Иван', 'Иванович',
    1
);
