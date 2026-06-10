import math
from datetime import datetime
from geoalchemy2 import Geometry
from geoalchemy2.shape import to_shape
from extensions import db


class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80),  unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    progress = db.relationship(
        'UserProgress', back_populates='user',
        uselist=False, cascade='all, delete-orphan',
    )

    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'created_at': self.created_at.isoformat()
        }


class UserProgress(db.Model):
    __tablename__ = 'user_progress'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), unique=True)
    total_xp = db.Column(db.Integer, default=0)
    erudition_level = db.Column(db.Integer, default=1)
    locations_visited = db.Column(db.Integer, default=0)
    artifacts_collected = db.Column(db.Integer, default=0)
    quests_completed = db.Column(db.Integer, default=0)

    user = db.relationship('User', back_populates='progress')

    @staticmethod
    def xp_for_level(level):
        return 50 * (level - 1) ** 2

    def recalculate_level(self):
        self.erudition_level = max(1, int(1 + math.sqrt(self.total_xp / 50)))

    def to_dict(self):
        return {
            'total_xp': self.total_xp,
            'erudition_level': self.erudition_level,
            'locations_visited': self.locations_visited,
            'artifacts_collected': self.artifacts_collected,
            'quests_completed': self.quests_completed,
            'xp_for_next_level': self.xp_for_level(self.erudition_level + 1),
        }


class Location(db.Model):
    __tablename__ = 'locations'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    object_type = db.Column(db.String(100), nullable=False)
    era = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text,        nullable=False)
    photo_url = db.Column(db.String(500))
    geom = db.Column(Geometry('POINT', srid=4326), nullable=False)
    visit_radius_m = db.Column(db.Integer, default=50)
    is_active = db.Column(db.Boolean, default=True)
    character_name = db.Column(db.String(200))
    character_story = db.Column(db.Text)

    artifacts = db.relationship('Artifact',    back_populates='location', lazy='dynamic')
    quests = db.relationship('Quest',       back_populates='location', lazy='dynamic')
    visit_records = db.relationship('VisitRecord', back_populates='location', lazy='dynamic')
    postcards = db.relationship('Postcard',    back_populates='location', lazy='dynamic')

    def coords(self):
        pt = to_shape(self.geom)
        return pt.y, pt.x

    def to_dict(self, include_character=False):
        lat, lon = self.coords()
        d = {
            'id': self.id,
            'name': self.name,
            'object_type': self.object_type,
            'era': self.era,
            'description': self.description,
            'photo_url': self.photo_url,
            'latitude': lat,
            'longitude': lon,
            'visit_radius_m': self.visit_radius_m,
        }
        if include_character:
            d['character_name'] = self.character_name
            d['character_story'] = self.character_story
        return d


class Artifact(db.Model):
    __tablename__ = 'artifacts'

    id = db.Column(db.Integer, primary_key=True)
    location_id = db.Column(db.Integer, db.ForeignKey('locations.id'), nullable=False)
    name = db.Column(db.String(200), nullable=False)
    artifact_type = db.Column(db.String(100))
    era = db.Column(db.String(100))
    description = db.Column(db.Text)
    image_url = db.Column(db.String(500))
    xp_reward = db.Column(db.Integer, default=20)

    location = db.relationship('Location', back_populates='artifacts')

    def to_dict(self):
        return {
            'id': self.id,
            'location_id': self.location_id,
            'name': self.name,
            'artifact_type': self.artifact_type,
            'era': self.era,
            'description': self.description,
            'image_url': self.image_url,
            'xp_reward': self.xp_reward,
        }


class Quest(db.Model):
    __tablename__ = 'quests'

    id = db.Column(db.Integer, primary_key=True)
    location_id = db.Column(db.Integer, db.ForeignKey('locations.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    question = db.Column(db.Text, nullable=False)
    correct_answer = db.Column(db.String(500), nullable=False)
    hint = db.Column(db.Text)
    xp_reward = db.Column(db.Integer, default=50)

    location = db.relationship('Location', back_populates='quests')

    def check_answer(self, answer):
        return answer.strip().lower() == self.correct_answer.strip().lower()

    def to_dict(self, include_answer=False):
        d = {
            'id': self.id,
            'location_id': self.location_id,
            'title': self.title,
            'description': self.description,
            'question': self.question,
            'hint': self.hint,
            'xp_reward': self.xp_reward,
        }
        if include_answer:
            d['correct_answer'] = self.correct_answer
        return d


class VisitRecord(db.Model):
    __tablename__ = 'visit_records'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    location_id = db.Column(db.Integer, db.ForeignKey('locations.id'), nullable=False)
    visited_at = db.Column(db.DateTime, default=datetime.utcnow)
    xp_awarded = db.Column(db.Integer, default=30)

    location = db.relationship('Location', back_populates='visit_records')

    __table_args__ = (
        db.UniqueConstraint('user_id', 'location_id', name='uq_user_location'),
    )


class UserArtifact(db.Model):
    __tablename__ = 'user_artifacts'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    artifact_id = db.Column(db.Integer, db.ForeignKey('artifacts.id'), nullable=False)
    collected_at = db.Column(db.DateTime, default=datetime.utcnow)

    artifact = db.relationship('Artifact')

    __table_args__ = (
        db.UniqueConstraint('user_id', 'artifact_id', name='uq_user_artifact'),
    )


class UserQuest(db.Model):
    __tablename__ = 'user_quests'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    quest_id = db.Column(db.Integer, db.ForeignKey('quests.id'), nullable=False)
    completed_at = db.Column(db.DateTime, default=datetime.utcnow)

    quest = db.relationship('Quest')

    __table_args__ = (
        db.UniqueConstraint('user_id', 'quest_id', name='uq_user_quest'),
    )


class Postcard(db.Model):
    __tablename__ = 'postcards'

    id = db.Column(db.Integer, primary_key=True)
    location_id = db.Column(db.Integer, db.ForeignKey('locations.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    image_url = db.Column(db.String(500))
    description = db.Column(db.Text)

    location = db.relationship('Location', back_populates='postcards')

    def to_dict(self):
        return {
            'id': self.id,
            'location_id': self.location_id,
            'title': self.title,
            'image_url': self.image_url,
            'description': self.description,
        }


class UserPostcard(db.Model):
    __tablename__ = 'user_postcards'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    postcard_id = db.Column(db.Integer, db.ForeignKey('postcards.id'), nullable=False)
    received_at = db.Column(db.DateTime, default=datetime.utcnow)

    postcard = db.relationship('Postcard')

    __table_args__ = (
        db.UniqueConstraint('user_id', 'postcard_id', name='uq_user_postcard'),
    )


class Achievement(db.Model):
    __tablename__ = 'achievements'

    id = db.Column(db.Integer, primary_key=True)
    key = db.Column(db.String(100), unique=True, nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    icon = db.Column(db.String(10))

    def to_dict(self):
        return {
            'id': self.id,
            'key': self.key,
            'title': self.title,
            'description': self.description,
            'icon': self.icon,
        }


class UserAchievement(db.Model):
    __tablename__ = 'user_achievements'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    achievement_id = db.Column(db.Integer, db.ForeignKey('achievements.id'), nullable=False)
    unlocked_at = db.Column(db.DateTime, default=datetime.utcnow)

    achievement = db.relationship('Achievement')

    __table_args__ = (
        db.UniqueConstraint('user_id', 'achievement_id', name='uq_user_achievement'),
    )
