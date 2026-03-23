from __future__ import annotations

from sqlalchemy import CheckConstraint, UniqueConstraint

from app.extensions import db


course_lecturers = db.Table(
    "course_lecturers",
    db.Column("id", db.Integer, primary_key=True),
    db.Column(
        "course_version_id",
        db.Integer,
        db.ForeignKey("course_versions.id", ondelete="CASCADE"),
        nullable=False,
    ),
    db.Column(
        "lecturer_id",
        db.Integer,
        db.ForeignKey("lecturers.id", ondelete="CASCADE"),
        nullable=False,
    ),
    UniqueConstraint("course_version_id", "lecturer_id", name="uq_course_version_lecturer"),
)


course_prerequisites = db.Table(
    "course_prerequisites",
    db.Column("id", db.Integer, primary_key=True),
    db.Column(
        "course_id",
        db.Integer,
        db.ForeignKey("courses.id", ondelete="CASCADE"),
        nullable=False,
    ),
    db.Column(
        "prerequisite_course_id",
        db.Integer,
        db.ForeignKey("courses.id", ondelete="CASCADE"),
        nullable=False,
    ),
    CheckConstraint("course_id <> prerequisite_course_id", name="ck_course_not_self_prerequisite"),
    UniqueConstraint("course_id", "prerequisite_course_id", name="uq_course_prerequisite"),
)
