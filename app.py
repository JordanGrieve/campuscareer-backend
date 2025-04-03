from flask import Flask
from config import Config
from extensions import db, migrate, bcrypt
from flask_cors import CORS
from routes import auth_bp, resource_bp  # Import both blueprints
from routes import resource_bp, todo_bp




def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    CORS(app, resources={r"/api/*": {"origins": "https://campuscareer-frontend-production.up.railway.app"}}, supports_credentials=True)


    db.init_app(app)
    migrate.init_app(app, db)
    bcrypt.init_app(app)

    app.register_blueprint(auth_bp)
    app.register_blueprint(resource_bp)
    app.register_blueprint(todo_bp)  # Ensure this is included


    
    with app.app_context():
        db.create_all()

    return app

app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
