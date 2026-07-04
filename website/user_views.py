from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from .models import db, Trek, Booking, User

user_bp = Blueprint('user', __name__, url_prefix='/user')


def user_required():
    return session.get('role') == 'user'

@user_bp.route('/dashboard')
def dashboard():
    if not user_required():
        return redirect(url_for('auth.login'))
    user_id = session.get('user_id')
    open_treks = Trek.query.filter_by(status='Open').all()
    my_bookings = Booking.query.filter_by(user_id=user_id).order_by(Booking.booking_date.desc()).limit(5).all()
    return render_template('user/dashboard.html', open_treks=open_treks, my_bookings=my_bookings)

@user_bp.route('/browse')
def browse_treks():
    if not user_required():
        return redirect(url_for('auth.login'))
    search = request.args.get('search', '')
    difficulty = request.args.get('difficulty', '')
    location = request.args.get('location', '')

    query = Trek.query.filter_by(status='Open')
    if search:
        query = query.filter(Trek.name.ilike(f'%{search}%'))
    if difficulty:
        query = query.filter_by(difficulty=difficulty)
    if location:
        query = query.filter(Trek.location.ilike(f'%{location}%'))

    treks = query.all()
    return render_template('user/browse_treks.html', treks=treks, search=search,
                           difficulty=difficulty, location=location)



@user_bp.route('/trek/<int:trek_id>')
def trek_detail(trek_id):
    if not user_required():
        return redirect(url_for('auth.login'))
    trek = Trek.query.get_or_404(trek_id)
    user_id = session.get('user_id')
    already_booked = Booking.query.filter_by(user_id=user_id, trek_id=trek_id, status='Booked').first()
    return render_template('user/trek_detail.html', trek=trek, already_booked=already_booked)

@user_bp.route('/book/<int:trek_id>', methods=['POST'])
def book_trek(trek_id):
    if not user_required():
        return redirect(url_for('auth.login'))
    user_id = session.get('user_id')
    trek = Trek.query.get_or_404(trek_id)

    if trek.status != 'Open':
        flash('This trek is not open for booking.', 'danger')
        return redirect(url_for('user.trek_detail', trek_id=trek_id))
    if trek.available_slots <= 0:
        flash('No slots available.', 'danger')
        return redirect(url_for('user.trek_detail', trek_id=trek_id))
    already = Booking.query.filter_by(user_id=user_id, trek_id=trek_id, status='Booked').first()
    if already:
        flash('You have already booked this trek.', 'warning')
        return redirect(url_for('user.trek_detail', trek_id=trek_id))

    booking = Booking(user_id=user_id, trek_id=trek_id)
    trek.available_slots -= 1
    db.session.add(booking)
    db.session.commit()
    flash('Trek booked successfully!', 'success')
    return redirect(url_for('user.my_bookings'))

@user_bp.route('/mybookings')
def my_bookings():
    if not user_required():
        return redirect(url_for('auth.login'))
    user_id = session.get('user_id')
    bookings = Booking.query.filter_by(user_id=user_id).order_by(Booking.booking_date.desc()).all()
    return render_template('user/my_bookings.html', bookings=bookings)



@user_bp.route('/cancel/<int:booking_id>', methods=['POST'])
def cancel_booking(booking_id):
    if not user_required():
        return redirect(url_for('auth.login'))
    booking = Booking.query.get_or_404(booking_id)
    if booking.user_id != session.get('user_id'):
        flash('Not authorized.', 'danger')
        return redirect(url_for('user.my_bookings'))
    if booking.status == 'Booked':
        booking.status = 'Cancelled'
        booking.trek.available_slots += 1
        db.session.commit()
        flash('Booking cancelled.', 'success')
    return redirect(url_for('user.my_bookings'))

@user_bp.route('/history')
def history():
    if not user_required():
        return redirect(url_for('auth.login'))
    user_id = session.get('user_id')
    bookings = Booking.query.filter_by(user_id=user_id).order_by(Booking.booking_date.desc()).all()
    return render_template('user/history.html', bookings=bookings)

@user_bp.route('/profile', methods=['GET', 'POST'])
def profile():
    if not user_required():
        return redirect(url_for('auth.login'))
    user = User.query.get(session.get('user_id'))
    if request.method == 'POST':
        user.name = request.form.get('name')
        user.contact = request.form.get('contact')
        db.session.commit()
        session['name'] = user.name
        flash('Profile updated.', 'success')
    return render_template('user/profile.html', user=user)