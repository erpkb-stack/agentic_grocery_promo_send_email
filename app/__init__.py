from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from config import Config

db = SQLAlchemy()
migrate = Migrate()
jwt = JWTManager()


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    CORS(app)

    from app.routes.admin import admin_bp
    from app.routes.products import products_bp
    from app.routes.promotions import promotions_bp
    from app.routes.campaigns import campaigns_bp
    from app.routes.customers import customers_bp
    from app.routes.agent import agent_bp

    app.register_blueprint(admin_bp)
    app.register_blueprint(products_bp, url_prefix="/api/products")
    app.register_blueprint(promotions_bp, url_prefix="/api/promotions")
    app.register_blueprint(campaigns_bp, url_prefix="/api/campaigns")
    app.register_blueprint(customers_bp, url_prefix="/api/customers")
    app.register_blueprint(agent_bp, url_prefix="/api/agent")

    return app
