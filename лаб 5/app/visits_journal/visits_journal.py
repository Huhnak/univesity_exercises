import csv
from io import StringIO

from flask import Blueprint, render_template, request, Response
from sqlalchemy import func

from registries.UserRegistry import get_current_user
from extensions import db
from models.VisitLog import VisitLog
from models.User import User
from utils import login_required, role_required

bp = Blueprint('visits_journal',__name__, template_folder='templates',url_prefix="/visits")

@bp.route("/")
@login_required
def visits_index():
    current_user = get_current_user()

    page = request.args.get("page", 1, type=int)
    per_page = 10

    query = VisitLog.query

    if current_user.role_id != 1:  
        query = query.filter(VisitLog.user_id == current_user.id)

    logs = query.order_by(
        VisitLog.created_at.desc()
    ).paginate(page=page, per_page=per_page)

    return render_template("visits_index.html", logs=logs)


@bp.route("/pages")
@login_required
@role_required(roles=[1])
def pages_report():
    data = db.session.query(
        VisitLog.path,
        func.count(VisitLog.id)
    ).group_by(
        VisitLog.path
    ).order_by(
        func.count(VisitLog.id).desc()
    ).all()

    return render_template("pages_report.html", data=data)


@bp.route("/pages/export")
@login_required
def pages_export():
    data = db.session.query(
        VisitLog.path,
        func.count(VisitLog.id)
    ).group_by(VisitLog.path).all()

    output = StringIO()
    writer = csv.writer(output)

    writer.writerow(["Страница", "Количество посещений"])

    for row in data:
        writer.writerow(row)

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={
            "Content-Disposition": "attachment; filename=pages_report.csv"
        }
    )
    
    
@bp.route("/users")
@login_required
@role_required(roles=[1])
def users_report():
    data = db.session.query(
        User.last_name,
        User.first_name,
        User.middle_name,
        func.count(VisitLog.id)
    ).outerjoin(
        VisitLog, VisitLog.user_id == User.id
    ).group_by(
        User.id
    ).order_by(
        func.count(VisitLog.id).desc()
    ).all()

    return render_template("users_report.html", data=data)