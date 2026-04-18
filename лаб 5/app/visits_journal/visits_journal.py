from flask import Blueprint, render_template

from registies.UserRegistry import get_current_user
from utils import login_required
# from jinja2 import *

bp = Blueprint('visits_journal',__name__, template_folder='templates')

@bp.route('/visits_journal', methods=['POST', 'GET'])
@login_required
def visits_journal():
    user = get_current_user()
    return render_template("visits_journal.jinja", user=user)