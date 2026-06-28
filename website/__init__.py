from flask import Flask
from .models import db, Admin
from werkzeug.security import generate_password_hash

def create_app():
  app = Flask(__name__)
  app.config['SECRET_KEY'] = 'ajksajkasklajdl'
  app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///trekking.db'
  app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

  db.init_app(app)
  
  from .auth import auth
  app.register_blueprint(auth)

  with app.app_context():
    db.create_all()
    #default admin
    if not Admin.query.filter_by(email='admin@trek.com').first():
      admin = Admin(
        name = 'Admin',
        email='admin@trek.com',
        password=generate_password_hash('admin@123')
      )
      db.session.add(admin)
      db.session.commit()
  return app