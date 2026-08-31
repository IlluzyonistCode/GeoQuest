from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required
from sqlalchemy import text
from extensions import db
from models import Location, VisitRecord

locations_bp = Blueprint('locations', __name__)

MAP_RADIUS_M = 5000


@locations_bp.route('/nearby', methods=['GET'])
@jwt_required()
def nearby():
    try:
        lat = float(request.args['lat'])
        lon = float(request.args['lon'])
    except (KeyError, ValueError):
        return jsonify({'error': 'Нужны параметры lat и lon'}), 400

    user_id = int(get_jwt_identity())

    visited_ids = {
        r.location_id
        for r in VisitRecord.query.filter_by(user_id=user_id).all()
    }

    sql = text('''
        SELECT
            l.id,
            ST_Distance(
                l.geom::geography,
                ST_SetSRID(ST_MakePoint(:lon, :lat), 4326)::geography
            ) AS distance_m
        FROM locations l
        WHERE
            l.is_active = true
            AND ST_DWithin(
                l.geom::geography,
                ST_SetSRID(ST_MakePoint(:lon, :lat), 4326)::geography,
                :radius
            )
        ORDER BY distance_m
    ''')

    rows = db.session.execute(
        sql, {'lat': lat, 'lon': lon, 'radius': MAP_RADIUS_M}
    ).fetchall()

    result = []

    for row in rows:
        loc = Location.query.get(row.id)

        d = loc.to_dict()
        d['distance_m'] = round(row.distance_m, 1)
        d['visited'] = loc.id in visited_ids
        d['in_zone'] = row.distance_m <= loc.visit_radius_m

        result.append(d)

    return jsonify(result), 200

@locations_bp.route('/<int:location_id>', methods=['GET'])
@jwt_required()
def get_location(location_id):
    loc = Location.query.get_or_404(location_id)

    return jsonify(loc.to_dict(include_character=True)), 200

@locations_bp.route('/<int:location_id>/artifacts', methods=['GET'])
@jwt_required()
def get_artifacts(location_id):
    loc = Location.query.get_or_404(location_id)

    return jsonify([a.to_dict() for a in loc.artifacts]), 200

@locations_bp.route('/<int:location_id>/quests', methods=['GET'])
@jwt_required()
def get_quests(location_id):
    loc = Location.query.get_or_404(location_id)

    return jsonify([q.to_dict() for q in loc.quests]), 200
