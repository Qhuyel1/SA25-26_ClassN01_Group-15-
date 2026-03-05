from gym_app.models import User, Member, GymPackage, UserRole, Subscription, Invoice, SubscriptionStatus, PaymentStatus, \
    Exercise, WorkoutSchedule, WorkoutDetail, Gender
from gym_app import db
from datetime import datetime
import hashlib
from dateutil.relativedelta import relativedelta
from sqlalchemy import func


def load_packages(kw=None):
    query = GymPackage.query
    if kw:
        query = query.filter(GymPackage.name.contains(kw))
    return query.all()


def get_user_by_id(user_id):
    return User.query.get(user_id)


def auth_user(username, password):
    password = hashlib.md5(password.strip().encode('utf-8')).hexdigest()
    return User.query.filter(
        User.username == username.strip(),
        User.password == password
    ).first()


def add_user(name, username, password, email=None, phone=None, gender=None, birth_year=None):
    password = hashlib.md5(password.strip().encode('utf-8')).hexdigest()

    u = User(
        full_name=name,
        username=username,
        password=password,
        email=email,
        phone=phone,
        role=UserRole.MEMBER
    )
    db.session.add(u)
    db.session.commit()

    gender_enum = Gender.MALE
    if gender == 'FEMALE':
        gender_enum = Gender.FEMALE
    elif gender == 'OTHER':
        gender_enum = Gender.OTHER

    m = Member(
        user_id=u.id,
        gender=gender_enum,
        birth_year=birth_year
    )
    db.session.add(m)
    db.session.commit()

    return u


def add_subscription(user_id, package_id):
    package = GymPackage.query.get(package_id)
    if not package:
        return None

    start_date = datetime.now()
    end_date = start_date + relativedelta(months=package.duration_month)

    sub = Subscription(
        member_id=user_id,
        package_id=package_id,
        start_date=start_date,
        end_date=end_date,
        status=SubscriptionStatus.PENDING
    )
    db.session.add(sub)
    db.session.commit()

    inv = Invoice(
        subscription_id=sub.id,
        amount=package.price,
        status=PaymentStatus.UNPAID
    )
    db.session.add(inv)
    db.session.commit()

    return inv.id


def get_invoice_by_id(invoice_id):
    return Invoice.query.get(invoice_id)


def pay_invoice(invoice_id):
    invoice = Invoice.query.get(invoice_id)
    if invoice:
        invoice.status = PaymentStatus.PAID
        invoice.subscription.status = SubscriptionStatus.ACTIVE
        db.session.commit()
        return True
    return False


# ===================== MEMBER / TRAINER =====================

def get_members(kw=None):
    query = Member.query.join(User).filter(User.role == UserRole.MEMBER)
    if kw:
        query = query.filter(User.full_name.contains(kw))
    return query.all()


def get_member_by_id(member_id):
    return Member.query.get(member_id)


def get_member_by_user_id(user_id):
    return Member.query.filter(Member.user_id == user_id).first()


def get_exercises():
    return Exercise.query.all()


def add_schedule(trainer_id, member_id, day, session_date, notes, details_list):
    schedule = WorkoutSchedule(
        trainer_id=trainer_id,
        member_id=member_id,
        day_of_week=day,
        session_date=session_date,
        notes=notes
    )
    db.session.add(schedule)
    db.session.commit()

    for d in details_list:
        detail = WorkoutDetail(
            schedule_id=schedule.id,
            exercise_id=d['exercise_id'],
            sets=d['sets'],
            reps=d['reps']
        )
        db.session.add(detail)

    db.session.commit()
    return True


def get_trainer_schedules(trainer_id):
    return WorkoutSchedule.query \
        .filter(WorkoutSchedule.trainer_id == trainer_id) \
        .order_by(WorkoutSchedule.session_date.desc()) \
        .all()


# ===================== USER VIEW SCHEDULE =====================

def get_user_schedules(user_id):
    member = Member.query.filter_by(user_id=user_id).first()

    if not member:
        return []

    return WorkoutSchedule.query \
        .filter(WorkoutSchedule.member_id == member.user_id) \
        .order_by(WorkoutSchedule.session_date.desc()) \
        .all()



# ===================== STATS =====================

def count_active_members():
    return Subscription.query.filter(
        Subscription.status == SubscriptionStatus.ACTIVE,
        Subscription.end_date >= datetime.now()
    ).count()


def stats_revenue_by_month(year=datetime.now().year):
    return db.session.query(
        func.extract('month', Invoice.created_date),
        func.sum(Invoice.amount)
    ).filter(
        func.extract('year', Invoice.created_date) == year,
        Invoice.status == PaymentStatus.PAID
    ).group_by(
        func.extract('month', Invoice.created_date)
    ).order_by(
        func.extract('month', Invoice.created_date)
    ).all()


def stats_member_by_month(year=datetime.now().year):
    return db.session.query(
        func.extract('month', Member.join_date),
        func.count(Member.user_id)
    ).filter(
        func.extract('year', Member.join_date) == year
    ).group_by(
        func.extract('month', Member.join_date)
    ).order_by(
        func.extract('month', Member.join_date)
    ).all()


def get_user_subscriptions(user_id):
    return Subscription.query.filter(
        Subscription.member_id == user_id
    ).order_by(
        Subscription.start_date.desc()
    ).all()

from gym_app.models import WorkoutSchedule, WorkoutDetail, WorkoutProgress

def get_schedule_progress(schedule_id):
    return (
        db.session.query(WorkoutDetail, WorkoutProgress)
        .outerjoin(
            WorkoutProgress,
            WorkoutProgress.detail_id == WorkoutDetail.id
        )
        .filter(WorkoutDetail.schedule_id == schedule_id)
        .all()
    )

