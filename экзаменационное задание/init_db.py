"""
Run once to create tables and populate reference data.
    python init_db.py
"""
from app import app, db
from models import Role, User, Genre
from werkzeug.security import generate_password_hash


def init():
    with app.app_context():
        db.drop_all()
        db.create_all()

        # ── Roles ──────────────────────────────────────────────────────────
        roles = [
            Role(name='Администратор',
                 description='Суперпользователь, имеет полный доступ к системе, в том числе к созданию и удалению книг'),
            Role(name='Модератор',
                 description='Может редактировать данные книг и производить модерацию рецензий'),
            Role(name='Пользователь',
                 description='Может оставлять рецензии'),
        ]
        db.session.add_all(roles)
        db.session.flush()

        role_map = {r.name: r for r in roles}

        # ── Genres ────────────────────────────────────────────────────────
        genre_names = [
            'Фантастика', 'Фэнтези', 'Детектив', 'Роман', 'Приключения',
            'Ужасы', 'Биография', 'История', 'Наука', 'Поэзия',
        ]
        genres = [Genre(name=g) for g in genre_names]
        db.session.add_all(genres)

        # ── Users ─────────────────────────────────────────────────────────
        users = [
            User(login='admin',
                 password_hash=generate_password_hash('admin'),
                 last_name='Иванов', first_name='Иван', middle_name='Иванович',
                 role=role_map['Администратор']),
            User(login='moder',
                 password_hash=generate_password_hash('moder'),
                 last_name='Петрова', first_name='Мария', middle_name='Сергеевна',
                 role=role_map['Модератор']),
            User(login='user1',
                 password_hash=generate_password_hash('user1'),
                 last_name='Сидоров', first_name='Алексей',
                 role=role_map['Пользователь']),
        ]
        db.session.add_all(users)

        db.session.commit()
        print('✅  База данных инициализирована.')
        print('Учётные записи:')
        print('  admin / admin  → Администратор')
        print('  moder / moder  → Модератор')
        print('  user1 / user1  → Пользователь')


if __name__ == '__main__':
    init()
