from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from extensions import db


class User(db.Model):
    __tablename__ = 'users'

    id            = db.Column(db.Integer, primary_key=True)
    login         = db.Column(db.String(64), nullable=False, unique=True)
    password_hash = db.Column(db.String(255), nullable=False)
    last_name     = db.Column(db.String(64))
    first_name    = db.Column(db.String(64), nullable=False)
    middle_name   = db.Column(db.String(64))
    role_id       = db.Column(db.Integer,
                                  db.ForeignKey('roles.id', ondelete='SET NULL'),
                                  nullable=True)
    created_at    = db.Column(db.DateTime,
                                  default=lambda: datetime.now(datetime.timezone.utc),
                                  nullable=False)

    def set_password(self, password: str):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    @property
    def full_name(self) -> str:
        parts = [p for p in (self.last_name, self.first_name, self.middle_name) if p]
        return ' '.join(parts) or self.login

    def __repr__(self):
        return f'<User {self.id}: {self.login}>'