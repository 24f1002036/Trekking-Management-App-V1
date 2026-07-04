from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from .models import db, Trek, Booking

staff_bp = Blueprint('staff', __name__, url_prefix='/staff')

def staff_required():
    return session.get('role') == 'staff'

@staff_bp.route('/dashboard')
def dashboard():
    if not staff_required():
        return redirect(url_for('auth.login'))
    staff_id = session.get('user_id')
    assigned_treks = Trek.query.filter_by(staff_id=staff_id).all()
    total_participants = 0
    for t in assigned_treks:
        total_participants += Booking.query.filter_by(trek_id=t.id, status='Booked').count()
    open_treks = [t for t in assigned_treks if t.status == 'Open']
    return render_template('staff/dashboard.html',
                           treks=assigned_treks,
                           total_participants=total_participants,
                           open_treks_count=len(open_treks))

@staff_bp.route('/treks')
def my_treks():
    if not staff_required():
        return redirect(url_for('auth.login'))
    staff_id = session.get('user_id')
    treks = Trek.query.filter_by(staff_id=staff_id).all()
    return render_template('staff/my_treks.html', treks=treks)

@staff_bp.route('/treks/manage/<int:trek_id>', methods=['GET', 'POST'])
def manage_trek(trek_id):
    if not staff_required():
        return redirect(url_for('auth.login'))
    trek = Trek.query.get_or_404(trek_id)
    if trek.staff_id != session.get('user_id'):
        flash('You are not assigned to this trek.', 'danger')
        return redirect(url_for('staff.my_treks'))
    if request.method == 'POST':
        trek.available_slots = int(request.form.get('available_slots'))
        trek.status = request.form.get('status')
        db.session.commit()
        flash('Trek updated.', 'success')
        return redirect(url_for('staff.manage_trek', trek_id=trek_id))
    bookings = Booking.query.filter_by(trek_id=trek_id).all()
    return render_template('staff/manage_trek.html', trek=trek, bookings=bookings)


@staff_bp.route('/treks/mark_started/<int:trek_id>', methods=['POST'])
def mark_started(trek_id):
    if not staff_required():
        return redirect(url_for('auth.login'))
    trek = Trek.query.get_or_404(trek_id)
    if trek.staff_id != session.get('user_id'):
        flash('Not authorized.', 'danger')
        return redirect(url_for('staff.my_treks'))
    trek.status = 'Closed'
    db.session.commit()
    flash('Trek marked as started (Closed for new bookings).', 'success')
    return redirect(url_for('staff.manage_trek', trek_id=trek_id))

@staff_bp.route('/treks/mark_completed/<int:trek_id>', methods=['POST'])
def mark_completed(trek_id):
    if not staff_required():
        return redirect(url_for('auth.login'))
    trek = Trek.query.get_or_404(trek_id)
    if trek.staff_id != session.get('user_id'):
        flash('Not authorized.', 'danger')
        return redirect(url_for('staff.my_treks'))
    trek.status = 'Completed'
    # Mark all booked bookings as completed
    bookings = Booking.query.filter_by(trek_id=trek_id, status='Booked').all()
    for b in bookings:
        b.status = 'Completed'
    db.session.commit()
    flash('Trek marked as completed.', 'success')
    return redirect(url_for('staff.manage_trek', trek_id=trek_id))

@staff_bp.route('/participants')
def participants():
    if not staff_required():
        return redirect(url_for('auth.login'))
    staff_id = session.get('user_id')
    treks = Trek.query.filter_by(staff_id=staff_id).all()
    trek_data = []
    for t in treks:
        bks = Booking.query.filter_by(trek_id=t.id).all()
        trek_data.append({'trek': t, 'bookings': bks})
    return render_template('staff/participants.html', trek_data=trek_data)



