from flask import Flask
from database import db
import os
from dotenv import load_dotenv
from extensions import login_manager
from flask_wtf import CSRFProtect
from auth import auth

load_dotenv()

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///noteapp.db"
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")
csrf = CSRFProtect(app)

app.register_blueprint(auth)


login_manager.init_app(app)
login_manager.login_view = "auth.login"

db.init_app(app)

if __name__ == "__main__":
    app.run(debug=True)
