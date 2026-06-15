from flask import session
from models.User import User
from extensions import db

def get_current_user():
    if 'user_id' in session:
        return db.session.get(User, session['user_id'])
    return None
