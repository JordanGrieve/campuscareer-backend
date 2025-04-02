# models.py
from extensions import db, bcrypt
from datetime import datetime


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)

    def __init__(self, name, email, password):
        self.name = name
        self.email = email
        self.password = password  # This uses the password property

    @property
    def password(self):
        raise AttributeError("Password is not a readable attribute")

    @password.setter
    def password(self, password):
        self.password_hash = bcrypt.generate_password_hash(password).decode('utf-8')

    def verify_password(self, password):
        return bcrypt.check_password_hash(self.password_hash, password)
    
class Layout(db.Model):
    __tablename__ = 'layouts'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)  # Link to the User table
    layout_config = db.Column(db.Text, nullable=False)  # Store layout as JSON or similar

    user = db.relationship('User', backref=db.backref('layout', uselist=False))  # One-to-one relationship with User

class Project(db.Model):
    __tablename__ = 'projects'

    project_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)  # Foreign key added
    project_name = db.Column(db.String(255), nullable=False)
    category = db.Column(db.String(255), nullable=False)  # New category field
    members = db.Column(db.JSON, nullable=False)  # JSON field for members
    completion_percentage = db.Column(db.Integer, nullable=False, default=0)
    status = db.Column(db.String(255), nullable=False, default='Pending')
    created_at = db.Column(db.DateTime, default=db.func.now())
    updated_at = db.Column(db.DateTime, default=db.func.now(), onupdate=db.func.now())
    due_date = db.Column(db.Date, nullable=True)

    user = db.relationship('User', backref='projects')  # Relationship with User model


class Post(db.Model):
    __tablename__ = 'posts'

    post_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, server_default=db.func.now(), nullable=False)

    # Relationship to access the replies for this post
    replies = db.relationship('Reply', backref='post', cascade='all, delete-orphan', lazy=True)

class Reply(db.Model):
    __tablename__ = 'replies'

    reply_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    post_id = db.Column(db.Integer, db.ForeignKey('posts.post_id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, server_default=db.func.now(), nullable=False)

class JobTracking(db.Model):
    __tablename__ = 'job_tracking'

    id = db.Column(db.Integer, primary_key=True)
    job_title = db.Column(db.String(255), nullable=False)
    responded = db.Column(db.Boolean, nullable=False, default=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    applied_date = db.Column(db.DateTime, nullable=True)


class ToDo(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    due_date = db.Column(db.DateTime, nullable=False)  # Due date for the task
    category = db.Column(db.String(50), nullable=False)  # e.g., payment, time, coding
    created_date = db.Column(db.DateTime, default=datetime.utcnow)  # Timestamp when created
    is_done = db.Column(db.Boolean, default=False, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)  # Link to User