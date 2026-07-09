from flask import render_template, session, request, flash, redirect, url_for
from app.routes.admin import admin_dashboard_bp
from app.models.quran_models import QuranWord
from app.utils.utils import admin_required
from app import db


# --------------------Delete Word ---------------------
@admin_dashboard_bp.route('/Delete', methods=['GET','POST'])
@admin_required
def Delete():
    username = session.get('username', 'Admin')
    email = session.get('email', '')
    role = session.get('role', 'guest')

    if request.method == 'POST':
        search_word = (request.form.get('searchWord') or '').strip()
        confirm_delete = request.form.get('confirm_delete')

        # First step: Search for word
        if not confirm_delete:

            if not search_word:
                flash("Please enter a word to delete.", 'error')
                return render_template('delete_word.html', username=username, email=email, role=role)

            # Try multiple search methods
            word_found = QuranWord.query.filter_by(word=search_word).first()

            if not word_found:
                # Try case-insensitive search
                all_words = QuranWord.query.all()
                flash(f"Word '{search_word}' not found in database.", 'error')
                return render_template('delete_word.html', username=username, email=email, role=role)

            # Show confirmation page
            return render_template('delete_word.html',
                                 username=username,
                                 email=email,
                                 role=role,
                                 word_found=word_found,
                                 search_word=search_word,
                                 show_confirmation=True)

        # Second step: Confirm deletion
        elif confirm_delete == 'yes':

            word_found = QuranWord.query.filter_by(word=search_word).first()
            print(f"🔍 DEBUG: Word to delete = {word_found}")

            if word_found:
                try:
                    # Store word info for success message
                    word_to_delete = word_found.word
                    db.session.delete(word_found)
                    db.session.commit()
                    flash(f"✅ Word '{word_to_delete}' has been successfully deleted.", 'success')
                except Exception as e:
                    db.session.rollback()
                    flash(f"❌ Error deleting word: {str(e)}", 'error')
            else:
                flash("Word not found. It may have been already deleted.", 'error')

            return redirect(url_for('admin_dashboard_bp.Delete'))

        # Cancel deletion
        elif confirm_delete == 'no':
            flash("Deletion cancelled.", 'error')
            return redirect(url_for('admin_dashboard_bp.Delete'))

    else:  # GET request
        return render_template('delete_word.html', username=username, email=email, role=role)

