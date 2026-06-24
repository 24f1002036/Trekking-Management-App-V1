from flask import Flask
from .models import db, Admin

def create_app():
  app = Flask(__name__)
  app.config['SECRET_KEY'] = 'ajksajkasklajdl'
  app.config['SQLALCHEMY_DATABASE-URI'] = 'sqlite:///trekking.db'
  app.config
  return app