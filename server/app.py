import os
from flask import Flask
from flask_cors import CORS
from extensions import db, jwt

def create_app():
    app = Flask(__name__)

    app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv(
        'DATABASE_URL',
        'postgresql://geoquest:geoquest@localhost:5432/geoquest'
    )
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET_KEY', 'dev-secret')
    app.config['JWT_ACCESS_TOKEN_EXPIRES'] = 86400

    db.init_app(app)
    jwt.init_app(app)

    CORS(app, resources={r'/api/*': {'origins': '*'}, r'/media/*': {'origins': '*'}})

    from routes.auth import auth_bp
    from routes.game import game_bp
    from routes.locations import locations_bp
    from routes.profile import profile_bp
    from photos import photos_bp

    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(locations_bp, url_prefix='/api/locations')
    app.register_blueprint(game_bp, url_prefix='/api/game')
    app.register_blueprint(profile_bp, url_prefix='/api/profile')
    app.register_blueprint(photos_bp, url_prefix='/media')

    media_dir = os.path.join(app.root_path, 'media', 'locations')
    os.makedirs(media_dir, exist_ok=True)

    return app


if __name__ == '__main__':
    create_app().run(debug=True, host='0.0.0.0', port=5001)
