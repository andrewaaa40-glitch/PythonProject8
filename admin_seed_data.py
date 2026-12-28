from app import app
from models import db, User
from werkzeug.security import generate_password_hash

def first_admin():
    with app.app_context():
        if User.query.filter_by(username="tomd").first():
            print("Admin already exists, nothing to do.")
            return
        db.session.add(User(
            full_name="Tom Dave", username="tomd",
            password=generate_password_hash("Administrator1"),
            is_admin=True))
        db.session.commit()
        print("First admin created.")

if __name__ == "__main__":
    first_admin()