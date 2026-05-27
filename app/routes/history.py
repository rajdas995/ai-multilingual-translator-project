from flask import Blueprint, request, jsonify
from app.database import db
from app.models.translation import Translation
from app.helpers.auth_helper import login_required

history_bp = Blueprint("history", __name__)


@history_bp.route("/history", methods=["GET"])
@login_required
def get_history(current_user):
    records = (
        Translation.query
        .filter_by(user_id=current_user.id)
        .order_by(Translation.created_at.desc())
        .limit(50)
        .all()
    )

    return jsonify({
        "translations": [r.to_dict() for r in records]
    })


@history_bp.route("/history/<int:record_id>", methods=["GET"])
@login_required
def get_one(current_user, record_id):
    record = Translation.query.get(record_id)

    if not record:
        return jsonify({"error": "Translation not found"}), 404

    if record.user_id != current_user.id:
        return jsonify({"error": "You do not have permission to view this"}), 403

    return jsonify(record.to_dict())


@history_bp.route("/history/<int:record_id>", methods=["DELETE"])
@login_required
def delete_record(current_user, record_id):
    record = Translation.query.get(record_id)

    if not record:
        return jsonify({"error": "Translation not found"}), 404

    if record.user_id != current_user.id:
        return jsonify({"error": "You do not have permission to delete this"}), 403

    db.session.delete(record)
    db.session.commit()

    return jsonify({"message": "Translation deleted successfully"})
