from sqlalchemy import Column, Integer, String, Boolean, Float, Date, Enum, ForeignKey, DateTime, Text
from sqlalchemy.orm import relationship, backref
from gym_app import db, app
from flask_login import UserMixin
from datetime import datetime
import enum

class UserRole(enum.Enum):
    ADMIN = 'ADMIN'
    RECEPTIONIST = 'RECEPTIONIST'
    TRAINER = 'TRAINER'
    MEMBER = 'MEMBER'


class SubscriptionStatus(enum.Enum):
    PENDING = 'PENDING'
    ACTIVE = 'ACTIVE'
    EXPIRED = 'EXPIRED'
    CANCELLED = 'CANCELLED'
    SUSPENDED = 'SUSPENDED'


class PaymentStatus(enum.Enum):
    UNPAID = 'UNPAID'
    PAID = 'PAID'
    CANCELLED = 'CANCELLED'


class Gender(enum.Enum):
    MALE = 'MALE'
    FEMALE = 'FEMALE'
    OTHER = 'OTHER'

class User(db.Model, UserMixin):
    __tablename__ = 'User'

    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(50), nullable=False, unique=True)
    password = Column(String(255), nullable=False)
    full_name = Column(String(100), nullable=False)
    email = Column(String(100))
    phone = Column(String(15))
    role = Column(Enum(UserRole), default=UserRole.MEMBER)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.now())

    def __str__(self):
        return self.full_name

class Member(db.Model):
    __tablename__ = 'Member'
    user_id = Column(Integer, ForeignKey('User.id'), primary_key=True)

    gender = Column(Enum(Gender))
    birth_year = Column(Integer)
    join_date = Column(Date, default=datetime.now())

    user = relationship("User", backref=backref("member_profile", uselist=False))


class Trainer(db.Model):
    __tablename__ = 'Trainer'

    user_id = Column(Integer, ForeignKey('User.id'), primary_key=True)

    specialization = Column(String(100)) 
    experience_years = Column(Integer, default=0)

    user = relationship("User", backref=backref("trainer_profile", uselist=False))

class GymPackage(db.Model):
    __tablename__ = 'GymPackage'

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    duration_month = Column(Integer, nullable=False)
    price = Column(Float, nullable=False)
    description = Column(String(255))

    subscriptions = relationship('Subscription', backref='package', lazy=True)

    def __str__(self):
        return self.name


class Subscription(db.Model):
    __tablename__ = 'Subscription'

    id = Column(Integer, primary_key=True, autoincrement=True)

    member_id = Column(Integer, ForeignKey('Member.user_id'), nullable=False)
    package_id = Column(Integer, ForeignKey('GymPackage.id'), nullable=False)

    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    status = Column(Enum(SubscriptionStatus), default=SubscriptionStatus.PENDING)

    member = relationship('Member', backref='subscriptions')

    invoice = relationship('Invoice', backref='subscription', uselist=False)

class Invoice(db.Model):
    __tablename__ = 'Invoice'

    id = Column(Integer, primary_key=True, autoincrement=True)

    subscription_id = Column(Integer, ForeignKey('Subscription.id'), unique=True, nullable=False)

    created_date = Column(DateTime, default=datetime.now())
    amount = Column(Float, nullable=False)
    status = Column(Enum(PaymentStatus), default=PaymentStatus.UNPAID)

class Exercise(db.Model):
    __tablename__ = 'Exercise'

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    description = Column(Text)
    category = Column(String(50))
    image = Column(String(255))  # tên file ảnh

    def __str__(self):
        return self.name


    def __str__(self):
        return self.name

class WorkoutSchedule(db.Model):
    __tablename__ = 'WorkoutSchedule'

    id = Column(Integer, primary_key=True, autoincrement=True)

    trainer_id = Column(Integer, ForeignKey('Trainer.user_id'), nullable=False)
    member_id = Column(Integer, ForeignKey('Member.user_id'), nullable=False)

    day_of_week = Column(String(20), nullable=False)
    session_date = Column(Date)
    notes = Column(Text)

    trainer = relationship('Trainer', backref='created_schedules')
    member = relationship('Member', backref='my_schedules')

    details = relationship('WorkoutDetail', backref='schedule', lazy=True)

class WorkoutDetail(db.Model):
    __tablename__ = 'WorkoutDetail'

    id = Column(Integer, primary_key=True, autoincrement=True)

    schedule_id = Column(Integer, ForeignKey('WorkoutSchedule.id'), nullable=False)
    exercise_id = Column(Integer, ForeignKey('Exercise.id'), nullable=False)

    sets = Column(Integer, default=3)
    reps = Column(Integer, default=12)  

    exercise = relationship('Exercise')


class Regulation(db.Model):
    __tablename__ = 'Regulation'

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False, unique=True)
    value = Column(Integer, nullable=False) 
    description = Column(String(255))

    def __str__(self):
        return f"{self.name}: {self.value}"

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        print("Đã tạo đầy đủ bảng CSDL Gym!")

class WorkoutProgress(db.Model):
    __tablename__ = 'WorkoutProgress'

    id = Column(Integer, primary_key=True, autoincrement=True)

    detail_id = Column(Integer, ForeignKey('WorkoutDetail.id'), nullable=False)
    member_id = Column(Integer, ForeignKey('Member.user_id'), nullable=False)

    started_at = Column(DateTime)
    completed_at = Column(DateTime)
    is_completed = Column(Boolean, default=False)

    detail = relationship('WorkoutDetail', backref='progresses')
    member = relationship('Member')


