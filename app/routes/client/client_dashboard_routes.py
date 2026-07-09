from app.models.quiz_results_models import QuizResult
from app.utils.utils import guest_or_user_required
from app.routes.client import user_dashboard_bp
from app.models.quran_models import QuranWord
from flask import render_template, session

# -------------------- DASHBOARD --------------------
@user_dashboard_bp.route('/dashboard')
@guest_or_user_required
def dashboard():
    username = session.get('username', 'Guest')
    email = session.get('email', '')
    role = session.get('role', 'guest')
    user_id = session.get('user_id')

    # Get some sample words for display
    sample_words = QuranWord.query.limit(6).all()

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
        # Get recent quiz results from session for guests
        guest_quizzes = session.get('guest_quizzes', [])
        recent_quizzes = guest_quizzes  # Most recent first

        # Calculate statistics for guests
        if guest_quizzes:
            quiz_stats['total_quizzes'] = len(guest_quizzes)
            total_percentage = sum(quiz['percentage'] for quiz in guest_quizzes)
            quiz_stats['average_score'] = total_percentage / len(guest_quizzes)
            quiz_stats['best_score'] = max(quiz['percentage'] for quiz in guest_quizzes)

    return render_template('user_dashboard.html', username=username, email=email, role=role, sample_words=sample_words, recent_quizzes=recent_quizzes, quiz_stats=quiz_stats)

