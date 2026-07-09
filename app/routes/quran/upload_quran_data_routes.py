from app.models.quran_models import QuranWord
from app import db
import os, json

def upload_quran_json_data():
    """Uploads Quran JSON data to PostgreSQL, decoding Arabic properly."""
    file_path = os.path.join('app', 'data', 'quranData.json')

    if not os.path.exists(file_path):
        print("JSON file not found.")
        return

    with open(file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    existing = db.session.query(QuranWord).first()
    if existing:
        print("JSON data already uploaded, skipping.")
        return

    total_inserted = 0

    for word, word_data in data.items():
        arabic_meaning = word_data.get("arabic_meaning", "")  # Extract arabic_meaning
        synonyms = word_data.get("synonyms", [])
        results = word_data.get("results", [])

        for verse in results:
            if "text" in verse and isinstance(verse["text"], str):
                try:
                    # Fix double-encoded Arabic text
                    decoded_text = verse["text"].encode('utf-8').decode('unicode_escape')
                    verse["text"] = decoded_text.encode('latin1').decode('utf-8')
                except Exception:
                    pass

        entry = QuranWord(
            word=word,
            arabic_meaning=arabic_meaning,
            translations=results,
            synonyms=synonyms
        )

        db.session.add(entry)
        total_inserted += 1

    db.session.commit()
    print(f"Uploaded {total_inserted} words successfully with proper Arabic text!")
