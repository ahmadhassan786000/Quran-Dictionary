from app.routes.quran.upload_quran_data_routes import upload_quran_json_data
from app import create_app, db
app = create_app()


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        upload_quran_json_data()
    app.run(debug=True)

