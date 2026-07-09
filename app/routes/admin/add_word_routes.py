from flask import render_template, session, request, flash, redirect, url_for
from app.routes.admin import admin_dashboard_bp
from app.models.quran_models import QuranWord
from app.utils.utils import admin_required
from app import db
import requests
import re


# -------------------- Add Word ----------------------------
@admin_dashboard_bp.route('/Add', methods=['GET', 'POST'])
@admin_required
def Add():
    if request.method == 'POST':
        addWord = (request.form.get('word') or '').strip()
        addSynonym = (request.form.get('synonym') or '').strip()
        addSynonym_list = list(set([syn.strip() for syn in addSynonym.split('\n') if syn.strip()]))

        # Validation
        if addWord.isdigit() or any(syn.isdigit() for syn in addSynonym_list):
            flash("Numbers are not allowed as words or synonyms.", 'error')
            return redirect(url_for('admin_dashboard_bp.Add'))

        if re.search(r'[^\w\s\u0600-\u06FF]', addWord):
            flash("Special characters are not allowed in words.", 'error')
            return redirect(url_for('admin_dashboard_bp.Add'))

        if not addWord:
            flash("Please enter a word.", 'error')
            return redirect(url_for('admin_dashboard_bp.Add'))

        # Check if word already exists
        existing_word = QuranWord.query.filter_by(word=addWord).first()
        if existing_word:
            syns = existing_word.synonyms or []
            new_syns = [syn for syn in addSynonym_list if syn not in syns]
            if new_syns:
                existing_word.synonyms = syns + new_syns
                db.session.commit()
                flash(f"✅ Synonym(s) '{', '.join(new_syns)}' added to '{addWord}'.", 'success')
            else:
                flash(f"⚠️ All synonym(s) already exist for '{addWord}'.", 'warning')
            return redirect(url_for('admin_dashboard_bp.Add'))

        # --- Translation function ---
        def translate_to_arabic(word):
            try:
                # Use free Google Translate API
                google_url = "https://translate.googleapis.com/translate_a/single"
                params = {
                    "client": "gtx",
                    "sl": "en",
                    "tl": "ar",
                    "dt": "t",
                    "q": word
                }
                res = requests.get(google_url, params=params, timeout=5)
                if res.status_code == 200:
                    data = res.json()
                    if data and len(data) > 0 and len(data[0]) > 0:
                        translated_text = data[0][0][0]
                        return translated_text
                return ""
            except Exception:
                return ""

        try:
            # Get Arabic meaning for English words
            arabic_meaning = translate_to_arabic(addWord)

            # --- Quran API Integration (your existing logic) ---
            translations = []
            api_url = f"https://api.quran.com/api/v4/search?q={addWord}&size=5"
            response = requests.get(api_url)

            if response.status_code == 200:
                api_data = response.json()
                search_data = api_data.get('search', {})
                word_searched = search_data.get('query', '')
                search_results = search_data.get('results', [])

                for result in search_results:
                    verse_data = {
                        'word_searched': word_searched,
                        'verse_key': result.get('verse_key', ''),
                        'verse_id': result.get('verse_id', ''),
                        'arabic_text': result.get('text', ''),
                        'translations': [],
                    }

                    for translation in result.get('translations', []):
                        verse_data['translations'].append({
                            'english_text': translation.get('text', ''),
                            'translated_by': translation.get('name', '')
                        })
                    translations.append(verse_data)
            else:
                flash(f"❌ Quran API Error: {response.status_code}", 'error')

            # --- Save new word ---
            new_record = QuranWord(
                word=addWord,
                arabic_meaning=arabic_meaning or "N/A",
                synonyms=addSynonym_list,
                translations=translations
            )
            db.session.add(new_record)
            db.session.commit()

            flash(f"✅ '{addWord}' added with Arabic meaning '{arabic_meaning}' and {len(translations)} verse translations.", 'success')

        except Exception as e:
            flash(f"❌ Error: {str(e)}", 'error')

        return redirect(url_for('admin_dashboard_bp.Add'))

    else:
        username = session.get('username', 'Admin')
        email = session.get('email', '')
        total_words = db.session.query(QuranWord.word).distinct().count()
        total_synonyms = sum(len(record.synonyms or []) for record in QuranWord.query.all())
        role = session.get('role', 'guest')

        return render_template(
            'add_word.html',
            total_words=total_words,
            total_synonyms=total_synonyms,
            username=username,
            email=email,
            role=role
        )
