
from functools import wraps

from flask import flash, redirect, session, url_for

from registries.UserRegistry import get_current_user


def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if get_current_user() is None:
            flash('Для доступа к этой странице необходимо войти.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated


def role_required(roles:list[int]=None):
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            if get_current_user() is None:
                flash('Для доступа к этой странице необходимо войти.', 'warning')
                return redirect(url_for('login'))
            elif roles and get_current_user().role_id not in roles:
                flash('У вас нет прав для доступа к этой странице.', 'warning')
                return redirect(url_for('index'))
            return f(*args, **kwargs)
        return wrapper
    return decorator




