from flask import render_template, session, request, flash, redirect, url_for
from app.utils.utils import guest_or_user_required
from app.routes.client import user_dashboard_bp
from app.models.quran_models import QuranWord
from sqlalchemy import text, or_


# -------------------- SEARCH ARABIC WORD --------------------
@user_dashboard_bp.route('/search-arabic-word')
@guest_or_user_required
def search_arabic_word():
    username = session.get('username', 'Guest')
    email = session.get('email', '')
    role = session.get('role', 'guest')

    # Get some popular words for display
    popular_words = QuranWord.query.limit(12).all()

    return render_template('search_arabic_word.html', username=username, email=email, role=role, popular_words=popular_words)


# -------------------- SEARCH ENGLISH --------------------
@user_dashboard_bp.route('/search-english')
@guest_or_user_required
def search_english():
    username = session.get('username', 'Guest')
    email = session.get('email', '')
    role = session.get('role', 'guest')

    query = request.args.get('query', '').strip()

    if not query:
        flash('Please enter a search term.', 'error')
        return redirect(url_for('user_dashboard_bp.search_arabic_word'))

    # Search for words where synonyms (English meanings) contain the query (case-insensitive)
    from sqlalchemy import text
    results = QuranWord.query.filter(
        text("synonyms::text ILIKE :query")
    ).params(query=f'%{query}%').limit(10).all()

    return render_template('search_results.html', username=username, email=email, role=role, query=query, results=results, search_type='english')


# -------------------- SEARCH ARABIC --------------------
@user_dashboard_bp.route('/search-arabic')
@guest_or_user_required
def search_arabic():
    username = session.get('username', 'Guest')
    email = session.get('email', '')
    role = session.get('role', 'guest')

    query = request.args.get('query', '').strip()

    if not query:
        flash('Please enter a search term.', 'error')
        return redirect(url_for('user_dashboard_bp.search_arabic_word'))

    # Search for Arabic words containing the query
    results = QuranWord.query.filter(QuranWord.word.contains(query)).limit(10).all()

    return render_template('search_results.html', username=username, email=email, role=role, query=query, results=results, search_type='arabic')


# -------------------- SEARCH WORD --------------------
@user_dashboard_bp.route('/search')
@guest_or_user_required
def search_word():
    username = session.get('username', 'Guest')
    email = session.get('email', '')
    role = session.get('role', 'guest')

    query = request.args.get('query', '').strip()

    if not query:
        flash('Please enter a search term.', 'error')
        return redirect(url_for('user_dashboard_bp.search_arabic_word'))

    # Search for words where English word, Arabic meaning, or synonyms contain the query (case-insensitive)
    results = QuranWord.query.filter(
        or_(
            QuranWord.word.ilike(f'%{query}%'),
            QuranWord.arabic_meaning.ilike(f'%{query}%'),
            text("synonyms::text ILIKE :query")
        )
    ).params(query=f'%{query}%').limit(10).all()

    return render_template('search_results.html', username=username, email=email, role=role, query=query, results=results, search_type='unified')


# -------------------- WORD DETAIL --------------------
@user_dashboard_bp.route('/word/<int:word_id>')
@guest_or_user_required
def word_detail(word_id):
    username = session.get('username', 'Guest')
    email = session.get('email', '')
    role = session.get('role', 'guest')

    word = QuranWord.query.get_or_404(word_id)

    return render_template('word_detail.html', username=username, email=email, role=role, word=word)
