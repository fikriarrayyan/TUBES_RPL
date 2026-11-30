
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager

# Satu instance database untuk seluruh aplikasi
db = SQLAlchemy()

# Satu instance Flask-Login untuk seluruh aplikasi
login_manager = LoginManager()
login_manager.login_view = "auth.login"
