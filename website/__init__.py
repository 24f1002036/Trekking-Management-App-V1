from flask import Flask
from .models import db, Admin
from werkzeug.security import generate_password_hash


def create_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = 'trekking_secret_key_2024'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///trekking.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    db.init_app(app)

    from .auth import auth
    from .admin_views import admin_bp
    from .staff_views import staff_bp
    from .user_views import user_bp

    app.register_blueprint(auth)
    app.register_blueprint(admin_bp)
    app.register_blueprint(staff_bp)
    app.register_blueprint(user_bp)

    with app.app_context():
        db.create_all()
        # Create default admin if not exists
        if not Admin.query.filter_by(email='admin@trek.com').first():
            admin = Admin(
                name='Admin',
                email='admin@trek.com',
                password=generate_password_hash('admin123')
            )
            db.session.add(admin)
            db.session.commit()

    return app

