# routes.py
from flask import Blueprint, request, jsonify
from models import User, Layout, Project, Post, Reply, JobTracking, ToDo  # Import required models
from extensions import db, bcrypt
from collections import defaultdict
from datetime import datetime




# Define the Blueprints
auth_bp = Blueprint('auth', __name__)
resource_bp = Blueprint('resource', __name__, url_prefix="/api")
todo_bp = Blueprint('todo', __name__, url_prefix="/api") 


### AUTH ROUTES ###

# Registration endpoint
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

# Login endpoint
@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    email = data.get("email")
    password = data.get("password")

    user = User.query.filter_by(email=email).first()
    if user and user.verify_password(password):
        return jsonify({"message": "Login successful", "user_id": user.id}), 200
    return jsonify({"error": "Invalid credentials"}), 401


### RESOURCE ROUTES ###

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


@resource_bp.route("/job_tracking", methods=["GET"])
def get_job_tracking():
    print("📥 Received GET request to /api/job_tracking")
    user_id = request.args.get("user_id")
    if not user_id:
        return jsonify({"error": "Missing user_id"}), 400

    jobs = JobTracking.query.filter_by(user_id=user_id, responded=0).all()
    return jsonify([
        {
            "id": job.id,
            "job_title": job.job_title,
            "applied_date": job.applied_date.strftime("%Y-%m-%d") if job.applied_date else None,
            "responded": job.responded
        }
        for job in jobs
    ]), 200

@resource_bp.route("/job_tracking/<int:job_id>/responded", methods=["PUT"])
def mark_job_as_responded(job_id):
    job = JobTracking.query.get(job_id)
    if not job:
        return jsonify({"error": "Job not found"}), 404

    job.responded = 1  # Mark as responded
    db.session.commit()
    return jsonify({"message": "Job marked as responded"}), 200


@resource_bp.route("/job_tracking/<int:job_id>", methods=["DELETE"])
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


@resource_bp.route("/job_tracking/<int:job_id>", methods=["PUT"])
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

# Create a new post
@resource_bp.route('/posts', methods=['POST'])
def create_post():
    data = request.get_json()
    user_id = data.get("user_id")
    title = data.get("title")
    description = data.get("description")

    if not user_id or not title or not description:
        return jsonify({"error": "Missing required fields"}), 400

    try:
        new_post = Post(user_id=user_id, title=title, description=description)
        db.session.add(new_post)
        db.session.commit()
        return jsonify({"message": "Post created successfully", "post_id": new_post.post_id}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Failed to create post", "details": str(e)}), 500

# Fetch all posts
@auth_bp.route('/user/<int:user_id>', methods=['GET'])
def get_user(user_id):
    user = User.query.get(user_id)
    if user:
        return jsonify({
            "id": user.id,
            "name": user.name,
            "email": user.email
        }), 200
    else:
        return jsonify({"error": "User not found"}), 404

@resource_bp.route('/posts', methods=['GET'])
def get_all_posts():
    try:
        posts = Post.query.order_by(Post.created_at.desc()).all()
        post_list = [
            {
                "post_id": post.post_id,
                "user_id": post.user_id,
                "title": post.title,
                "description": post.description,
                "created_at": post.created_at
            }
            for post in posts
        ]
        return jsonify(post_list), 200
    except Exception as e:
        return jsonify({"error": "Failed to fetch posts", "details": str(e)}), 500

# Fetch a single post with its replies
@resource_bp.route('/posts/<int:post_id>', methods=['GET'])
def get_post_with_replies(post_id):
    try:
        post = Post.query.get(post_id)
        if not post:
            return jsonify({"error": "Post not found"}), 404

        replies = Reply.query.filter_by(post_id=post_id).order_by(Reply.created_at.asc()).all()
        reply_list = [
            {
                "reply_id": reply.reply_id,
                "user_id": reply.user_id,
                "content": reply.content,
                "created_at": reply.created_at
            }
            for reply in replies
        ]

        return jsonify({
            "post_id": post.post_id,
            "user_id": post.user_id,
            "title": post.title,
            "description": post.description,
            "created_at": post.created_at,
            "replies": reply_list
        }), 200
    except Exception as e:
        return jsonify({"error": "Failed to fetch post", "details": str(e)}), 500

# Add a reply to a post
@resource_bp.route('/posts/<int:post_id>/replies', methods=['POST'])
def add_reply(post_id):
    data = request.get_json()
    user_id = data.get("user_id")
    content = data.get("content")

    if not user_id or not content:
        return jsonify({"error": "Missing required fields"}), 400

    try:
        new_reply = Reply(post_id=post_id, user_id=user_id, content=content)
        db.session.add(new_reply)
        db.session.commit()
        return jsonify({"message": "Reply added successfully", "reply_id": new_reply.reply_id}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Failed to add reply", "details": str(e)}), 500

### PROJECT ROUTES ###

# Fetch all projects
@resource_bp.route('/projects', methods=['GET'])
def get_projects():
    user_id = request.args.get('user_id')
    if not user_id:
        return jsonify({"error": "Missing user_id"}), 400

    projects = Project.query.filter_by(user_id=user_id).filter(Project.status != "Done").all()

    return jsonify([
        {
            "project_id": project.project_id,
            "project_name": project.project_name,
            "members": project.members,
            "due_date": project.due_date.strftime('%Y-%m-%d') if project.due_date else None,
            "completion_percentage": project.completion_percentage,
            "status": project.status
        }
        for project in projects
    ]), 200

@resource_bp.route('/projects/<int:project_id>/complete', methods=['PUT'])
def complete_project(project_id):
    project = Project.query.get(project_id)
    if not project:
        return jsonify({"error": "Project not found"}), 404

    project.status = "Done"

    try:
        db.session.commit()
        return jsonify({"message": "Project marked as complete"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Failed to update project status", "details": str(e)}), 500


# Update a project
@resource_bp.route('/projects/<int:project_id>', methods=['PUT'])
def update_project(project_id):
    data = request.get_json()
    project = Project.query.get(project_id)
    if not project:
        return jsonify({"error": "Project not found"}), 404

    project.project_name = data.get('project_name', project.project_name)
    project.completion_percentage = data.get('completion_percentage', project.completion_percentage)
    project.members = data.get('members', project.members)
    project.due_date = datetime.strptime(data.get('due_date'), '%Y-%m-%d') if data.get('due_date') else project.due_date
    project.category = data.get('category', project.category)

    try:
        db.session.commit()
        return jsonify({"message": "Project updated successfully"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Failed to update project", "details": str(e)}), 500


    
@resource_bp.route('/projects/<int:project_id>', methods=['DELETE'])
def delete_project(project_id):
    try:
        project = Project.query.get(project_id)
        if not project:
            return jsonify({"error": "Project not found"}), 404
        
        db.session.delete(project)
        db.session.commit()
        return jsonify({"message": "Project deleted successfully"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Failed to delete project", "details": str(e)}), 500

    
# Endpoint to get layout configuration for a user
@auth_bp.route('/get_layout/<int:user_id>', methods=['GET'])
def get_layout(user_id):
    layout = Layout.query.filter_by(user_id=user_id).first()
    if layout:
        return jsonify({"layout_config": layout.layout_config}), 200
    else:
        return jsonify({"error": "Layout not found"}), 404



@todo_bp.route('/todos', methods=['GET'])
def get_todos():
    user_id = request.args.get('user_id')
    todos = ToDo.query.filter_by(user_id=user_id, is_done=0).all()

    return jsonify([
        {
            "id": todo.id,
            "title": todo.title,
            "due_date": todo.due_date.strftime('%Y-%m-%dT%H:%M') if todo.due_date else None,
            "category": todo.category,
            "is_done": todo.is_done
        }
        for todo in todos
    ])

@todo_bp.route('/todos/<int:todo_id>/done', methods=['PUT'])
def mark_todo_as_done(todo_id):
    todo = ToDo.query.get(todo_id)
    if not todo:
        return jsonify({"error": "To-Do item not found"}), 404

    todo.is_done = 1  # Mark as done
    db.session.commit()
    
    return jsonify({"message": "Task marked as done"}), 200



@todo_bp.route("/todos/<int:todo_id>", methods=["PUT"])
def update_todo(todo_id):
    data = request.get_json()
    todo = ToDo.query.get(todo_id)

    if not todo:
        return jsonify({"error": "To-Do item not found"}), 404

    # Update fields
    todo.title = data.get("title", todo.title)
    todo.due_date = datetime.strptime(data.get("due_date"), "%Y-%m-%dT%H:%M") if data.get("due_date") else todo.due_date
    todo.category = data.get("category", todo.category)

    try:
        db.session.commit()
        return jsonify({"message": "To-Do item updated successfully"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Failed to update To-Do item", "details": str(e)}), 500


@todo_bp.route("/todos/<int:todo_id>", methods=["DELETE"])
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


# Add a new todo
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
        new_todo = ToDo(
            title=title,
            due_date=due_date,
            category=category,
            user_id=user_id
        )
        db.session.add(new_todo)
        db.session.commit()
        return jsonify({"message": "ToDo added successfully"}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Failed to add ToDo", "details": str(e)}), 500
    


# Update todo status
@todo_bp.route('/todos/<int:todo_id>', methods=['PUT'])
def update_todo_status(todo_id):
    try:
        todo = ToDo.query.get(todo_id)
        if not todo:
            return jsonify({"error": "ToDo not found"}), 404

        todo.status = True  # Mark as completed
        db.session.commit()
        return jsonify({"message": "ToDo marked as completed"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Failed to update ToDo", "details": str(e)}), 500
    

@resource_bp.route('/projects', methods=['POST'])
def create_project():
    data = request.get_json()
    user_id = data.get('user_id')
    project_name = data.get('project_name')
    completion_percentage = data.get('completion_percentage', 0)
    category = data.get('category')
    members = len(data.get('members', []))  # Calculate number of members
    due_date = data.get('due_date')

    if not user_id or not project_name:
        return jsonify({"error": "Missing required fields"}), 400

    try:
        new_project = Project(
            user_id=user_id,
            project_name=project_name,
            completion_percentage=completion_percentage,
            category=category,
            members=members,  # Store as a number
            due_date=datetime.strptime(due_date, '%Y-%m-%d') if due_date else None
        )
        db.session.add(new_project)
        db.session.commit()
        return jsonify({"message": "Project created successfully"}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Failed to create project", "details": str(e)}), 500

#Add job tracking
@resource_bp.route('/job_tracking', methods=['POST'])
def create_job():
    data = request.get_json()
    print("DEBUG - Incoming job tracking data:", data)  # <-- ADD THIS LINE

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

#Components
#Job Tracking
@resource_bp.route('/job_tracking/stats/<int:user_id>', methods=['GET'])
def get_job_tracking_stats(user_id):
    job_entries = JobTracking.query.filter_by(user_id=user_id).all()

    total_jobs = len(job_entries)
    responded_jobs = sum(1 for job in job_entries if job.responded)

    # Optional: You can use your own formula for total score
    total_score = round((responded_jobs / total_jobs) * 10, 1) if total_jobs else 0

    return jsonify({
        "total_jobs": total_jobs,
        "responded_jobs": responded_jobs,
        "total_score": total_score
    })

#Project Overview
@resource_bp.route('/projects/stats/<int:user_id>', methods=['GET'])
def get_project_stats(user_id):
    try:
        print(f"📊 Fetching project stats for user_id: {user_id}")
        projects = Project.query.filter_by(user_id=user_id).all()
        print(f"🧠 Found {len(projects)} projects")

        now = datetime.now()
        current_year = now.year
        current_month = now.month

        # WEEKLY
        weekly_counts = defaultdict(int)
        for project in projects:
            if project.due_date:
                print(f"🔎 Checking due_date: {project.due_date}")
                if project.due_date.month == current_month and project.due_date.year == current_year:
                    week_of_month = (project.due_date.day - 1) // 7 + 1
                    weekly_counts[f"Week {week_of_month}"] += 1
        weekly_data = [{"label": f"Week {i}", "value": weekly_counts.get(f"Week {i}", 0)} for i in range(1, 5)]

        # MONTHLY
        month_names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                       "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
        monthly_counts = defaultdict(int)
        for project in projects:
            if project.due_date and project.due_date.year == current_year:
                month_index = project.due_date.month - 1
                month_name = month_names[month_index]
                monthly_counts[month_name] += 1
        monthly_data = [{"label": name, "value": monthly_counts.get(name, 0)} for name in month_names]

        # YEARLY
        yearly_counts = defaultdict(int)
        for project in projects:
            if project.due_date:
                year = project.due_date.year
                yearly_counts[year] += 1
        yearly_data = [{"label": str(year), "value": count} for year, count in sorted(yearly_counts.items())]

        print("✅ Successfully built all chart data.")
        return jsonify({
            "weekly": weekly_data,
            "monthly": monthly_data,
            "yearly": yearly_data
        }), 200

    except Exception as e:
        print("🚨 Error in get_project_stats:", str(e))
        return jsonify({"error": "Internal Server Error", "details": str(e)}), 500
    
#Satisfaction Component
@resource_bp.route('/satisfaction/<int:user_id>', methods=['GET'])
def get_satisfaction(user_id):
    projects = Project.query.filter_by(user_id=user_id).all()
    total = len(projects)
    completed = len([p for p in projects if p.status.lower() == "done"])

    percentage = (completed / total * 100) if total > 0 else 0

    return jsonify({
        "satisfaction_rate": round(percentage, 2)
    })
