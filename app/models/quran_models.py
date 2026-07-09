from app import db
from sqlalchemy.dialects.postgresql import JSON
from datetime import datetime, timezone, timedelta

class QuranWord(db.Model):
    __tablename__ = 'quran_words'
    id = db.Column(db.Integer, primary_key=True)
    word = db.Column(db.String(100), nullable=False)  # English word
    arabic_meaning = db.Column(db.String(100), nullable=False)  # Arabic meaning
    synonyms = db.Column(JSON)  # list of additional synonyms
    translations = db.Column(JSON)  # Store all verse data as list of dicts
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone(timedelta(hours=5))).replace(microsecond=0))
    modified_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone(timedelta(hours=5))).replace(microsecond=0), onupdate=lambda: datetime.now(timezone(timedelta(hours=5))).replace(microsecond=0))
