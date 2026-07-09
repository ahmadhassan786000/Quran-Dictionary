from flask import render_template, session, redirect, url_for, flash, request
from app.routes.admin import admin_dashboard_bp
from app.models.quran_models import QuranWord
from app.utils.utils import admin_required
from app.models.user_models import User
from sqlalchemy import func, extract
from datetime import datetime
from app import db


# --------------------Admin Dashboard --------------------
@admin_dashboard_bp.route('/Dashboard')
@admin_required
def Dashboard():
    username = session.get('username', 'Admin')
    email = session.get('email', '')

    # Calculate total distinct words
    total_words = db.session.query(QuranWord.word).distinct().count()

    # Calculate total synonyms by summing lengths of synonyms lists
    total_synonyms = sum(len(record.synonyms or []) for record in QuranWord.query.all())    
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    role = session.get('role', 'guest')

    # Get all users for role management
    users = User.query.all()

    # Get growth data for charts
    months, word_counts, synonym_counts = get_growth_data()

    # Get synonym distribution data
    synonym_distribution = get_synonym_distribution()

    return render_template('admin_dashboard.html',
                         total_words=total_words,
                         total_synonyms=total_synonyms,
                         username=username,
                         role=role,
                         email=email,
                         current_time=current_time,
                         users=users,
                         months=months,
                         word_counts=word_counts,
                         synonym_counts=synonym_counts,
                         synonym_distribution=synonym_distribution)


# -------------------- Database Growth Data --------------------
def get_growth_data():
    # Get monthly word additions
    word_growth = db.session.query(
        extract('year', QuranWord.created_at).label('year'),
        extract('month', QuranWord.created_at).label('month'),
        func.count(QuranWord.id).label('word_count')
    ).group_by(
        extract('year', QuranWord.created_at),
        extract('month', QuranWord.created_at)
    ).order_by(
        extract('year', QuranWord.created_at),
        extract('month', QuranWord.created_at)
    ).all()

    # Get monthly synonym additions (sum of synonyms per word)
    synonym_growth = db.session.query(
        extract('year', QuranWord.created_at).label('year'),
        extract('month', QuranWord.created_at).label('month'),
        func.sum(func.json_array_length(QuranWord.synonyms)).label('synonym_count')
    ).group_by(
        extract('year', QuranWord.created_at),
        extract('month', QuranWord.created_at)
    ).order_by(
        extract('year', QuranWord.created_at),
        extract('month', QuranWord.created_at)
    ).all()

    # Prepare data for chart (last 12 months or all if less)
    months = []
    word_counts = []
    synonym_counts = []

    # Combine and sort by date
    growth_data = {}
    for record in word_growth:
        key = f"{int(record.year)}-{int(record.month):02d}"
        growth_data[key] = {'words': record.word_count, 'synonyms': 0}

    for record in synonym_growth:
        key = f"{int(record.year)}-{int(record.month):02d}"
        if key in growth_data:
            growth_data[key]['synonyms'] = record.synonym_count or 0
        else:
            growth_data[key] = {'words': 0, 'synonyms': record.synonym_count or 0}

    # Sort by date and get last 12 months
    sorted_keys = sorted(growth_data.keys())[-12:]

    for key in sorted_keys:
        year, month = key.split('-')
        month_name = datetime(int(year), int(month), 1).strftime('%b %Y')
        months.append(month_name)
        word_counts.append(growth_data[key]['words'])
        synonym_counts.append(growth_data[key]['synonyms'])

    return months, word_counts, synonym_counts


# -------------------- Synonyms Distribution Data --------------------
def get_synonym_distribution():
    # Get all words and their synonym counts
    all_words = QuranWord.query.all()

    # Categorize by synonym count
    distribution = {
        '1-2': 0,
        '3-5': 0,
        '6-10': 0,
        '10+': 0
    }

    for word in all_words:
        synonym_count = len(word.synonyms or [])
        if synonym_count <= 2:
            distribution['1-2'] += 1
        elif synonym_count <= 5:
            distribution['3-5'] += 1
        elif synonym_count <= 10:
            distribution['6-10'] += 1
        else:
            distribution['10+'] += 1

    return list(distribution.values())


# -------------------- API Endpoint for Real-Time Dashboard Data --------------------
@admin_dashboard_bp.route('/api/dashboard-data')
@admin_required
def dashboard_data():
    # Calculate total distinct words
    total_words = db.session.query(QuranWord.word).distinct().count()

    # Calculate total synonyms by summing lengths of synonyms lists
    total_synonyms = sum(len(record.synonyms or []) for record in QuranWord.query.all())    
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Get growth data for charts
    months, word_counts, synonym_counts = get_growth_data()

    # Get synonym distribution data
    synonym_distribution = get_synonym_distribution()

    # Calculate average synonyms per word
    avg_synonyms = round(total_synonyms / total_words, 1) if total_words > 0 else 0.0

    # Calculate database health (dummy calculation)
    db_health = round((total_words / (total_words + 1000)) * 100, 0) if total_words > 0 else 0

    return {
        'total_words': total_words,
        'total_synonyms': total_synonyms,
        'avg_synonyms': avg_synonyms,
        'db_health': db_health,
        'current_time': current_time,
        'months': months,
        'word_counts': word_counts,
        'synonym_counts': synonym_counts,
        'synonym_distribution': synonym_distribution
    }


# -------------------- Update User Role --------------------
@admin_dashboard_bp.route('/update-role', methods=['POST'])
@admin_required
def update_role():
    user_id = request.form.get('user_id')
    new_role = request.form.get('role')

    if not user_id or not new_role:
        flash('Invalid request.', 'error')
        return redirect(url_for('admin_dashboard_bp.Dashboard', _anchor='user-role-management'))

    user = User.query.get(user_id)
    if not user:
        flash('User not found.', 'error')
        return redirect(url_for('admin_dashboard_bp.Dashboard', _anchor='user-role-management'))

    # Prevent admin from demoting themselves
    current_admin = session.get('username')
    if user.username == current_admin and new_role != 'admin':
        flash('You cannot change your own admin role.', 'error')
        return redirect(url_for('admin_dashboard_bp.Dashboard', _anchor='user-role-management'))

    user.role = new_role
    db.session.commit()

    flash(f"✅ User '{user.username}' role updated to '{new_role}'.", 'success')
    return redirect(url_for('admin_dashboard_bp.Dashboard', _anchor='user-role-management'))

