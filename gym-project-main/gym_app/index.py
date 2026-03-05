from datetime import datetime

from flask import render_template, request, redirect, url_for, flash, abort
from flask_login import login_user, logout_user, login_required, current_user

from gym_app import app, dao, login, utils, db
from gym_app.models import (
    PaymentStatus,
    UserRole,
    User,
    WorkoutDetail,
    WorkoutProgress
)

# ===================== CONTEXT PROCESSOR =====================
@app.context_processor
def inject_user_role():
    return dict(UserRole=UserRole)
# ============================================================


# ===================== HOME =====================
@app.route("/")
def index():
    packages = dao.load_packages()
    return render_template('index.html', packages=packages)


# ===================== SUBSCRIBE =====================
@app.route("/subscribe/<int:package_id>")
@login_required
def subscribe(package_id):
    invoice_id = dao.add_subscription(
        user_id=current_user.id,
        package_id=package_id
    )
    return redirect(url_for('payment', invoice_id=invoice_id))


# ===================== AUTH =====================
@app.route("/register", methods=['GET', 'POST'])
def register():
    err_msg = ""
    if request.method == 'POST':
        password = request.form.get('password')
        confirm = request.form.get('confirm')

        if password == confirm:
            try:
                dao.add_user(
                    name=request.form.get('name'),
                    username=request.form.get('username'),
                    password=password,
                    email=request.form.get('email'),
                    phone=request.form.get('phone'),
                    gender=request.form.get('gender'),
                    birth_year=request.form.get('birth_year')
                )

                utils.send_registration_email(
                    request.form.get('email'),
                    request.form.get('name')
                )

                return redirect(url_for('user_login'))
            except Exception as ex:
                err_msg = f"Lỗi hệ thống: {ex}"
        else:
            err_msg = "Mật khẩu không khớp!"

    return render_template('register.html', err_msg=err_msg)


@app.route("/login", methods=['GET', 'POST'])
def user_login():
    err_msg = ""
    if request.method == 'POST':
        user = dao.auth_user(
            username=request.form.get('username'),
            password=request.form.get('password')
        )

        if user:
            login_user(user)

            if user.role == UserRole.ADMIN:
                return redirect('/admin')
            elif user.role == UserRole.TRAINER:
                return redirect(url_for('trainer_index'))

            return redirect(url_for('index'))

        err_msg = "Sai tên đăng nhập hoặc mật khẩu!"

    return render_template('login.html', err_msg=err_msg)


@app.route('/logout')
def user_logout():
    logout_user()
    return redirect(url_for('user_login'))


@login.user_loader
def load_user(user_id):
    return dao.get_user_by_id(user_id)


# ===================== USER =====================
@app.route("/my-schedules")
@login_required
def my_schedules():
    schedules = dao.get_user_schedules(current_user.id)
    return render_template('user/my_schedules.html', schedules=schedules)


@app.route('/workout-detail/<int:detail_id>')
@login_required
def workout_detail(detail_id):
    detail = WorkoutDetail.query.get_or_404(detail_id)

    # chỉ cho xem bài của chính mình
    if detail.schedule.member.user_id != current_user.id:
        abort(403)

    progress = WorkoutProgress.query.filter_by(
        detail_id=detail_id,
        member_id=current_user.member_profile.user_id
    ).first()

    return render_template(
        'user/workout_detail.html',
        detail=detail,
        progress=progress
    )

from gym_app.models import Invoice, PaymentStatus, SubscriptionStatus

@app.route('/payment/<int:invoice_id>', methods=['GET', 'POST'])
@login_required
def payment(invoice_id):
    invoice = Invoice.query.get_or_404(invoice_id)

    # chỉ cho phép chủ hóa đơn truy cập
    if invoice.subscription.member.user_id != current_user.id:
        abort(403)

    subscription = invoice.subscription
    package = subscription.package

    # ====== FIX để KHỚP payment.html (KHÔNG sửa HTML) ======
    # gắn duration_month vào subscription (runtime attribute)
    subscription.duration_month = package.duration_month
    # =======================================================

    if request.method == 'POST' and invoice.status == PaymentStatus.UNPAID:
        invoice.status = PaymentStatus.PAID
        subscription.status = SubscriptionStatus.ACTIVE
        db.session.commit()

        flash("Thanh toán thành công!", "success")

        return redirect(url_for('index'))

    return render_template(
        'payment.html',
        invoice=invoice
    )

@app.route('/my-subscriptions')
@login_required
def my_subscriptions():
    subscriptions = dao.get_user_subscriptions(current_user.id)
    return render_template(
        'my_subscriptions.html',
        subscriptions=subscriptions
    )



@app.route('/workout-start/<int:detail_id>', methods=['POST'])
@login_required
def workout_start(detail_id):
    progress = WorkoutProgress.query.filter_by(
        detail_id=detail_id,
        member_id=current_user.member_profile.user_id
    ).first()

    if not progress:
        progress = WorkoutProgress(
            detail_id=detail_id,
            member_id=current_user.member_profile.user_id,
            started_at=datetime.now()
        )
        db.session.add(progress)
        db.session.commit()

    return redirect(url_for('workout_detail', detail_id=detail_id))


@app.route('/workout-complete/<int:detail_id>', methods=['POST'])
@login_required
def workout_complete(detail_id):
    progress = WorkoutProgress.query.filter_by(
        detail_id=detail_id,
        member_id=current_user.member_profile.user_id
    ).first_or_404()

    progress.is_completed = True
    progress.completed_at = datetime.now()

    db.session.commit()
    return redirect(url_for('my_schedules'))


# ===================== TRAINER =====================
@app.route("/trainer")
@login_required
def trainer_index():
    if current_user.role != UserRole.TRAINER:
        return redirect(url_for('index'))

    members = dao.get_members()
    return render_template('trainer/index.html', members=members)


@app.route("/trainer/schedule/<int:member_id>", methods=['GET', 'POST'])
@login_required
def create_schedule(member_id):
    if current_user.role != UserRole.TRAINER:
        return redirect(url_for('index'))

    member = dao.get_member_by_id(member_id)
    exercises = dao.get_exercises()

    if request.method == 'POST':
        details = []

        for ex_id, sets, reps in zip(
            request.form.getlist('exercise_id'),
            request.form.getlist('sets'),
            request.form.getlist('reps')
        ):
            if ex_id and sets and reps:
                details.append({
                    'exercise_id': int(ex_id),
                    'sets': int(sets),
                    'reps': int(reps)
                })

        if not details:
            flash("Vui lòng nhập ít nhất 1 bài tập!", "danger")
            return redirect(request.referrer)

        dao.add_schedule(
            trainer_id=current_user.id,
            member_id=member_id,
            day=request.form.get('day_of_week'),
            session_date=request.form.get('session_date'),
            notes=request.form.get('notes'),
            details_list=details
        )

        flash("Lưu lịch tập thành công!", "success")
        return redirect(url_for('trainer_index'))

    return render_template(
        'trainer/schedule.html',
        member=member,
        exercises=exercises,
        max_rows=app.config['MAX_EXERCISE_ROWS']
    )

# ===================== ADMIN =====================
@app.route("/admin/stats")
@login_required
def admin_stats():
    if current_user.role != UserRole.ADMIN:
        return redirect(url_for('index'))

    active_count = dao.count_active_members()
    total_users = User.query.count()

    year = datetime.now().year

    revenue_data = dao.stats_revenue_by_month(year)
    member_data = dao.stats_member_by_month(year)

    return render_template(
        'admin/stats.html',
        active_count=active_count,
        total_users=total_users,
        rev_labels=[f"Tháng {int(m)}" for m, _ in revenue_data],
        rev_values=[v for _, v in revenue_data],
        mem_labels=[f"Tháng {int(m)}" for m, _ in member_data],
        mem_values=[v for _, v in member_data],
        year=year
    )


if __name__ == '__main__':
    import gym_app.admin
    app.run(debug=True)
