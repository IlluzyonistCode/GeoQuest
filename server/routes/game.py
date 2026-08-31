from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required
from sqlalchemy import text
from extensions import db
from models import (
    Achievement, Artifact, Location,
    Postcard, Quest, UserAchievement,
    UserArtifact, UserPostcard, UserProgress,
    UserQuest, VisitRecord
)

game_bp = Blueprint('game', __name__)

XP_VISIT = 30


def _distance_m(lat, lon, location_id):
    sql = text('''
        SELECT ST_Distance(
            geom::geography,
            ST_SetSRID(ST_MakePoint(:lon, :lat), 4326)::geography
        ) AS dist
        FROM locations WHERE id = :loc_id
    ''')

    row = db.session.execute(
        sql, {'lat': lat, 'lon': lon, 'loc_id': location_id}
    ).fetchone()

    return float(row.dist) if row else float('inf')

def _award_xp(user_id, xp):
    progress = UserProgress.query.filter_by(user_id=user_id).first()

    if progress:
        progress.total_xp += xp
        progress.recalculate_level()

        db.session.flush()

def _check_achievements(user_id):
    progress = UserProgress.query.filter_by(user_id=user_id).first()

    already = {
        ua.achievement_id
        for ua in UserAchievement.query.filter_by(user_id=user_id).all()
    }

    rules = [
        ('first_visit', lambda p: p.locations_visited >= 1),
        ('explorer_5', lambda p: p.locations_visited >= 5),
        ('explorer_10', lambda p: p.locations_visited >= 10),
        ('collector_1', lambda p: p.artifacts_collected >= 1),
        ('collector_5', lambda p: p.artifacts_collected >= 5),
        ('quester_1', lambda p: p.quests_completed >= 1),
        ('quester_5', lambda p: p.quests_completed >= 5),
        ('level_5', lambda p: p.erudition_level >= 5),
        ('level_10', lambda p: p.erudition_level >= 10)
    ]

    unlocked = []

    for key, cond in rules:
        if not cond(progress):
            continue

        ach = Achievement.query.filter_by(key=key).first()

        if not ach or ach.id in already:
            continue

        db.session.add(UserAchievement(user_id=user_id, achievement_id=ach.id))

        unlocked.append(ach.to_dict())

    return unlocked

@game_bp.route('/visit/<int:location_id>', methods=['POST'])
@jwt_required()
def visit_location(location_id):
    data = request.get_json() or {}

    try:
        lat = float(data['lat'])
        lon = float(data['lon'])
    except (KeyError, ValueError):
        return jsonify({'error': 'Нужны поля lat и lon'}), 400

    user_id = int(get_jwt_identity())

    loc = Location.query.get_or_404(location_id)
    dist = _distance_m(lat, lon, location_id)

    if dist > loc.visit_radius_m:
        return jsonify({
            'error': 'Вы слишком далеко',
            'distance_m': round(dist, 1),
            'required_m': loc.visit_radius_m
        }), 403

    existing = VisitRecord.query.filter_by(
        user_id=user_id, location_id=location_id
    ).first()

    if existing:
        return jsonify({
            'already_visited': True,
            'location': loc.to_dict(include_character=True)
        }), 200

    db.session.add(VisitRecord(user_id=user_id, location_id=location_id))

    _award_xp(user_id, XP_VISIT)

    progress = UserProgress.query.filter_by(user_id=user_id).first()
    progress.locations_visited += 1

    postcard_data = None
    postcard = Postcard.query.filter_by(location_id=location_id).first()

    if postcard:
        try:
            db.session.add(UserPostcard(user_id=user_id, postcard_id=postcard.id))
            db.session.flush()

            postcard_data = postcard.to_dict()
        except:
            db.session.rollback()

    new_achievements = _check_achievements(user_id)

    db.session.commit()

    return jsonify({
        'already_visited': False,
        'xp_awarded': XP_VISIT,
        'location': loc.to_dict(include_character=True),
        'postcard': postcard_data,
        'new_achievements': new_achievements,
        'progress': progress.to_dict()
    }), 200

@game_bp.route('/collect/<int:artifact_id>', methods=['POST'])
@jwt_required()
def collect_artifact(artifact_id):
    data = request.get_json() or {}

    try:
        lat = float(data['lat'])
        lon = float(data['lon'])
    except (KeyError, ValueError):
        return jsonify({'error': 'Нужны поля lat и lon'}), 400

    user_id = int(get_jwt_identity())

    artifact = Artifact.query.get_or_404(artifact_id)
    loc = artifact.location

    dist = _distance_m(lat, lon, loc.id)

    if dist > loc.visit_radius_m:
        return jsonify({'error': 'Подойдите ближе к локации', 'distance_m': round(dist, 1)}), 403

    if UserArtifact.query.filter_by(user_id=user_id, artifact_id=artifact_id).first():
        return jsonify({'error': 'Артефакт уже в коллекции'}), 409

    db.session.add(UserArtifact(user_id=user_id, artifact_id=artifact_id))

    _award_xp(user_id, artifact.xp_reward)

    progress = UserProgress.query.filter_by(user_id=user_id).first()
    progress.artifacts_collected += 1

    new_achievements = _check_achievements(user_id)

    db.session.commit()

    return jsonify({
        'artifact': artifact.to_dict(),
        'xp_awarded': artifact.xp_reward,
        'new_achievements': new_achievements,
        'progress': progress.to_dict()
    }), 200

@game_bp.route('/quest/<int:quest_id>/answer', methods=['POST'])
@jwt_required()
def answer_quest(quest_id):
    data = request.get_json() or {}

    try:
        lat = float(data['lat'])
        lon = float(data['lon'])
        answer = str(data.get('answer', '')).strip()
    except (KeyError, ValueError):
        return jsonify({'error': 'Нужны поля lat, lon и answer'}), 400

    user_id = int(get_jwt_identity())

    quest = Quest.query.get_or_404(quest_id)
    loc = quest.location

    dist = _distance_m(lat, lon, loc.id)

    if dist > loc.visit_radius_m:
        return jsonify({'error': 'Вы слишком далеко от локации'}), 403

    if UserQuest.query.filter_by(user_id=user_id, quest_id=quest_id).first():
        return jsonify({'error': 'Квест уже пройден'}), 409

    if not quest.check_answer(answer):
        return jsonify({'correct': False, 'message': 'Неверно, попробуйте ещё!', 'hint': quest.hint}), 200

    db.session.add(UserQuest(user_id=user_id, quest_id=quest_id))
    
    _award_xp(user_id, quest.xp_reward)

    progress = UserProgress.query.filter_by(user_id=user_id).first()
    progress.quests_completed += 1

    new_achievements = _check_achievements(user_id)

    db.session.commit()

    return jsonify({
        'correct': True,
        'message': 'Правильно! Квест пройден.',
        'xp_awarded': quest.xp_reward,
        'new_achievements': new_achievements,
        'progress': progress.to_dict()
    }), 200
