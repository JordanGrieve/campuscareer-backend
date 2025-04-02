import os

# config.py
class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY") or "your_secret_key"
    SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://root:Ramsey13!@localhost:3307/campuscareer'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
