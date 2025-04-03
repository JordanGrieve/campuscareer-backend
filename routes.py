from flask import Blueprint, request, jsonify
from models import User, Layout, Project, Post, Reply, JobTracking, ToDo
from extensions import db, bcrypt
from collections import defaultdict
from datetime import datetime

# Define the Blueprints
auth_bp = Blueprint('auth', __name__)
resource_bp = Blueprint('resource', __name__, url_prefix="/api")
todo_bp = Blueprint('todo', __name__, url_prefix="/api")

### AUTH ROUTES ###

@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    name = data.get("name")
    email = data.get("email")
    password = data.get("password")

    if not name or not email or not password:
        return jsonify({"error": "Missing required fields"}), 400

    if User.query.filter_by(email=email).first():
        return jsonify({"error": "User already exists"}), 409

    try:
        new_user = User(name=name, email=email, password=password)
        db.session.add(new_user)
        db.session.commit()
        return jsonify({"message": "User created successfully", "user_id": new_user.id}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Failed to create user", "details": str(e)}), 500

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    email = data.get("email")
    password = data.get("password")

    user = User.query.filter_by(email=email).first()
    if user and user.verify_password(password):
        return jsonify({"message": "Login successful", "user_id": user.id}), 200
    return jsonify({"error": "Invalid credentials"}), 401

@auth_bp.route('/get_layout/<int:user_id>', methods=['GET'])
def get_layout(user_id):
    layout = Layout.query.filter_by(user_id=user_id).first()
    if layout:
        return jsonify({"layout_config": layout.layout_config}), 200
    else:
        return jsonify({"error": "Layout not found"}), 404

@auth_bp.route('/save_layout', methods=['POST'])
def save_layout():
    data = request.get_json()
    user_id = data.get("user_id")
    layout_config = data.get("layout_config")

    if not user_id or not layout_config:
        return jsonify({"error": "Missing user_id or layout_config"}), 400

    layout = Layout.query.filter_by(user_id=user_id).first()
    if layout:
        layout.layout_config = layout_config
    else:
        layout = Layout(user_id=user_id, layout_config=layout_config)
        db.session.add(layout)

    db.session.commit()
    return jsonify({"message": "Layout saved successfully"}), 200

@auth_bp.route('/user/<int:user_id>', methods=['GET'])
def get_user(user_id):
    user = User.query.get(user_id)
    if user:
        return jsonify({"id": user.id, "name": user.name, "email": user.email}), 200
    else:
        return jsonify({"error": "User not found"}), 404

### RESOURCE ROUTES ###

@resource_bp.route('/job_tracking', methods=['GET'])
def get_job_tracking():
    user_id = request.args.get("user_id")
    if not user_id:
        return jsonify({"error": "Missing user_id"}), 400

    jobs = JobTracking.query.filter_by(user_id=user_id, responded=0).all()
    return jsonify([{
        "id": job.id,
        "job_title": job.job_title,
        "applied_date": job.applied_date.strftime("%Y-%m-%d") if job.applied_date else None,
        "responded": job.responded
    } for job in jobs]), 200

@resource_bp.route('/job_tracking/<int:job_id>/responded', methods=['PUT'])
def mark_job_as_responded(job_id):
    job = JobTracking.query.get(job_id)
    if not job:
        return jsonify({"error": "Job not found"}), 404

    job.responded = 1
    db.session.commit()
    return jsonify({"message": "Job marked as responded"}), 200

@resource_bp.route('/job_tracking/<int:job_id>', methods=['DELETE'])
def delete_job(job_id):
    job = JobTracking.query.get(job_id)
    if not job:
        return jsonify({"error": "Job not found"}), 404

    try:
        db.session.delete(job)
        db.session.commit()
        return jsonify({"message": "Job deleted successfully"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Failed to delete job", "details": str(e)}), 500

@resource_bp.route('/job_tracking/<int:job_id>', methods=['PUT'])
def update_job_tracking(job_id):
    data = request.get_json()
    job = JobTracking.query.get(job_id)

    if not job:
        return jsonify({"error": "Job entry not found"}), 404

    job.job_title = data.get("job_title", job.job_title)
    job.applied_date = data.get("applied_date", job.applied_date)
    job.responded = data.get("responded", job.responded)

    try:
        db.session.commit()
        return jsonify({"message": "Job tracking entry updated successfully"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Failed to update job tracking", "details": str(e)}), 500

@resource_bp.route('/job_tracking', methods=['POST'])
def create_job():
    data = request.get_json()
    print("🛠️ Job Tracking POST endpoint was hit")
    print("🔍 Incoming data:", data)

    job_title = data.get('job_title')
    applied_date = data.get('applied_date')
    responded = data.get('responded', False)
    user_id = data.get('user_id')

    if not all([job_title, applied_date, user_id]):
        return jsonify({"error": "Missing required fields"}), 400

    new_job = JobTracking(
        job_title=job_title,
        applied_date=applied_date,
        responded=responded,
        user_id=user_id
    )

    db.session.add(new_job)
    db.session.commit()

    return jsonify({"message": "Job tracking entry created"}), 201

### TODO ROUTES ###

@todo_bp.route('/todos', methods=['POST'])
def add_todo():
    print("🛠️ To-Do POST endpoint was hit")
    print("🔍 Incoming data:", request.get_json())

    data = request.get_json()
    title = data.get('title')
    due_date = data.get('due_date')
    category = data.get('category')
    user_id = data.get('user_id')

    if not all([title, due_date, category, user_id]):
        return jsonify({"error": "Missing required fields"}), 400

    try:
        new_todo = ToDo(title=title, due_date=due_date, category=category, user_id=user_id)
        db.session.add(new_todo)
        db.session.commit()
        return jsonify({"message": "ToDo added successfully"}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Failed to add ToDo", "details": str(e)}), 500

@todo_bp.route('/todos', methods=['GET'])
def get_todos():
    user_id = request.args.get('user_id')
    todos = ToDo.query.filter_by(user_id=user_id, is_done=0).all()
    return jsonify([{
        "id": todo.id,
        "title": todo.title,
        "due_date": todo.due_date.strftime('%Y-%m-%dT%H:%M') if todo.due_date else None,
        "category": todo.category,
        "is_done": todo.is_done
    } for todo in todos])

@todo_bp.route('/todos/<int:todo_id>/done', methods=['PUT'])
def mark_todo_as_done(todo_id):
    todo = ToDo.query.get(todo_id)
    if not todo:
        return jsonify({"error": "To-Do item not found"}), 404

    todo.is_done = 1
    db.session.commit()
    return jsonify({"message": "Task marked as done"}), 200

@todo_bp.route('/todos/<int:todo_id>', methods=['PUT'])
def update_todo(todo_id):
    data = request.get_json()
    todo = ToDo.query.get(todo_id)

    if not todo:
        return jsonify({"error": "To-Do item not found"}), 404

    todo.title = data.get("title", todo.title)
    todo.due_date = datetime.strptime(data.get("due_date"), "%Y-%m-%dT%H:%M") if data.get("due_date") else todo.due_date
    todo.category = data.get("category", todo.category)

    try:
        db.session.commit()
        return jsonify({"message": "To-Do item updated successfully"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Failed to update To-Do item", "details": str(e)}), 500

@todo_bp.route('/todos/<int:todo_id>', methods=['DELETE'])
def delete_todo(todo_id):
    todo = ToDo.query.get(todo_id)
    if not todo:
        return jsonify({"error": "To-Do item not found"}), 404

    try:
        db.session.delete(todo)
        db.session.commit()
        return jsonify({"message": "To-Do item deleted successfully"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Failed to delete To-Do item", "details": str(e)}), 500