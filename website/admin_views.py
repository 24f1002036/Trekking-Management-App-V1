from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from .models import db, Trek, Staff, User, Booking
from datetime import datetime

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

def admin_required():
    return session.get('role') == 'admin'

@admin_bp.route('/dashboard')
def dashboard():
    if not admin_required():
        return redirect(url_for('auth.login'))
    total_treks = Trek.query.count()
    total_users = User.query.count()
    total_staff = Staff.query.count()
    total_bookings = Booking.query.count()
    recent_bookings = Booking.query.order_by(Booking.booking_date.desc()).limit(5).all()
    return render_template('admin/dashboard.html',
                           total_treks=total_treks,
                           total_users=total_users,
                           total_staff=total_staff,
                           total_bookings=total_bookings,
                           recent_bookings=recent_bookings)

# TREK MANAGEMENT

@admin_bp.route('/treks')
def treks():
    if not admin_required():
        return redirect(url_for('auth.login'))
    search = request.args.get('search', '')
    if search:
        all_treks = Trek.query.filter(Trek.name.ilike(f'%{search}%')).all()
    else:
        all_treks = Trek.query.all()
    all_staff = Staff.query.filter_by(status='Approved').all()
    return render_template('admin/treks.html', treks=all_treks, staff_list=all_staff, search=search)


@admin_bp.route('/treks/add', methods=['GET', 'POST'])
def add_trek():
    if not admin_required():
        return redirect(url_for('auth.login'))
    all_staff = Staff.query.filter_by(status='Approved').all()
    if request.method == 'POST':
        name = request.form.get('name')
        location = request.form.get('location')
        difficulty = request.form.get('difficulty')
        duration = int(request.form.get('duration'))
        slots = int(request.form.get('slots'))
        staff_id = request.form.get('staff_id') or None
        status = request.form.get('status', 'Pending')
        description = request.form.get('description', '')
        start_date_str = request.form.get('start_date')
        end_date_str = request.form.get('end_date')

        start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date() if start_date_str else None
        end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date() if end_date_str else None

        trek = Trek(name=name, location=location, difficulty=difficulty,
                    duration=duration, total_slots=slots, available_slots=slots,
                    staff_id=staff_id, status=status, description=description,
                    start_date=start_date, end_date=end_date)
        db.session.add(trek)
        db.session.commit()
        flash('Trek added successfully.', 'success')
        return redirect(url_for('admin.treks'))
    return render_template('admin/add_trek.html', staff_list=all_staff)



@admin_bp.route('/treks/edit/<int:trek_id>', methods=['GET', 'POST'])
def edit_trek(trek_id):
    if not admin_required():
        return redirect(url_for('auth.login'))
    trek = Trek.query.get_or_404(trek_id)
    all_staff = Staff.query.filter_by(status='Approved').all()
    if request.method == 'POST':
        trek.name = request.form.get('name')
        trek.location = request.form.get('location')
        trek.difficulty = request.form.get('difficulty')
        trek.duration = int(request.form.get('duration'))
        trek.total_slots = int(request.form.get('slots'))
        trek.available_slots = int(request.form.get('available_slots'))
        trek.staff_id = request.form.get('staff_id') or None
        trek.status = request.form.get('status')
        trek.description = request.form.get('description', '')
        start_date_str = request.form.get('start_date')
        end_date_str = request.form.get('end_date')
        trek.start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date() if start_date_str else None
        trek.end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date() if end_date_str else None
        db.session.commit()
        flash('Trek updated successfully.', 'success')
        return redirect(url_for('admin.treks'))
    return render_template('admin/edit_trek.html', trek=trek, staff_list=all_staff)

@admin_bp.route('/treks/delete/<int:trek_id>', methods=['POST'])
def delete_trek(trek_id):
    if not admin_required():
        return redirect(url_for('auth.login'))
    trek = Trek.query.get_or_404(trek_id)
    db.session.delete(trek)
    db.session.commit()
    flash('Trek deleted.', 'success')
    return redirect(url_for('admin.treks'))

# STAFF MANAGEMENT

@admin_bp.route('/staff')
def staff():
    if not admin_required():
        return redirect(url_for('auth.login'))
    search = request.args.get('search', '')
    status_filter = request.args.get('status', '')
    query = Staff.query
    if search:
        query = query.filter(Staff.name.ilike(f'%{search}%'))
    if status_filter:
        query = query.filter_by(status=status_filter)
    all_staff = query.all()
    return render_template('admin/staff.html', staff_list=all_staff, search=search, status_filter=status_filter)



@admin_bp.route('/staff/approve/<int:staff_id>', methods=['POST'])
def approve_staff(staff_id):
    if not admin_required():
        return redirect(url_for('auth.login'))
    staff = Staff.query.get_or_404(staff_id)
    staff.status = 'Approved'
    db.session.commit()
    flash(f'{staff.name} approved.', 'success')
    return redirect(url_for('admin.staff'))

@admin_bp.route('/staff/blacklist/<int:staff_id>', methods=['POST'])
def blacklist_staff(staff_id):
    if not admin_required():
        return redirect(url_for('auth.login'))
    staff = Staff.query.get_or_404(staff_id)
    staff.status = 'Blacklisted'
    db.session.commit()
    flash(f'{staff.name} blacklisted.', 'warning')
    return redirect(url_for('admin.staff'))

# USER MANAGEMENT
@admin_bp.route('/users')
def users():
    if not admin_required():
        return redirect(url_for('auth.login'))
    search = request.args.get('search', '')
    if search:
        all_users = User.query.filter(User.name.ilike(f'%{search}%')).all()
    else:
        all_users = User.query.all()
    return render_template('admin/users.html', users=all_users, search=search)

@admin_bp.route('/users/blacklist/<int:user_id>', methods=['POST'])
def blacklist_user(user_id):
    if not admin_required():
        return redirect(url_for('auth.login'))
    user = User.query.get_or_404(user_id)
    user.status = 'Blacklisted' if user.status == 'Active' else 'Active'
    db.session.commit()
    flash(f'{user.name} status updated.', 'success')
    return redirect(url_for('admin.users'))
# BOOKINGS


@admin_bp.route('/bookings')
def bookings():
    if not admin_required():
        return redirect(url_for('auth.login'))
    all_bookings = Booking.query.order_by(Booking.booking_date.desc()).all()
    return render_template('admin/bookings.html', bookings=all_bookings)
# ASSIGN STAFF 

@admin_bp.route('/treks/assign/<int:trek_id>', methods=['POST'])
def assign_staff(trek_id):
    if not admin_required():
        return redirect(url_for('auth.login'))
    trek = Trek.query.get_or_404(trek_id)
    staff_id = request.form.get('staff_id')
    trek.staff_id = staff_id if staff_id else None
    db.session.commit()
    flash('Staff assigned successfully.', 'success')
    return redirect(url_for('admin.treks'))







