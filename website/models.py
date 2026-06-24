from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()


class Admin(db.Model):
  id = db.Column(db.Integer , primary_key = True)
  name = db.Column(db.String(100) , nullable= False)
  email = db.Column(db.String(150),  unique=True, nullable =False)
  password = db.Column(db.String(200),nullable=False)


class Staff(db.Model):
  id = db.Column(db.Integer , primary_key = True)
  name = db.Column(db.String(100) , nullable= False)
  email = db.Column(db.String(150),  unique=True, nullable =False)
  password = db.Column(db.String(200),nullable=False)
  contact = db.Column(db.String(15))
  status = db.Column(db.String(20), default = 'Pending' )
  created_at = db.Column(db.DateTime,default = datetime.utcnow)
  treks = db.relationship('Trek',backref='assigned_staff',lazy=True)


class User(db.Model):
  id = db.Column(db.Integer , primary_key = True)
  name = db.Column(db.String(100) , nullable= False)
  email = db.Column(db.String(150),  unique=True, nullable =False)
  password = db.Column(db.String(200),nullable=False)
  contact = db.Column(db.String(15))
  status = db.Column(db.String(20), default = 'Pending' )
  created_at = db.Column(db.DateTime,default = datetime.utcnow)
  bookings = db.relationship('Booking',backref='user',lazy = True)


class Trek(db.Model):
  id = db.Column(db.Integer , primary_key = True)
  name = db.Column(db.String(100) , nullable= False)
  locality = db.Column(db.String(150), nullable = False)
  difficulty = db.Column(db.String(20), nullable = False)
  duration = db.Column(db.Integer, nullable = False)
  total_slots = db.Column(db.Integer, nullable = False)
  available_slots = db.Column(db.Integer, nullable = False)
  staff_id = db.Column(db.Integer, db.ForeignKey('staff.id'),nullable =True)
  status = db.Column(db.String(20),default ='Pending')
  start_date = db.Column(db.Date ,nullable=True)
  end_date = db.Column(db.Date , nullable=True)
  description = db.Column(db.Text , default='')
  created_at = db.Column(db.DateTime,default=datetime.utcnow)
  bookings = db.relationship('Booking',backref='trek',lazy=True)


class Booking(db.Model):
  id = db.Column(db.Integer , primary_key = True)
  user_id = db.Column(db.Integer,db.ForeignKey('user.id'),nullable =False)
  booking_date = db.Column(db.Integer,db.ForeignKey('trek.id'),nullable = False)
  status = db.Column(db.String(20), default='Booked')