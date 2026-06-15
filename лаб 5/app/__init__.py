import re
from datetime import datetime, timezone
from functools import wraps

from flask import (Flask, render_template, request, redirect,
                   url_for, flash, session)
from models.VisitLog import VisitLog
from models.Role import Role
from models.User import User
from registries.UserRegistry import get_current_user
from utils import login_required, role_required
from visits_journal.visits_journal import bp
from extensions import db


app = Flask(__name__)
app.register_blueprint(bp)

app.secret_key = 'rghjbp8me09gkjojvqi8095ne65eftu4940cw]'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

@app.context_processor
def inject_user():
    return dict(current_user=get_current_user())

ALLOWED_SPECIAL = r'~!?@#$%^&*_\-+()\[\]{}<>/\\|"\'.,;:'


def validate_login(value: str) -> list:
    errors = []
    if not value:
        errors.append('Поле не может быть пустым.')
    elif not re.fullmatch(r'[A-Za-z0-9_.]{5,}', value):
        errors.append('Только латинские буквы и цифры, минимум 6 символов.')
    return errors


def validate_password(value: str) -> list:
    errors = []
    if not value:
        return ['Поле не может быть пустым.']
    if len(value) < 8:
        errors.append('Не менее 8 символов.')
    if len(value) > 128:
        errors.append('Не более 128 символов.')
    if ' ' in value:
        errors.append('Пароль не должен содержать пробелы.')
    if not re.search(r'[A-ZА-ЯЁ]', value):
        errors.append('Хотя бы одна заглавная буква.')
    if not re.search(r'[a-zа-яё]', value):
        errors.append('Хотя бы одна строчная буква.')
    if not re.search(r'[0-9]', value):
        errors.append('Хотя бы одна цифра.')
    allowed = r'^[A-Za-zА-ЯЁа-яё0-9' + ALLOWED_SPECIAL + r']+$'
    if not re.fullmatch(allowed, value):
        errors.append('Пароль содержит недопустимые символы.')
    return errors


@app.before_request
def before_request_func():
    if request.endpoint == 'static':
        return

    user = get_current_user()
    log = VisitLog(
        path=request.path,
        user_id=user.id if user else None
    )
    db.session.add(log)
    db.session.commit()

# ══════════════════════════════════════════════════════════════════════
#  Routes — Authentication
# ══════════════════════════════════════════════════════════════════════

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        login_val    = request.form.get('login', '').strip()
        password_val = request.form.get('password', '')
        user = User.query.filter_by(login=login_val).first()
        if user and user.check_password(password_val):
            session['user_id'] = user.id
            flash('Вы успешно вошли в систему.', 'success')
            return redirect(url_for('index'))
        flash('Неверный логин или пароль.', 'danger')
    return render_template('login.html')


@app.route('/logout')
def logout():
    session.pop('user_id', None)
    flash('Вы вышли из системы.', 'info')
    return redirect(url_for('index'))


# ══════════════════════════════════════════════════════════════════════
#  Routes — Users CRUD
# ══════════════════════════════════════════════════════════════════════

@app.route('/')
def index():
    users = User.query.order_by(User.id).all()
    return render_template('index.html', users=users)


@app.route('/users/<int:user_id>')
def user_view(user_id):
    user = User.query.get(user_id)
    if user is None:
        flash('Пользователь не найден.', 'danger')
        return redirect(url_for('index'))
    return render_template('user_view.html', user=user)


@app.route('/profile')
def profile_view():
    user = get_current_user()
    return user_view(user.id)


@app.route('/users/create', methods=['GET', 'POST'])
@login_required
@role_required(roles=[1,2])
def user_create():
    roles = Role.query.order_by(Role.name).all()
    form_data    = {}
    field_errors = {}

    if request.method == 'POST':
        form_data = {
            'login':       request.form.get('login', '').strip(),
            'password':    request.form.get('password', ''),
            'last_name':   request.form.get('last_name', '').strip(),
            'first_name':  request.form.get('first_name', '').strip(),
            'middle_name': request.form.get('middle_name', '').strip(),
            'role_id':     request.form.get('role_id', ''),
        }
        
        errors = validate_login(form_data['login'])
        if errors:
            field_errors['login'] = errors

        errors = validate_password(form_data['password'])
        if errors:
            field_errors['password'] = errors

        if not form_data['first_name']:
            field_errors['first_name'] = ['Поле не может быть пустым.']
        if not form_data['last_name']:
            field_errors['last_name'] = ['Поле не может быть пустым.']

        if not field_errors:
            if User.query.filter_by(login=form_data['login']).first():
                field_errors['login'] = ['Пользователь с таким логином уже существует.']
            else:
                try:
                    new_user = User(
                        login=form_data['login'],
                        last_name=form_data['last_name'] if form_data['last_name'] else None,
                        first_name=form_data['first_name'],
                        middle_name=form_data['middle_name'] if form_data['middle_name'] else None,
                        role_id=int(form_data['role_id']) if form_data['role_id'] else None,
                    )
                    new_user.set_password(form_data['password'])
                    db.session.add(new_user)
                    db.session.commit()
                    flash('Пользователь успешно создан.', 'success')
                    return redirect(url_for('index'))
                except Exception as e:
                    db.session.rollback()
                    flash(f'Ошибка при сохранении: {e}', 'danger')

        if field_errors:
            flash('Пожалуйста, исправьте ошибки в форме.', 'danger')

    return render_template('user_form.html', mode='create',
                           roles=roles, form_data=form_data,
                           field_errors=field_errors)


@app.route('/users/<int:user_id>/edit', methods=['GET', 'POST'])
@login_required
def user_edit(user_id):
    user = db.session.get(User, user_id)
    if user is None:
        flash('Пользователь не найден.', 'danger')
        return redirect(url_for('index'))
    
    current_user = get_current_user()
    if current_user.role_id not in (1,2) and current_user.id != user_id:
        flash('У вас нет прав для редактирования этого пользователя.', 'danger')
        return redirect(url_for('index'))
    
    roles = Role.query.order_by(Role.name).all()
    field_errors = {}

    if request.method == 'POST':
        form_data = {
            'last_name':   request.form.get('last_name', '').strip(),
            'first_name':  request.form.get('first_name', '').strip(),
            'middle_name': request.form.get('middle_name', '').strip(),
            'role_id':     request.form.get('role_id', ''),
        }

        if not form_data['first_name']:
            field_errors['first_name'] = ['Поле не может быть пустым.']
        if not form_data['last_name']:
            field_errors['last_name'] = ['Поле не может быть пустым.']

        if not field_errors:
            try:
                user.last_name   = form_data['last_name'] if form_data['last_name'] else None
                user.first_name  = form_data['first_name']
                user.middle_name = form_data['middle_name'] if form_data['middle_name'] else None
                user.role_id     = int(form_data['role_id']) if form_data['role_id'] else None
                db.session.commit()
                flash('Данные пользователя успешно обновлены.', 'success')
                return redirect(url_for('index'))
            except Exception as e:
                db.session.rollback()
                flash(f'Ошибка при обновлении: {e}', 'danger')
        else:
            flash('Пожалуйста, исправьте ошибки в форме.', 'danger')
    else:
        form_data = {
            'last_name':   user.last_name if user.last_name else '',
            'first_name':  user.first_name,
            'middle_name': user.middle_name if user.middle_name else '',
            'role_id':     str(user.role_id) if user.role_id else '',
        }

    return render_template('user_form.html', mode='edit', user=user,
                           roles=roles, form_data=form_data,
                           field_errors=field_errors, role_id=user.role_id)


@app.route('/users/<int:user_id>/delete', methods=['POST'])
@login_required
@role_required(roles=[1])
def user_delete(user_id):
    user = db.session.get(User, user_id)
    if user is None:
        flash('Пользователь не найден.', 'danger')
        return redirect(url_for('index'))
    try:
        db.session.delete(user)
        db.session.commit()
        flash('Пользователь успешно удалён.', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Ошибка при удалении: {e}', 'danger')
    return redirect(url_for('index'))


# ══════════════════════════════════════════════════════════════════════
#  Routes — Change password
# ══════════════════════════════════════════════════════════════════════

@app.route('/change-password', methods=['GET', 'POST'])
@login_required
def change_password():
    field_errors = {}

    if request.method == 'POST':
        old_password     = request.form.get('old_password', '')
        new_password     = request.form.get('new_password', '')
        confirm_password = request.form.get('confirm_password', '')

        current_user = get_current_user()

        if not current_user.check_password(old_password):
            field_errors['old_password'] = ['Неверный текущий пароль.']

        pw_errors = validate_password(new_password)
        if pw_errors:
            field_errors['new_password'] = pw_errors

        if new_password and not pw_errors and new_password != confirm_password:
            field_errors['confirm_password'] = ['Пароли не совпадают.']

        if not field_errors:
            try:
                current_user.set_password(new_password)
                db.session.commit()
                flash('Пароль успешно изменён.', 'success')
                return redirect(url_for('index'))
            except Exception as e:
                db.session.rollback()
                flash(f'Ошибка при смене пароля: {e}', 'danger')
        else:
            flash('Пожалуйста, исправьте ошибки в форме.', 'danger')

    return render_template('change_password.html', field_errors=field_errors)


# ══════════════════════════════════════════════════════════════════════
#  DB init & seed data
# ══════════════════════════════════════════════════════════════════════

def seed_data():
    if Role.query.first():
        return

    roles = [
        Role(name='Администратор', description='Полный доступ к системе'),
        Role(name='Редактор',      description='Создание и редактирование записей'),
        Role(name='Пользователь',  description='Базовый уровень доступа'),
    ]
    db.session.add_all(roles)
    db.session.flush()

    test_users = [
        ('admin',   'Admin123!',   'Иванов',   'Иван',    'Иванович',  roles[0]),
        ('editor1', 'Editor123!',  'Петрова',  'Мария',   'Сергеевна', roles[1]),
        ('user01',  'User1234!',   None,       'Алексей', 'Борисович', roles[2]),
        ('guest',   'Guest123!',   'Сидоров',  'Пётр',    None,        None),
    ]

    for login, pw, ln, fn, mn, role in test_users:
        u = User(login=login, last_name=ln, first_name=fn,
                 middle_name=mn, role=role)
        u.set_password(pw)
        db.session.add(u)

    db.session.commit()
    print('OK: База данных инициализирована тестовыми данными.')
    print('INFO: admin / Admin123!  |  editor1 / Editor123!  |  user01 / User1234!')


# ══════════════════════════════════════════════════════════════════════
#  Entry point
# ══════════════════════════════════════════════════════════════════════

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        seed_data()
    app.run(debug=True)
