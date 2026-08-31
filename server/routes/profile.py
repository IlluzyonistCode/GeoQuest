from flask import Blueprint, jsonify
from flask_jwt_extended import get_jwt_identity, jwt_required
from models import Location, User, UserAchievement, UserArtifact, UserPostcard, UserProgress, VisitRecord

profile_bp = Blueprint('profile', __name__)


@profile_bp.route('/', methods=['GET'])
@jwt_required()
def get_profile():
    user_id = int(get_jwt_identity())
    user = User.query.get_or_404(user_id)
    progress = UserProgress.query.filter_by(user_id=user_id).first()

    return jsonify({'user': user.to_dict(), 'progress': progress.to_dict() if progress else {}}), 200

@profile_bp.route('/artifacts', methods=['GET'])
@jwt_required()
def get_artifacts():
    user_id = int(get_jwt_identity())

    return jsonify([
        {**ua.artifact.to_dict(), 'collected_at': ua.collected_at.isoformat()}
        for ua in UserArtifact.query.filter_by(user_id=user_id).all()
    ]), 200

@profile_bp.route('/postcards', methods=['GET'])
@jwt_required()
def get_postcards():
    user_id = int(get_jwt_identity())

    return jsonify([
        {**up.postcard.to_dict(), 'received_at': up.received_at.isoformat()}
        for up in UserPostcard.query.filter_by(user_id=user_id).all()
    ]), 200

@profile_bp.route('/achievements', methods=['GET'])
@jwt_required()
def get_achievements():
    user_id = int(get_jwt_identity())

    return jsonify([
        {**ua.achievement.to_dict(), 'unlocked_at': ua.unlocked_at.isoformat()}
        for ua in UserAchievement.query.filter_by(user_id=user_id).all()
    ]), 200

@profile_bp.route('/visited', methods=['GET'])
@jwt_required()
def get_visited():
    user_id = int(get_jwt_identity())

    return jsonify([
        {**Location.query.get(r.location_id).to_dict(), 'visited_at': r.visited_at.isoformat()}
        for r in VisitRecord.query.filter_by(user_id=user_id).all()
    ]), 200
