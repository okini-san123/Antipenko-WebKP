import os
from flask import Flask
from .config import Config
from .extensions import db, migrate, login_manager, csrf
from .seed_data import seed_data

def create_app(config_class=Config):
    app = Flask(__name__, static_folder='static', template_folder='templates')
    app.config.from_object(config_class)
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    db.init_app(app)
    migrate.init_app(app, db, render_as_batch=True)
    login_manager.init_app(app)
    csrf.init_app(app)
    from .products.routes import bp as products_bp
    from .users.routes import bp as users_bp
    from .admin.routes import bp as admin_bp
    app.register_blueprint(products_bp)
    app.register_blueprint(users_bp, url_prefix='/user')
    app.register_blueprint(admin_bp, url_prefix='/admin')
    with app.app_context():
        db.create_all()
        seed_data(app)
    return app
