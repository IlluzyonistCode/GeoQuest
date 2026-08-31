import os
from flask import Blueprint, current_app, jsonify, request, send_from_directory
from flask_jwt_extended import jwt_required
from PIL import Image
from extensions import db
from models import Location

photos_bp = Blueprint('photos', __name__)

ALLOWED = {'jpg', 'jpeg', 'png', 'webp'}

TARGET_W = 800
TARGET_H = 600
QUALITY = 85


def _photos_dir():
    d = os.path.join(current_app.root_path, 'media', 'locations')
    os.makedirs(d, exist_ok=True)

    return d

def _allowed(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED

def _resize(path):
    img = Image.open(path).convert('RGB')
    img.thumbnail((TARGET_W, TARGET_H), Image.LANCZOS)
    img.save(path, 'JPEG', quality=QUALITY, optimize=True)

@photos_bp.route('/locations/<filename>', methods=['GET'])
def serve_photo(filename):
    return send_from_directory(_photos_dir(), filename)

@photos_bp.route('/locations/<int:location_id>', methods=['POST'])
@jwt_required()
def upload_photo(location_id):
    if 'file' not in request.files:
        return jsonify({'error': 'Нет файла'}), 400

    f = request.files['file']

    if not f.filename or not _allowed(f.filename):
        return jsonify({'error': 'Недопустимый формат. Разрешены: jpg, png, webp'}), 400

    filename = f'location_{location_id}.jpg'
    path = os.path.join(_photos_dir(), filename)
    f.save(path)
    _resize(path)

    loc = Location.query.get_or_404(location_id)
    loc.photo_url = f'/media/locations/{filename}'
    
    db.session.commit()

    return jsonify({'photo_url': loc.photo_url}), 200
