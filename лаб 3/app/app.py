import random
from flask import Flask, flash, redirect, render_template, request, session, make_response, url_for
from faker import Faker
from livereload.server import Server

from flask_login import (
    LoginManager,
    UserMixin,
    login_user,
    login_required,
    logout_user,
    current_user
)

fake = Faker()

app = Flask(__name__)
app.secret_key = 'g2o8!4yvn@e57yw5y7b538^77yvw3984@ut89w35ny'

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
users = {
    'user': {'id': 1, 'username': 'user', 'password': 'qwerty'}
}
class User(UserMixin):
    def __init__(self, id, username):
        self.id = id
        self.username = username

images_ids = ['7d4e9175-95ea-4c5f-8be5-92a6b708bb3c',
              '2d2ab7df-cdbc-48a8-a936-35bba702def5',
              '6e12f3de-d5fd-4ebb-855b-8cbc485278b7',
              'afc2cfe7-5cac-4b80-9b9a-d5c65ef0c728',
              'cab5b7f2-774e-4884-a200-0c0180fa777f']


@login_manager.user_loader
def load_user(user_id):
    for user_data in users.values():
        if str(user_data['id']) == str(user_id):
            return User(user_data['id'], user_data['username'])
    return None


def generate_comments(replies=True):
    comments = []
    for i in range(random.randint(1, 3)):
        comment = { 'author': fake.name(), 'text': fake.text() }
        if replies:
            comment['replies'] = generate_comments(replies=False)
        comments.append(comment)
    return comments


def generate_post(i):
    return {
        'title': 'Заголовок поста',
        'text': fake.paragraph(nb_sentences=100),
        'author': fake.name(),
        'date': fake.date_time_between(start_date='-2y', end_date='now'),
        'image_id': f'{images_ids[i]}.jpg',
        'comments': generate_comments()
    }

posts_list = sorted([generate_post(i) for i in range(5)], key=lambda p: p['date'], reverse=True)


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/posts')
def posts():
    return render_template('posts.html', title='Посты', posts=posts_list)


@app.route('/posts/<int:index>')
def post(index):
    p = posts_list[index]
    return render_template('post.html', title=p['title'], post=p)


@app.route('/about')
def about():
    return render_template('about.html', title='Об авторе')


@app.route('/request-info')
@login_required
def request_info():
    return render_template('request-info.jinja', title='Request Info',
                           method=request.method,
                           path=request.path,
                           query_string=request.query_string.decode('utf-8'),
                           headers=dict(request.headers),
                           cookies=dict(request.cookies),
                           form_data=dict(request.form))


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        remember = request.form.get('remember') == 'on'
        next_page = request.form.get('next') or request.args.get('next')
        if next_page == None:
            next_page ='/'
        user_data = users.get(username)
        if not user_data or user_data['password'] != password:
            flash('Invalid username or password', 'danger')
            return redirect(url_for('login',next=next_page))
        logout_user()
        session.clear()
        user = User(user_data['id'], user_data['username'])
        login_user(user, remember=remember)
        if next_page:
            return redirect(next_page)
        return redirect(url_for('index'))
        
    else:
        next_page = request.args.get('next')
        if next_page == None:
            next_page ='/'
        return render_template('login.jinja', next=next_page)


@app.route('/logout')
@login_required
def logout():
    logout_user()
    session.clear()
    return redirect(url_for('index'))


@app.route('/phone-number', methods=['GET', 'POST'])
def phone_number():
    if request.method == 'POST':
        phone = request.form.get('phone')
        if not phone:
            return render_template('phone-number.jinja', error='Phone number is required', isInvalid=True)
        
        if not isCountOfDigitsCorrect(phone):
            return render_template('phone-number.jinja', error="Недопустимый ввод. Неверное количество цифр.", isInvalid=True)
        if any(not isCharCorrect(char) for char in phone):
            return render_template('phone-number.jinja', error="Недопустимый ввод. В номере телефона встречаются недопустимые символы.", isInvalid=True)
        parsed_phone = parsePhoneNumber(phone)
        if parsed_phone:
            return render_template('phone-number.jinja', phone=parsed_phone, isInvalid=False, isSuccess=True)
        return render_template('phone-number.jinja', error="Invalid phone number", isInvalid=True)
    
    else:
        return render_template('phone-number.jinja')


@app.route('/visits-counter')
def visits_counter():
    if 'visits' not in session:
        session['visits'] = 0
    session['visits'] += 1
    return render_template('visits-counter.jinja', visits=session['visits'])


def isCharCorrect(char):
    return char.isdigit() or char in ['+', '-', '(', ')', ' ','.']


def isCountOfDigitsCorrect(phone):
    count = 0
    for char in phone:
        if char.isdigit():
            count += 1
    return count == 10 or count == 11


def parsePhoneNumber(phone):
    digits = [char for char in phone if char.isdigit()]
    if len(digits) == 10:
        return f"8-{''.join(digits[0:3])}-{''.join(digits[3:6])}-{''.join(digits[6:8])}-{''.join(digits[8:10])}"
    elif len(digits) == 11 and digits[0] == '8':
        return f"8-{''.join(digits[1:4])}-{''.join(digits[4:7])}-{''.join(digits[7:9])}-{''.join(digits[9:11])}"
    elif len(digits) == 11 and digits[0] == '7':
        return f"8-{''.join(digits[1:4])}-{''.join(digits[4:7])}-{''.join(digits[7:9])}-{''.join(digits[9:11])}"
    else:
        return None


if __name__ == '__main__':
    server = Server(app.wsgi_app)
    server.watch('templates/')
    server.watch('static/')
    server.watch('app.py')
    server.serve(port=5000, debug=True)
