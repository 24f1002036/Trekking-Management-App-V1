from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from .models import db, Admin, Staff, User
from werkzeug.security import generate_password_hash, check_password_hash

auth = Blueprint('auth',__name__)

@auth.route('/')
def home():
  return redirect(url_for('auth.login'))

@auth.route('/login',methods=['GET','POST'])
def login():
  if request.method == 'POST':
    email = request.form.get('email')
    password = request.form.get('password')
    # Check for Admin
    admin = Admin.query.filter_by(email = email).first()
    if admin and check_password_hash(admin.password,password):
      session['user_id'] = admin.id
      session['role'] = 'admin'
      session['name'] = admin.name
      return redirect(url_for('admin.dashboard'))
    #Check Staff
    staff = Staff.query.filter_by(email = email).first()
    if staff and check_password_hash(staff.password,password):
      if staff.status == 'Blacklisted':
        flash('Your account has been blacklisted.','danger')
        return redirect(url_for('auth.login'))
      if staff.status == 'Pending':
        flash('Your account is pending admin approval.','warning')
        return redirect(url_for('auth.login'))
      session['user_id'] = staff.id
      session['role'] = 'staff'
      session['name'] = staff.name
      return redirect(url_for('staff.dashboard'))    
    #Check User 
    user = User.query.filter_by(email=email).first()
    if user and check_password_hash(user.password,password):
      if user.staus == 'Blacklisted':
        flash("Your account has been blacklisted.",'danger')
        return redirect(url_for('auth.login'))
      session['user_id'] = user.id
      session['role'] = 'user'
      session['name'] = user.name
      return redirect(url_for('user.dashboard'))
    flash('Invalid email or passsword.','danger')

  return render_template('login.html')

@auth.route('/register',methods=['GET','POST'])
def register():
  if request.method == 'POST':
    name = request.form.get('name')
    email = request.form.get('email')
    password = request.form.get('password')
    confirm = request.form.get('confirm_password')
    role = request.form.get('role')
    contact = request.form.get('contact')

    if password != confirm:
      flash('Password do not match','danger')
      return redirect(url_for('auth.register'))

    if Staff.query.filter_by(email = email).first() or User.query.filter_by(email=email).first():
      flash('Email already registered.','danger')
      return redirect(url_for('auth.register'))
    
    hashed = generate_password_hash(password)

    if role == 'staff':
      new_user = Staff(name = name, email =email , password=hashed,contact=contact)
      db.session.add(new_user)
      db.session.commit()
      flash('Staff registerd! Waiting for admin approval.','success')
    else:
      new_user = User(name = name , email = email, password=hashed,contact= contact)
      db.session.add(new_user)
      db.session.commit()
      flash('User registered successfully! You can now login.', 'success')
    return redirect(url_for('auth.login'))
  return render_template('register.html')

@auth.route('/logout')
def logout():
  session.clear()
  return redirect(url_for('auth.login'))