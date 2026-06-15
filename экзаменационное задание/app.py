import os
import hashlib
from functools import wraps

import bleach
import markdown
from flask import (Flask, abort, flash, redirect, render_template,
                   request, send_from_directory, url_for)
from flask_login import (LoginManager, current_user, login_required,
                          login_user, logout_user)
from sqlalchemy import event
from sqlalchemy.engine import Engine
import sqlite3

from models import (Book, Cover, Genre, Review, Role, User,
                    db, book_genres)

# ─────────────────────────────── App setup ────────────────────────────────────
app = Flask(__name__)
app.config['SECRET_KEY'] = 'change-me-in-production-xyz123'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///library.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['COVERS_FOLDER'] = os.path.join(app.root_path, 'static', 'covers')
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16 MB
app.config['PER_PAGE'] = 10

db.init_app(app)

login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Для выполнения данного действия необходимо пройти процедуру аутентификации'
login_manager.login_message_category = 'warning'

# Enable FK support AND register unicode_lower() for case-insensitive Cyrillic search
@event.listens_for(Engine, 'connect')
def set_sqlite_pragma(dbapi_connection, connection_record):
    if isinstance(dbapi_connection, sqlite3.Connection):
        dbapi_connection.create_function(
            'unicode_lower', 1,
            lambda x: x.lower() if isinstance(x, str) else x,
        )
        cursor = dbapi_connection.cursor()
        cursor.execute('PRAGMA foreign_keys=ON')
        cursor.close()

os.makedirs(app.config['COVERS_FOLDER'], exist_ok=True)


# ─────────────────────────────── Auth helpers ─────────────────────────────────
@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated:
            flash('Для выполнения данного действия необходимо пройти процедуру аутентификации', 'warning')
            return redirect(url_for('login', next=request.url))
        if not current_user.is_admin:
            flash('У вас недостаточно прав для выполнения данного действия', 'danger')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated


def moderator_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated:
            flash('Для выполнения данного действия необходимо пройти процедуру аутентификации', 'warning')
            return redirect(url_for('login', next=request.url))
        if not (current_user.is_admin or current_user.is_moderator):
            flash('У вас недостаточно прав для выполнения данного действия', 'danger')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated


# ─────────────────────────────── Jinja filters ────────────────────────────────
@app.template_filter('md2html')
def md2html(text):
    """Convert stored markdown text to safe HTML."""
    raw_html = markdown.markdown(text, extensions=['fenced_code', 'tables'])
    allowed_tags = [
        'p', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6',
        'strong', 'em', 'ul', 'ol', 'li',
        'a', 'blockquote', 'code', 'pre', 'br', 'hr', 'table',
        'thead', 'tbody', 'tr', 'th', 'td',
    ]
    allowed_attrs = {'a': ['href', 'title']}
    return bleach.clean(raw_html, tags=allowed_tags, attributes=allowed_attrs)


# ─────────────────────────────── Cover helpers ────────────────────────────────
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def calc_md5(data: bytes) -> str:
    return hashlib.md5(data).hexdigest()


def save_cover(file, book_id) -> Cover:
    """Save uploaded cover file. Deduplicates by MD5 hash."""
    data = file.read()
    md5 = calc_md5(data)
    mime = file.mimetype

    existing = Cover.query.filter_by(md5_hash=md5).first()
    if existing:
        # Same image already on disk – reuse filename, no new file write
        cover = Cover(filename=existing.filename, mime_type=mime,
                      md5_hash=md5, book_id=book_id)
        db.session.add(cover)
        return cover

    # Commit a placeholder to get the ID, then name the file after it
    cover = Cover(filename='__pending__', mime_type=mime, md5_hash=md5, book_id=book_id)
    db.session.add(cover)
    db.session.flush()  # assigns cover.id without a full commit

    ext = file.filename.rsplit('.', 1)[1].lower() if '.' in file.filename else 'jpg'
    filename = f'{cover.id}.{ext}'
    cover.filename = filename

    file_path = os.path.join(app.config['COVERS_FOLDER'], filename)
    with open(file_path, 'wb') as f:
        f.write(data)

    return cover


def delete_cover_file(cover: Cover):
    """Delete physical file only if no other Cover record references it."""
    others = Cover.query.filter_by(filename=cover.filename).filter(Cover.id != cover.id).count()
    if others == 0:
        filepath = os.path.join(app.config['COVERS_FOLDER'], cover.filename)
        if os.path.exists(filepath):
            os.remove(filepath)


def sanitize(text: str) -> str:
    """Strip all HTML tags from user input (keeps plain text + markdown syntax)."""
    return bleach.clean(text, tags=[], strip=True)


# ─────────────────────────────── Auth routes ──────────────────────────────────
@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))

    if request.method == 'POST':
        login_val = request.form.get('login', '').strip()
        password  = request.form.get('password', '')
        remember  = bool(request.form.get('remember'))

        user = User.query.filter_by(login=login_val).first()
        if user and user.check_password(password):
            login_user(user, remember=remember)
            next_page = request.args.get('next') or url_for('index')
            return redirect(next_page)

        flash('Невозможно аутентифицироваться с указанными логином и паролем', 'danger')

    return render_template('auth/login.html')


@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))


# ─────────────────────────────── Main page + search ───────────────────────────
@app.route('/')
def index():
    page = request.args.get('page', 1, type=int)

    # ── collect search params from query string ────────────────────────────────
    q_title      = request.args.get('title', '').strip()
    q_author     = request.args.get('author', '').strip()
    q_genres     = request.args.getlist('genres', type=int)   # list of genre ids
    q_years      = request.args.getlist('years',  type=int)   # list of years
    q_pages_from = request.args.get('pages_from', '').strip()
    q_pages_to   = request.args.get('pages_to',   '').strip()

    # ── build query ────────────────────────────────────────────────────────────
    query = Book.query

    if q_title:
        # Use registered unicode_lower() SQLite function for Cyrillic case-insensitive search
        query = query.filter(
            db.func.unicode_lower(Book.title).contains(q_title.lower())
        )

    if q_author:
        query = query.filter(
            db.func.unicode_lower(Book.author).contains(q_author.lower())
        )

    if q_genres:
        query = query.filter(Book.genres.any(Genre.id.in_(q_genres)))

    if q_years:
        query = query.filter(Book.year.in_(q_years))

    if q_pages_from:
        try:
            query = query.filter(Book.pages >= int(q_pages_from))
        except ValueError:
            pass

    if q_pages_to:
        try:
            query = query.filter(Book.pages <= int(q_pages_to))
        except ValueError:
            pass

    books = (query
             .order_by(Book.year.desc(), Book.id.desc())
             .paginate(page=page, per_page=app.config['PER_PAGE'], error_out=False))

    # ── data for form dropdowns ────────────────────────────────────────────────
    all_genres = Genre.query.order_by(Genre.name).all()
    # Years available in the DB – from all books (not filtered)
    all_years  = sorted(
        [row[0] for row in db.session.query(Book.year).distinct().all()],
        reverse=True,
    )

    # ── pack current filters for easy re-use in template ──────────────────────
    filters = dict(
        title=q_title, author=q_author,
        genres=q_genres, years=q_years,
        pages_from=q_pages_from, pages_to=q_pages_to,
    )
    # True when any filter is active (for "reset" button visibility)
    has_filters = any([q_title, q_author, q_genres, q_years, q_pages_from, q_pages_to])

    return render_template(
        'index.html',
        books=books,
        all_genres=all_genres,
        all_years=all_years,
        filters=filters,
        has_filters=has_filters,
    )


@app.route('/covers/<filename>')
def cover_file(filename):
    return send_from_directory(app.config['COVERS_FOLDER'], filename)


# ─────────────────────────────── Book routes ──────────────────────────────────
@app.route('/book/<int:book_id>')
def book_view(book_id):
    book        = db.get_or_404(Book, book_id)
    all_genres  = Genre.query.order_by(Genre.name).all()
    user_review = None
    if current_user.is_authenticated:
        user_review = Review.query.filter_by(book_id=book_id, user_id=current_user.id).first()
    return render_template('book/view.html', book=book, user_review=user_review)


@app.route('/book/new', methods=['GET', 'POST'])
@admin_required
def book_new():
    genres = Genre.query.order_by(Genre.name).all()

    if request.method == 'POST':
        title       = request.form.get('title', '').strip()
        description = sanitize(request.form.get('description', ''))
        year        = request.form.get('year', type=int)
        publisher   = request.form.get('publisher', '').strip()
        author      = request.form.get('author', '').strip()
        pages       = request.form.get('pages', type=int)
        genre_ids   = request.form.getlist('genres', type=int)
        cover_file  = request.files.get('cover')

        errors = []
        if not title:        errors.append('Название обязательно')
        if not description:  errors.append('Описание обязательно')
        if not year:         errors.append('Год обязателен')
        if not publisher:    errors.append('Издательство обязательно')
        if not author:       errors.append('Автор обязателен')
        if not pages:        errors.append('Объём обязателен')
        if not genre_ids:    errors.append('Выберите хотя бы один жанр')
        if not cover_file or not cover_file.filename:
            errors.append('Обложка обязательна')
        elif not allowed_file(cover_file.filename):
            errors.append('Недопустимый формат файла обложки')

        if errors:
            for e in errors:
                flash(e, 'danger')
            return render_template('book/form.html', genres=genres, is_edit=False,
                                   form_data=request.form, selected_genres=genre_ids)

        try:
            book = Book(title=title, description=description, year=year,
                        publisher=publisher, author=author, pages=pages)
            db.session.add(book)
            db.session.flush()

            book.genres = Genre.query.filter(Genre.id.in_(genre_ids)).all()
            save_cover(cover_file, book.id)
            db.session.commit()
            flash(f'Книга «{book.title}» успешно добавлена', 'success')
            return redirect(url_for('book_view', book_id=book.id))
        except Exception as e:
            db.session.rollback()
            flash('При сохранении данных возникла ошибка. Проверьте корректность введённых данных.', 'danger')
            return render_template('book/form.html', genres=genres, is_edit=False,
                                   form_data=request.form, selected_genres=genre_ids)

    return render_template('book/form.html', genres=genres, is_edit=False,
                           form_data={}, selected_genres=[])


@app.route('/book/<int:book_id>/edit', methods=['GET', 'POST'])
@moderator_required
def book_edit(book_id):
    book   = db.get_or_404(Book, book_id)
    genres = Genre.query.order_by(Genre.name).all()

    if request.method == 'POST':
        title       = request.form.get('title', '').strip()
        description = sanitize(request.form.get('description', ''))
        year        = request.form.get('year', type=int)
        publisher   = request.form.get('publisher', '').strip()
        author      = request.form.get('author', '').strip()
        pages       = request.form.get('pages', type=int)
        genre_ids   = request.form.getlist('genres', type=int)

        errors = []
        if not title:       errors.append('Название обязательно')
        if not description: errors.append('Описание обязательно')
        if not year:        errors.append('Год обязателен')
        if not publisher:   errors.append('Издательство обязательно')
        if not author:      errors.append('Автор обязателен')
        if not pages:       errors.append('Объём обязателен')
        if not genre_ids:   errors.append('Выберите хотя бы один жанр')

        if errors:
            for e in errors:
                flash(e, 'danger')
            return render_template('book/form.html', genres=genres, is_edit=True,
                                   book=book, form_data=request.form, selected_genres=genre_ids)

        try:
            book.title       = title
            book.description = description
            book.year        = year
            book.publisher   = publisher
            book.author      = author
            book.pages       = pages
            book.genres      = Genre.query.filter(Genre.id.in_(genre_ids)).all()
            db.session.commit()
            flash(f'Книга «{book.title}» успешно обновлена', 'success')
            return redirect(url_for('book_view', book_id=book.id))
        except Exception:
            db.session.rollback()
            flash('При сохранении данных возникла ошибка. Проверьте корректность введённых данных.', 'danger')
            return render_template('book/form.html', genres=genres, is_edit=True,
                                   book=book, form_data=request.form, selected_genres=genre_ids)

    return render_template('book/form.html', genres=genres, is_edit=True,
                           book=book, form_data={}, selected_genres=[g.id for g in book.genres])


@app.route('/book/<int:book_id>/delete', methods=['POST'])
@admin_required
def book_delete(book_id):
    book = db.get_or_404(Book, book_id)
    title = book.title
    try:
        if book.cover:
            delete_cover_file(book.cover)
        db.session.delete(book)
        db.session.commit()
        flash(f'Книга «{title}» успешно удалена', 'success')
    except Exception:
        db.session.rollback()
        flash('Ошибка при удалении книги', 'danger')
    return redirect(url_for('index'))


# ─────────────────────────────── Review routes ────────────────────────────────
@app.route('/book/<int:book_id>/review/new', methods=['GET', 'POST'])
@login_required
def review_new(book_id):
    book = db.get_or_404(Book, book_id)

    # Check if user already has a review
    existing = Review.query.filter_by(book_id=book_id, user_id=current_user.id).first()
    if existing:
        flash('Вы уже оставляли рецензию на эту книгу', 'info')
        return redirect(url_for('book_view', book_id=book_id))

    if request.method == 'POST':
        rating = request.form.get('rating', type=int)
        text   = sanitize(request.form.get('text', ''))

        if rating is None or rating not in range(0, 6):
            flash('Выберите корректную оценку', 'danger')
            return render_template('review/form.html', book=book,
                                   form_data=request.form)
        if not text.strip():
            flash('Текст рецензии обязателен', 'danger')
            return render_template('review/form.html', book=book,
                                   form_data=request.form)

        try:
            review = Review(book_id=book_id, user_id=current_user.id,
                            rating=rating, text=text)
            db.session.add(review)
            db.session.commit()
            return redirect(url_for('book_view', book_id=book_id))
        except Exception:
            db.session.rollback()
            flash('Ошибка при сохранении рецензии', 'danger')

    return render_template('review/form.html', book=book, form_data={})


# ─────────────────────────────── Entry point ──────────────────────────────────
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
