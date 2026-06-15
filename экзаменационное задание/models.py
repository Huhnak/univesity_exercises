from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

db = SQLAlchemy()

# ---------- Association table: books <-> genres ----------
book_genres = db.Table(
    'book_genres',
    db.Column('book_id', db.Integer, db.ForeignKey('books.id', ondelete='CASCADE'), primary_key=True),
    db.Column('genre_id', db.Integer, db.ForeignKey('genres.id', ondelete='CASCADE'), primary_key=True),
)


class Role(db.Model):
    __tablename__ = 'roles'
    id   = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)
    description = db.Column(db.Text, nullable=False)

    users = db.relationship('User', back_populates='role', lazy=True)

    def __repr__(self):
        return f'<Role {self.name}>'


class User(db.Model, UserMixin):
    __tablename__ = 'users'
    id            = db.Column(db.Integer, primary_key=True)
    login         = db.Column(db.String(100), nullable=False, unique=True)
    password_hash = db.Column(db.String(256), nullable=False)
    last_name     = db.Column(db.String(100), nullable=False)
    first_name    = db.Column(db.String(100), nullable=False)
    middle_name   = db.Column(db.String(100))
    role_id       = db.Column(db.Integer, db.ForeignKey('roles.id'), nullable=False)

    role    = db.relationship('Role', back_populates='users')
    reviews = db.relationship('Review', back_populates='user', lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    @property
    def full_name(self):
        parts = [self.last_name, self.first_name]
        if self.middle_name:
            parts.append(self.middle_name)
        return ' '.join(parts)

    @property
    def is_admin(self):
        return self.role.name == 'Администратор'

    @property
    def is_moderator(self):
        return self.role.name == 'Модератор'

    @property
    def is_regular_user(self):
        return self.role.name == 'Пользователь'

    def __repr__(self):
        return f'<User {self.login}>'


class Genre(db.Model):
    __tablename__ = 'genres'
    id   = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)

    def __repr__(self):
        return f'<Genre {self.name}>'


class Book(db.Model):
    __tablename__ = 'books'
    id          = db.Column(db.Integer, primary_key=True)
    title       = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    year        = db.Column(db.Integer, nullable=False)
    publisher   = db.Column(db.String(200), nullable=False)
    author      = db.Column(db.String(200), nullable=False)
    pages       = db.Column(db.Integer, nullable=False)

    genres  = db.relationship('Genre', secondary=book_genres, backref=db.backref('books', lazy='dynamic'))
    cover   = db.relationship('Cover', back_populates='book', uselist=False, cascade='all, delete-orphan')
    reviews = db.relationship('Review', back_populates='book', cascade='all, delete-orphan', lazy=True)


    @property
    def avg_rating(self):
        rev = self.reviews
        if not rev:
            return None
        return round(sum(r.rating for r in rev) / len(rev), 1)

    @property
    def review_count(self):
        return len(self.reviews)

    def __repr__(self):
        return f'<Book {self.title}>'


class Cover(db.Model):
    __tablename__ = 'covers'
    id        = db.Column(db.Integer, primary_key=True)
    filename  = db.Column(db.String(200), nullable=False)
    mime_type = db.Column(db.String(100), nullable=False)
    md5_hash  = db.Column(db.String(32), nullable=False)
    book_id   = db.Column(db.Integer, db.ForeignKey('books.id', ondelete='CASCADE'), nullable=False)

    book = db.relationship('Book', back_populates='cover')

    def __repr__(self):
        return f'<Cover {self.filename}>'



class Review(db.Model):
    __tablename__ = 'reviews'
    id         = db.Column(db.Integer, primary_key=True)
    book_id    = db.Column(db.Integer, db.ForeignKey('books.id', ondelete='CASCADE'), nullable=False)
    user_id    = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    rating     = db.Column(db.Integer, nullable=False)
    text       = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.now)

    book   = db.relationship('Book', back_populates='reviews')
    user   = db.relationship('User', back_populates='reviews')

    RATING_LABELS = {
        5: 'Отлично',
        4: 'Хорошо',
        3: 'Удовлетворительно',
        2: 'Неудовлетворительно',
        1: 'Плохо',
        0: 'Ужасно',
    }

    @property
    def rating_label(self):
        return self.RATING_LABELS.get(self.rating, str(self.rating))

    def __repr__(self):
        return f'<Review book={self.book_id} user={self.user_id}>'
