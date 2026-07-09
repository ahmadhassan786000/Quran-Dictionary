from app import db
from datetime import datetime, timezone, timedelta
from sqlalchemy.dialects.postgresql import JSON


class QuizResult(db.Model):
    __tablename__ = 'quiz_results'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    quiz_type = db.Column(db.String(50), nullable=False)  # 'Synonyms', 'Arabic Meaning', etc.
    score = db.Column(db.Integer, nullable=False)
    total_questions = db.Column(db.Integer, nullable=False)
    skipped = db.Column(db.Integer, default=0)
    percentage = db.Column(db.Float, nullable=False)
    detailed_results = db.Column(JSON, nullable=True)  # Store detailed question results
    completed_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone(timedelta(hours=5))).replace(microsecond=0))

    # Relationship
    user = db.relationship('User', backref=db.backref('quiz_results', lazy=True))




