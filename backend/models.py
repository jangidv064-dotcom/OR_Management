
from datetime import datetime

from flask_sqlalchemy import SQLAlchemy


db = SQLAlchemy()


class User(db.Model):

    __tablename__ = "users"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    name = db.Column(
        db.String(100),
        nullable=False
    )

    email = db.Column(
        db.String(255),
        unique=True,
        nullable=False,
        index=True
    )

    date_of_birth = db.Column(
        db.Date,
        nullable=True
    )

    age_confirmed = db.Column(
        db.Boolean,
        nullable=False,
        default=False
    )

    age_confirmed_at = db.Column(
        db.DateTime,
        nullable=True
    )

    terms_accepted = db.Column(
        db.Boolean,
        nullable=False,
        default=False
    )

    privacy_accepted = db.Column(
        db.Boolean,
        nullable=False,
        default=False
    )

    terms_accepted_at = db.Column(
        db.DateTime,
        nullable=True
    )

    privacy_accepted_at = db.Column(
        db.DateTime,
        nullable=True
    )

    password_hash = db.Column(
        db.String(255),
        nullable=False
    )

    is_admin = db.Column(
        db.Boolean,
        nullable=False,
        default=False
    )

    approval_status = db.Column(
        db.String(20),
        nullable=False,
        default="pending"
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    activities = db.relationship(
        "Activity",
        backref="owner",
        cascade="all, delete-orphan"
    )


class Activity(db.Model):

    __tablename__ = "activities"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=True,
        index=True
    )

    name = db.Column(
        db.String(150),
        nullable=False
    )

    route = db.Column(
        db.String(150)
    )

    day = db.Column(
        db.String(20)
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    updated_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )

    sections = db.relationship(
        "Section",
        backref="activity",
        cascade="all, delete-orphan",
        order_by="Section.id"
    )


class Section(db.Model):

    __tablename__ = "sections"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    name = db.Column(
        db.String(120),
        nullable=False
    )

    activity_id = db.Column(
        db.Integer,
        db.ForeignKey("activities.id", ondelete="CASCADE"),
        nullable=False
    )

    entries = db.relationship(
        "TrainEntry",
        backref="section",
        cascade="all, delete-orphan",
        order_by="TrainEntry.id"
    )


class TrainEntry(db.Model):

    __tablename__ = "train_entries"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    train = db.Column(
        db.String(200)
    )

    time = db.Column(
        db.String(150)
    )

    info = db.Column(
        db.Text
    )

    consist = db.Column(
        db.String(200)
    )

    section_id = db.Column(
        db.Integer,
        db.ForeignKey("sections.id", ondelete="CASCADE"),
        nullable=False
    )
