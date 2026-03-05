from gym_app import app, db
from gym_app.models import (User, Member, Trainer, GymPackage, Subscription,
                            Invoice, Exercise, Regulation, UserRole,
                            Gender, SubscriptionStatus, PaymentStatus, WorkoutSchedule, WorkoutDetail)
import hashlib
from datetime import datetime, timedelta
import random
from faker import Faker  # Thư viện tạo tên giả ngẫu nhiên
from dateutil.relativedelta import relativedelta
import calendar

fake = Faker('vi_VN')  # Cấu hình tên tiếng Việt


def seed_data():
    with app.app_context():
        print("dang xoa du lieu cu...")
        db.drop_all()  # Xóa sạch bảng cũ
        db.create_all()  # Tạo bảng mới
        print("--- Da reset database")

        # 1. TẠO CẤU HÌNH & GÓI TẬP (STATIC DATA)

        # Quy định
        reg = Regulation(name='MAX_TRAINING_DAYS', value=6, description='Số ngày tập tối đa/tuần')
        db.session.add(reg)

        # 4 Gói tập
        packages = [
            GymPackage(name='Gói 1 Tháng', duration_month=1, price=500000, description='Tập luyện cơ bản 1 tháng.'),
            GymPackage(name='Gói 3 Tháng', duration_month=3, price=1200000, description='Tiết kiệm cho người mới.'),
            GymPackage(name='Gói 6 Tháng', duration_month=6, price=2000000, description='Gói tập nửa năm.'),
            GymPackage(name='Gói 12 Tháng', duration_month=12, price=3500000, description='Gói VIP toàn diện.')
        ]
        db.session.add_all(packages)
        db.session.commit()  # Commit để lấy ID gói tập dùng bên dưới

        # Danh mục bài tập
        exercises_data = [
            ('Barbell Bench Press', 'Ngực', 'Đẩy ngực thanh đòn'),
            ('Incline Dumbbell Press', 'Ngực', 'Đẩy ngực trên tạ đơn'),
            ('Squat', 'Chân', 'Gánh tạ đòn'),
            ('Leg Extension', 'Chân', 'Đá đùi trước'),
            ('Deadlift', 'Lưng/Xô', 'Kéo tạ (King of exercises)'),
            ('Lat Pulldown', 'Lưng/Xô', 'Kéo xô máy'),
            ('Overhead Press', 'Vai', 'Đẩy vai đứng'),
            ('Bicep Curl', 'Tay trước', 'Cuốn tay trước'),
            ('Tricep Pushdown', 'Tay sau', 'Kéo cáp tay sau'),
            ('Plank', 'Bụng', 'Giữ thăng bằng'),
            ('Cardio Running', 'Tim mạch', 'Chạy bộ trên máy')
        ]
        exercises = [Exercise(name=n, category=c, description=d) for n, c, d in exercises_data]
        db.session.add_all(exercises)

        # 2. TẠO NHÂN VIÊN (ADMIN & TRAINER)

        # Admin
        admin = User(username='admin', password=str(hashlib.md5('123456'.encode('utf-8')).hexdigest()),
                     full_name='Quản Trị Viên', email='admin@gym.com', role=UserRole.ADMIN)
        db.session.add(admin)

        # Trainer 1
        t1 = User(username='trainer1', password=str(hashlib.md5('123456'.encode('utf-8')).hexdigest()),
                  full_name='Nguyễn Văn HLV', email='trainer1@gym.com', role=UserRole.TRAINER)
        db.session.add(t1)
        db.session.commit()
        # Tạo profile trainer
        db.session.add(Trainer(user_id=t1.id, specialization='Bodybuilding', experience_years=5))

        # Trainer 2
        t2 = User(username='trainer2', password=str(hashlib.md5('123456'.encode('utf-8')).hexdigest()),
                  full_name='Trần Thị Yoga', email='trainer2@gym.com', role=UserRole.TRAINER)
        db.session.add(t2)
        db.session.commit()
        db.session.add(Trainer(user_id=t2.id, specialization='Yoga', experience_years=3))

        print("--- Da tao Admin va 2 Trainer")

        # 3. TẠO HỘI VIÊN & GIAO DỊCH (DYNAMIC DATA)
        # Tạo 30 hội viên đăng ký rải rác từ đầu năm đến giờ để vẽ biểu đồ

        current_year = datetime.now().year
        months = range(1, 13)  # Từ tháng 1 đến tháng 12

        print("Dang tao du lieu hoi vien gia...")

        for i in range(30):  # Tạo 30 người
            # Random thông tin
            gender = random.choice([Gender.MALE, Gender.FEMALE])
            name = fake.name_male() if gender == Gender.MALE else fake.name_female()
            username = f"member{i + 1}"

            # 3.1 Tạo User & Member
            u = User(username=username, password=str(hashlib.md5('123456'.encode('utf-8')).hexdigest()),
                     full_name=name, email=f"mem{i}@mail.com", phone=fake.phone_number(), role=UserRole.MEMBER)
            db.session.add(u)
            db.session.commit()

            # Chọn ngẫu nhiên tháng đăng ký (để biểu đồ đẹp)
            reg_month = random.choice(months)
            # Ngày đăng ký ngẫu nhiên trong tháng đó
            _, max_days = calendar.monthrange(current_year, reg_month)
            reg_day = random.randint(1, max_days)
            join_date = datetime(current_year, reg_month, reg_day)

            m = Member(user_id=u.id, gender=gender, birth_year=random.randint(1990, 2005), join_date=join_date)
            db.session.add(m)

            # 3.2 Mua gói tập (Random gói)
            pkg = random.choice(packages)

            # Tính ngày hết hạn
            start_date = join_date
            end_date = start_date + relativedelta(months=pkg.duration_month)

            # Xác định trạng thái (Nếu hết hạn so với hôm nay thì là EXPIRED, còn lại ACTIVE)
            status = SubscriptionStatus.ACTIVE
            if end_date < datetime.now():
                status = SubscriptionStatus.EXPIRED

            sub = Subscription(member_id=u.id, package_id=pkg.id,
                               start_date=start_date, end_date=end_date, status=status)
            db.session.add(sub)
            db.session.commit()

            # 3.3 Tạo Hóa đơn (PAID - Đã thanh toán)
            # created_date của hóa đơn phải trùng ngày đăng ký để thống kê theo tháng đúng
            inv = Invoice(subscription_id=sub.id, amount=pkg.price,
                          created_date=join_date, status=PaymentStatus.PAID)
            db.session.add(inv)

        # Tạo thêm vài lịch tập mẫu cho vui
        sample_mem = Member.query.first()
        sample_trainer = Trainer.query.first()
        sched = WorkoutSchedule(trainer_id=sample_trainer.user_id, member_id=sample_mem.user_id,
                                day_of_week='Thứ 2', session_date=datetime.now(), notes='Buổi tập mẫu')
        db.session.add(sched)
        db.session.commit()

        # Thêm chi tiết bài tập
        ex_sq = Exercise.query.filter_by(name='Squat').first()
        ex_bp = Exercise.query.filter_by(name='Barbell Bench Press').first()
        db.session.add(WorkoutDetail(schedule_id=sched.id, exercise_id=ex_sq.id, sets=3, reps=12))
        db.session.add(WorkoutDetail(schedule_id=sched.id, exercise_id=ex_bp.id, sets=4, reps=10))

        db.session.commit()
        print("\n=== XONG! DA TAO DU LIEU MAU THANH CONG ===")
        print(f"TK Admin: admin / 123456")
        print(f"TK Trainer: trainer1 / 123456")
        print(f"TK Member: member1 -> member30 / 123456")


if __name__ == '__main__':
    seed_data()