from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager

app = Flask(__name__)

app.secret_key = 'huy23112005'

app.config['SQLALCHEMY_DATABASE_URI'] = \
    'mysql+mysqlconnector://root:123456@localhost/gym_management?charset=utf8mb4'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['MAX_EXERCISE_ROWS'] = 3

db = SQLAlchemy(app)
login = LoginManager(app)

login.login_view = 'user_login'
login.login_message = "Vui lòng đăng nhập để sử dụng tính năng này!"
from gym_app.models import User

@login.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# load routes
import gym_app.index
import gym_app.admin

from gym_app.trainer import trainer_bp
app.register_blueprint(trainer_bp)
