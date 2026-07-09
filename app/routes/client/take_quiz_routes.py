from flask import session, request, redirect, flash, render_template, url_for, make_response
from app.models.quiz_results_models import QuizResult
from app.utils.utils import guest_or_user_required
from datetime import datetime, timezone, timedelta
from app.routes.client import user_dashboard_bp
from app.models.quran_models import QuranWord
from app import db
import json

# -------------------- TAKE QUIZ --------------------
@user_dashboard_bp.route('/take-quiz')
@guest_or_user_required
def take_quiz():
    username = session.get('username', 'Guest')
    email = session.get('email', '')
    role = session.get('role', 'guest')
    user_id = session.get('user_id')

    # Get recent quiz results and statistics
    recent_quizzes = []
    quiz_stats = {
        'total_quizzes': 0,
        'average_score': 0.0,
        'best_score': 0.0
    }

    if user_id:
        # Get recent quiz results (last 5)
        recent_quizzes = QuizResult.query.filter_by(user_id=user_id).order_by(QuizResult.completed_at.desc()).limit(5).all()

        # Calculate statistics
        all_quizzes = QuizResult.query.filter_by(user_id=user_id).all()
        if all_quizzes:
            quiz_stats['total_quizzes'] = len(all_quizzes)
            total_percentage = sum(quiz.percentage for quiz in all_quizzes)
            quiz_stats['average_score'] = total_percentage / len(all_quizzes)
            quiz_stats['best_score'] = max(quiz.percentage for quiz in all_quizzes)
    else:
        # Get recent quiz results from session for guests (last 3)
        guest_quizzes = session.get('guest_quizzes', [])
        recent_quizzes = guest_quizzes[::-1]  # Sort in ascending order (oldest first)

        # Calculate statistics for guests
        if guest_quizzes:
            quiz_stats['total_quizzes'] = len(guest_quizzes)
            total_percentage = sum(quiz['percentage'] for quiz in guest_quizzes)
            quiz_stats['average_score'] = total_percentage / len(guest_quizzes)
            quiz_stats['best_score'] = max(quiz['percentage'] for quiz in guest_quizzes)

    return render_template('take_quiz.html', username=username, email=email, role=role, recent_quizzes=recent_quizzes, quiz_stats=quiz_stats)


# -------------------- QUIZ ARABIC --------------------
@user_dashboard_bp.route('/quiz/arabic')
@guest_or_user_required
def quiz_arabic():
    username = session.get('username', 'Guest')
    email = session.get('email', '')
    role = session.get('role', 'guest')

    return render_template('quiz_arabic.html', username=username, email=email, role=role)


# -------------------- QUIZ SYNONYMS --------------------
@user_dashboard_bp.route('/quiz/synonyms')
@guest_or_user_required
def quiz_synonyms():
    username = session.get('username', 'Guest')
    email = session.get('email', '')
    role = session.get('role', 'guest')

    return render_template('quiz_synonyms.html', username=username, email=email, role=role)


# -------------------- GET QUIZ SYNONYMS QUESTION --------------------
@user_dashboard_bp.route('/api/quiz/synonyms/question/<int:question_number>')
@guest_or_user_required
def get_synonyms_question(question_number):
    # Get a random word with synonyms
    word = QuranWord.query.filter(QuranWord.synonyms != None).order_by(db.func.random()).first()

    if not word:
        return {'error': 'No words available'}, 404

    # Create options: correct synonym + 3 random synonyms from other words
    correct_synonym = word.synonyms[0] if word.synonyms else word.arabic_meaning
    options = [correct_synonym]

    # Get 3 other synonyms from different words
    other_words = QuranWord.query.filter(
        QuranWord.id != word.id,
        QuranWord.synonyms != None
    ).order_by(db.func.random()).limit(3).all()

    for other_word in other_words:
        if other_word.synonyms:
            options.append(other_word.synonyms[0])

    # Shuffle options
    import random
    random.shuffle(options)
    correct_index = options.index(correct_synonym)

    return {
        'word': word.word,
        'options': options,
        'correct_index': correct_index
    }


# -------------------- GET QUIZ ARABIC QUESTION --------------------
@user_dashboard_bp.route('/api/quiz/arabic/question/<int:question_number>')
@guest_or_user_required
def get_arabic_question(question_number):
    # Get a random word with Arabic meaning
    word = QuranWord.query.filter(QuranWord.arabic_meaning != None).order_by(db.func.random()).first()

    if not word:
        return {'error': 'No words available'}, 404

    # Create options: correct Arabic meaning + 3 random Arabic meanings from other words
    correct_meaning = word.arabic_meaning
    options = [correct_meaning]

    # Get 3 other Arabic meanings from different words
    other_words = QuranWord.query.filter(
        QuranWord.id != word.id,
        QuranWord.arabic_meaning != None
    ).order_by(db.func.random()).limit(3).all()

    for other_word in other_words:
        if other_word.arabic_meaning:
            options.append(other_word.arabic_meaning)

    # Shuffle options
    import random
    random.shuffle(options)
    correct_index = options.index(correct_meaning)

    return {
        'word': word.word,
        'options': options,
        'correct_index': correct_index
    }


# -------------------- SUBMIT QUIZ ARABIC --------------------
@user_dashboard_bp.route('/submit-quiz-arabic', methods=['POST'])
@guest_or_user_required
def submit_quiz_arabic():
    # Get quiz data from form
    score = int(request.form.get('score', 0))
    total_questions = int(request.form.get('total_questions', 5))
    skipped = int(request.form.get('skipped', 0))
    detailed_results = request.form.get('detailed_results')

    # Parse detailed results if provided
    results_list = []
    if detailed_results:
        try:
            results_list = json.loads(detailed_results)
        except json.JSONDecodeError:
            results_list = []

    # Pakistani timezone (UTC+5)
    pakistani_tz = timezone(timedelta(hours=5))
    completed_at = datetime.now(pakistani_tz).strftime('%Y-%m-%d %H:%M:%S')

    # Save quiz result to database or session
    user_id = session.get('user_id')
    if user_id:
        percentage = (score / total_questions) * 100 if total_questions > 0 else 0
        quiz_result = QuizResult(
            user_id=user_id,
            quiz_type='Arabic Meaning',
            score=score,
            total_questions=total_questions,
            skipped=skipped,
            percentage=percentage,
            detailed_results=results_list if results_list else None
        )
        db.session.add(quiz_result)
        db.session.commit()
    else:
        # Store in session for guests (last 3 quizzes)
        guest_quiz = {
            'quiz_type': 'Arabic Meaning',
            'score': score,
            'total_questions': total_questions,
            'skipped': skipped,
            'percentage': (score / total_questions) * 100 if total_questions > 0 else 0,
            'detailed_results': results_list,
            'completed_at': completed_at
        }

        guest_quizzes = session.get('guest_quizzes', [])
        guest_quizzes.insert(0, guest_quiz)  # Add to beginning (most recent first)
        session['guest_quizzes'] = guest_quizzes[:3]  # Keep only last 3
        session.modified = True

    # Redirect to dashboard to show updated results
    response = make_response(redirect(url_for('user_dashboard_bp.quiz_results')))
    response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '0'
    return response


# -------------------- SUBMIT QUIZ SYNONYMS --------------------
@user_dashboard_bp.route('/submit-quiz-synonyms', methods=['POST'])
@guest_or_user_required
def submit_quiz_synonyms():
    # Get quiz data from form
    score = int(request.form.get('score', 0))
    total_questions = int(request.form.get('total_questions', 5))
    skipped = int(request.form.get('skipped', 0))
    detailed_results = request.form.get('detailed_results')

    # Parse detailed results if provided
    results_list = []
    if detailed_results:
        try:
            results_list = json.loads(detailed_results)
        except json.JSONDecodeError:
            results_list = []

    # Pakistani timezone (UTC+5)
    pakistani_tz = timezone(timedelta(hours=5))
    completed_at = datetime.now(pakistani_tz).strftime('%Y-%m-%d %H:%M:%S')

    # Save quiz result to database or session
    user_id = session.get('user_id')
    if user_id:
        percentage = (score / total_questions) * 100 if total_questions > 0 else 0
        quiz_result = QuizResult(
            user_id=user_id,
            quiz_type='Synonyms',
            score=score,
            total_questions=total_questions,
            skipped=skipped,
            percentage=percentage,
            detailed_results=results_list if results_list else None
        )
        db.session.add(quiz_result)
        db.session.commit()
        # flash(f'Synonyms Quiz completed! Score: {score}/{total_questions} ({percentage:.1f}%)', 'success')
    else:
        # Store in session for guests (last 3 quizzes)
        guest_quiz = {
            'quiz_type': 'Synonyms',
            'score': score,
            'total_questions': total_questions,
            'skipped': skipped,
            'percentage': (score / total_questions) * 100 if total_questions > 0 else 0,
            'detailed_results': results_list,
            'completed_at': completed_at
        }

        guest_quizzes = session.get('guest_quizzes', [])
        guest_quizzes.insert(0, guest_quiz)  # Add to beginning (most recent first)
        session['guest_quizzes'] = guest_quizzes[:3]  # Keep only last 3
        session.modified = True

    # Redirect to dashboard to show updated results
    response = make_response(redirect(url_for('user_dashboard_bp.quiz_results')))
    response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '0'
    return response


# -------------------- QUIZ RESULTS --------------------
@user_dashboard_bp.route('/quiz/results')
@guest_or_user_required
def quiz_results():
    username = session.get('username', 'Guest')
    email = session.get('email', '')
    role = session.get('role', 'guest')
    user_id = session.get('user_id')

    last_quiz = None
    results = []

    if user_id:
        # Get the last quiz result for logged-in user
        last_quiz = QuizResult.query.filter_by(user_id=user_id).order_by(QuizResult.completed_at.desc()).first()
        if last_quiz:
            results = last_quiz.detailed_results if last_quiz.detailed_results else []
    else:
        # Get the last quiz result from session for guests
        guest_quizzes = session.get('guest_quizzes', [])
        if guest_quizzes:
            last_quiz = guest_quizzes[0]  # Most recent is first
            results = last_quiz.get('detailed_results', [])

    if not last_quiz:
        flash('No quiz results found.', 'error')
        return redirect(url_for('user_dashboard_bp.take_quiz'))

    # Handle both database object and session dict
    if user_id:
        quiz_type = last_quiz.quiz_type
        score = last_quiz.score
        total_questions = last_quiz.total_questions
        skipped = last_quiz.skipped
    else:
        quiz_type = last_quiz['quiz_type']
        score = last_quiz['score']
        total_questions = last_quiz['total_questions']
        skipped = last_quiz.get('skipped', 0)

    return render_template('quiz_results.html', username=username, email=email, role=role, quiz_type=quiz_type, score=score, total_questions=total_questions, skipped=skipped, results=results)

