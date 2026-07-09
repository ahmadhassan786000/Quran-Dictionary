from flask import render_template, session, request, flash, redirect, url_for
from app.routes.admin import admin_dashboard_bp
from app.models.quran_models import QuranWord
from app.utils.utils import admin_required
from app import db


# --------------------Edit Word ---------------------
@admin_dashboard_bp.route('/Edit', methods=['GET','POST'])
@admin_required
def Edit():
    username = session.get('username', 'Admin')
    email = session.get('email', '')
    role = session.get('role', 'guest')
    if request.args.get('cancelled') == 'true':
        flash("Editing cancelled.", 'error')
    return render_template('edit_word.html', username=username, email=email, role=role)


# -------------------- Search Word for Editing --------------------
@admin_dashboard_bp.route('/search-word', methods=['POST'])
@admin_required
def search_word():
    username = session.get('username', 'Admin')
    email = session.get('email', '')
    role = session.get('role', 'guest')
    search_word = request.form.get('searchWord', '').strip()

    if not search_word:
        flash("Please enter a word to search.", 'error')
        return redirect(url_for('admin_dashboard_bp.Edit'))

    word_found = QuranWord.query.filter_by(word=search_word).first()

    if not word_found:
        flash(f"Word '{search_word}' not found in database.", 'error')
        return redirect(url_for('admin_dashboard_bp.Edit'))

    return render_template('edit_word.html',
                         username=username,
                         email=email,
                         role=role,
                         word_found=word_found,
                         search_word=search_word)


# -------------------- Update Word --------------------
@admin_dashboard_bp.route('/update-word', methods=['POST'])
@admin_required
def update_word():
    username = session.get('username', 'Admin')
    role = session.get('role', 'guest')
    word_id = request.form.get('word_id')
    edited_word = request.form.get('edited_word', '').strip()
    synonyms_text = request.form.get('synonyms', '').strip()

    if not edited_word:
        flash("Word cannot be empty.", 'error')
        return redirect(url_for('admin_dashboard_bp.Edit'))

    word_found = QuranWord.query.get(word_id)
    if not word_found:
        flash("Word not found.", 'error')
        return redirect(url_for('admin_dashboard_bp.Edit'))

    try:
        # Update word
        word_found.word = edited_word

        # Process synonyms (split by newlines, filter empty lines, and remove duplicates)
        synonyms_list = list(set([syn.strip() for syn in synonyms_text.split('\n') if syn.strip()]))
        word_found.synonyms = synonyms_list

        db.session.commit()
        flash(f"✅ Word '{edited_word}' updated successfully with {len(synonyms_list)} synonyms.", 'success')

    except Exception as e:
        db.session.rollback()
        flash(f"❌ Error updating word: {str(e)}", 'error')

    return redirect(url_for('admin_dashboard_bp.Edit'))

