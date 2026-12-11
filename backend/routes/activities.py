
from flask import (
    Blueprint,
    request,
    jsonify,
    current_app,
    session
)

from models import db, Activity, Section, TrainEntry
from auth_utils import login_required


activities_bp = Blueprint(
    "activities",
    __name__,
    url_prefix="/api/activities"
)


def activity_to_dict(activity):

    result = {
        "id": activity.id,
        "name": activity.name,
        "route": activity.route,
        "day": activity.day,
        "updatedAt": activity.updated_at.isoformat()
        if activity.updated_at else None,
        "sections": []
    }

    for section in activity.sections:

        section_data = {
            "id": section.id,
            "name": section.name,
            "entries": []
        }

        for entry in section.entries:

            section_data["entries"].append({
                "id": entry.id,
                "train": entry.train,
                "time": entry.time,
                "info": entry.info,
                "consist": entry.consist
            })

        result["sections"].append(section_data)

    return result


def get_owned_activity(activity_id):

    return Activity.query.filter_by(
        id=activity_id,
        user_id=session["user_id"]
    ).first()


def replace_activity_data(activity, data):

    activity.name = data.get("name", "").strip()
    activity.route = data.get("route", "").strip()
    activity.day = data.get("day", "")

    activity.sections.clear()

    for section_data in data.get("sections", []):

        section = Section(
            name=section_data.get("name", "").strip()
        )

        for entry_data in section_data.get("entries", []):

            entry = TrainEntry(
                train=entry_data.get("train", ""),
                time=entry_data.get("time", ""),
                info=entry_data.get("info", ""),
                consist=entry_data.get("consist", "")
            )

            section.entries.append(entry)

        activity.sections.append(section)


@activities_bp.route("", methods=["GET"])
@login_required
def get_activities():

    activities = Activity.query.filter_by(
        user_id=session["user_id"]
    ).order_by(
        Activity.updated_at.desc()
    ).all()

    return jsonify([
        activity_to_dict(activity)
        for activity in activities
    ])


@activities_bp.route("", methods=["POST"])
@login_required
def create_activity():

    data = request.get_json(silent=True) or {}

    name = data.get("name", "")

    if not isinstance(name, str) or not name.strip():
        return jsonify({
            "error": "Activity name is required."
        }), 400

    activity = Activity(
        user_id=session["user_id"]
    )

    try:
        replace_activity_data(activity, data)

        db.session.add(activity)
        db.session.commit()

        return jsonify(
            activity_to_dict(activity)
        ), 201

    except Exception:

        db.session.rollback()

        current_app.logger.exception(
            "Activity creation failed"
        )

        return jsonify({
            "error": "Could not create activity."
        }), 500


@activities_bp.route("/<int:activity_id>", methods=["GET"])
@login_required
def get_activity(activity_id):

    activity = get_owned_activity(activity_id)

    if not activity:
        return jsonify({
            "error": "Activity not found."
        }), 404

    return jsonify(
        activity_to_dict(activity)
    )


@activities_bp.route("/<int:activity_id>", methods=["PUT"])
@login_required
def update_activity(activity_id):

    activity = get_owned_activity(activity_id)

    if not activity:
        return jsonify({
            "error": "Activity not found."
        }), 404

    data = request.get_json(silent=True) or {}

    name = data.get("name", "")

    if not isinstance(name, str) or not name.strip():
        return jsonify({
            "error": "Activity name is required."
        }), 400

    try:
        replace_activity_data(activity, data)

        db.session.commit()

        return jsonify(
            activity_to_dict(activity)
        )

    except Exception:

        db.session.rollback()

        current_app.logger.exception(
            "Activity update failed"
        )

        return jsonify({
            "error": "Could not update activity."
        }), 500


@activities_bp.route("/<int:activity_id>", methods=["DELETE"])
@login_required
def delete_activity(activity_id):

    activity = get_owned_activity(activity_id)

    if not activity:
        return jsonify({
            "error": "Activity not found."
        }), 404

    try:
        db.session.delete(activity)
        db.session.commit()

        return jsonify({
            "message": "Activity deleted successfully."
        })

    except Exception:

        db.session.rollback()

        current_app.logger.exception(
            "Activity deletion failed"
        )

        return jsonify({
            "error": "Could not delete activity."
        }), 500
