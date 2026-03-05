from flask import Blueprint, render_template, redirect, url_for
from flask_login import login_required, current_user
from gym_app.models import UserRole
from gym_app import dao

trainer_bp = Blueprint(
    "trainer",
    __name__,
    url_prefix="/trainer"
)


@trainer_bp.route("/schedules")
@login_required
def schedules():
    if current_user.role != UserRole.TRAINER:
        return redirect(url_for("index"))

    schedules = dao.get_trainer_schedules(current_user.id)

    return render_template(
    "trainer/schedules_list.html",
    schedules=schedules
)

@trainer_bp.route("/schedule/<int:schedule_id>/progress")
@login_required
def schedule_progress(schedule_id):
    if current_user.role != UserRole.TRAINER:
        return redirect(url_for("index"))

    data = dao.get_schedule_progress(schedule_id)

    return render_template(
        "trainer/schedule_progress.html",
        data=data
    )

