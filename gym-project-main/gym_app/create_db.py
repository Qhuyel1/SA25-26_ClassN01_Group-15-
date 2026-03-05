from gym_app import app, db
import gym_app.models

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
        print("✅ Đã tạo toàn bộ bảng database!")
