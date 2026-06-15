from flask import Blueprint, render_template, request, flash, redirect, url_for
from flask_login import current_user, login_required
from sqlalchemy.exc import IntegrityError
from models import Review, db, Course, Category, User
from tools import CoursesFilter, ImageSaver

bp = Blueprint('courses', __name__, url_prefix='/courses')

COURSE_PARAMS = [
    'author_id', 'name', 'category_id', 'short_desc', 'full_desc'
]


def params():
    return {p: request.form.get(p) or None for p in COURSE_PARAMS}


def search_params():
    return {
        'name': request.args.get('name'),
        'category_ids': [x for x in request.args.getlist('category_ids') if x],
    }


@bp.route('/')
def index():
    courses = CoursesFilter(**search_params()).perform()
    pagination = db.paginate(courses)
    courses = pagination.items
    categories = db.session.execute(db.select(Category)).scalars()
    return render_template('courses/index.html',
                           courses=courses,
                           categories=categories,
                           pagination=pagination,
                           search_params=search_params())


@bp.route('/<int:course_id>/recalculate_rating')
def recalculate_rating(course_id):
    course = db.get_or_404(Course, course_id)
    reviews = db.session.execute(db.select(Review).where(
        Review.course_id == course_id)).scalars().all()
    course.rating_num = len(list(reviews))
    course.rating_sum = sum(r.rating for r in reviews)
    db.session.commit()
    flash('Рейтинг курса был пересчитан', 'success')
    return redirect(url_for('courses.course_reviews', course_id=course_id))


@bp.route('/new')
@login_required
def new():
    course = Course()
    categories = db.session.execute(db.select(Category)).scalars()
    users = db.session.execute(db.select(User)).scalars()
    return render_template('courses/new.html',
                           categories=categories,
                           users=users,
                           course=course)


@bp.route('/create', methods=['POST'])
@login_required
def create():
    f = request.files.get('background_img')
    img = None
    course = Course()
    try:
        if f and f.filename:
            img = ImageSaver(f).save()

        image_id = img.id if img else None
        course = Course(**params(), background_image_id=image_id)
        db.session.add(course)
        db.session.commit()
    except IntegrityError as err:
        flash(
            f'Возникла ошибка при записи данных в БД. Проверьте корректность введённых данных. ({err})', 'danger')
        db.session.rollback()
        categories = db.session.execute(db.select(Category)).scalars()
        users = db.session.execute(db.select(User)).scalars()
        return render_template('courses/new.html',
                               categories=categories,
                               users=users,
                               course=course)

    flash(f'Курс {course.name} был успешно добавлен!', 'success')

    return redirect(url_for('courses.index'))


@bp.route('/<int:course_id>')
def show(course_id):
    user_review = None
    if current_user.is_authenticated:
        user_review = db.session.execute(
            db.select(Review).where(
                Review.course_id == course_id,
                Review.user_id == current_user.id
            )
        ).scalar()
    course = db.get_or_404(Course, course_id)
    reviews = db.session.execute(db.select(Review).where(
        Review.course_id == course_id).order_by(Review.created_at.desc()).limit(5)).scalars()
    return render_template('courses/show.jinja',
                           course=course,
                           reviews=reviews,
                           user_review=user_review,
                           course_id=course_id)


@bp.route('/<int:course_id>/reviews')
def course_reviews(course_id):
    sort = request.args.get('sort', 'new')
    course = db.get_or_404(Course, course_id)
    reviews = db.select(Review).where(Review.course_id == course_id)
    if sort == 'positive':
        reviews = reviews.order_by(
            Review.rating.desc(), Review.created_at.desc())
    elif sort == 'negative':
        reviews = reviews.order_by(
            Review.rating.asc(), Review.created_at.desc())
    else:
        reviews = reviews.order_by(Review.created_at.desc())
    pagination = db.paginate(reviews)
    reviews = pagination.items
    
    user_review = None
    if current_user.is_authenticated:
        user_review = db.session.execute(
            db.select(Review).where(
                Review.course_id == course_id,
                Review.user_id == current_user.id
            )
        ).scalar()
    
    return render_template('courses/course_reviews.jinja',
                           course=course,
                           reviews=reviews,
                           pagination=pagination,
                           sort=sort,
                           user_review=user_review,
                           course_id=course_id)


@bp.route('/<int:course_id>/reviews/create', methods=['POST'])
@login_required
def create_review(course_id):
    course = db.get_or_404(Course, course_id)

    existing = db.session.execute(
        db.select(Review).where(
            Review.course_id == course_id,
            Review.user_id == current_user.id
        )
    ).scalar()

    if existing:
        flash('Вы уже оставили отзыв', 'warning')
        return redirect(url_for('courses.course_reviews', course_id=course_id))

    rating = int(request.form.get('rating', 5))
    text = request.form.get('text')

    review = Review(
        course_id=course_id,
        user_id=current_user.id,
        rating=rating,
        text=text
    )

    db.session.add(review)
    course.rating_sum += rating
    course.rating_num += 1

    db.session.commit()
    flash('Отзыв добавлен', 'success')
    return redirect(url_for('courses.course_reviews', course_id=course_id))


