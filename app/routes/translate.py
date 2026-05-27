import time
from flask import Blueprint, request, jsonify
from app.database import db
from app.models.translation import Translation
from app.helpers.auth_helper import login_required
from app.translator.translator import translate_text, available_pairs, available_languages

translate_bp = Blueprint("translate", __name__)


@translate_bp.route("/translate", methods=["POST"])
@login_required
def translate(current_user):
    data = request.get_json()

    if not data:
        return jsonify({"error": "No data provided"}), 400

    text = data.get("text", "").strip()
    source_language = data.get("source_language", "auto")
    target_language = data.get("target_language", "")

    if not text:
        return jsonify({"error": "Text is required"}), 400

    if not target_language:
        return jsonify({"error": "Target language is required"}), 400

    start_time = time.time()

    try:
        result = translate_text(text, source_language, target_language)
    except ValueError as e:
        record = Translation(
            user_id=current_user.id,
            source_text=text,
            source_language=source_language,
            target_language=target_language,
            status="failed",
            error_message=str(e),
            char_count=len(text)
        )
        db.session.add(record)
        db.session.commit()
        return jsonify({"error": str(e)}), 400

    elapsed_ms = round((time.time() - start_time) * 1000, 2)

    record = Translation(
        user_id=current_user.id,
        source_text=text,
        translated_text=result["translated_text"],
        source_language=result["source_language"],
        target_language=target_language,
        detected_language=result["detected_language"],
        engine_used="argostranslate",
        status="success",
        char_count=result["char_count"]
    )
    db.session.add(record)
    db.session.commit()

    return jsonify({
        "id": record.id,
        "source_text": text,
        "translated_text": result["translated_text"],
        "source_language": result["source_language"],
        "target_language": target_language,
        "detected_language": result["detected_language"],
        "char_count": result["char_count"],
        "processing_time_ms": elapsed_ms
    })


@translate_bp.route("/translate/batch", methods=["POST"])
@login_required
def batch_translate(current_user):
    data = request.get_json()

    if not data or "items" not in data:
        return jsonify({"error": "Provide a list of items to translate"}), 400

    items = data["items"]

    if not isinstance(items, list) or len(items) == 0:
        return jsonify({"error": "Items must be a non-empty list"}), 400

    if len(items) > 10:
        return jsonify({"error": "Maximum 10 items allowed per batch"}), 400

    results = []
    successful = 0
    failed = 0

    for item in items:
        text = item.get("text", "").strip()
        source_language = item.get("source_language", "auto")
        target_language = item.get("target_language", "")

        if not text or not target_language:
            results.append({"error": "Text and target_language are required", "status": "failed"})
            failed += 1
            continue

        try:
            result = translate_text(text, source_language, target_language)
            record = Translation(
                user_id=current_user.id,
                source_text=text,
                translated_text=result["translated_text"],
                source_language=result["source_language"],
                target_language=target_language,
                detected_language=result["detected_language"],
                engine_used="argostranslate",
                status="success",
                char_count=result["char_count"]
            )
            db.session.add(record)
            results.append({
                "source_text": text,
                "translated_text": result["translated_text"],
                "source_language": result["source_language"],
                "target_language": target_language,
                "status": "success"
            })
            successful += 1
        except ValueError as e:
            results.append({"source_text": text, "error": str(e), "status": "failed"})
            failed += 1

    db.session.commit()

    return jsonify({
        "total": len(items),
        "successful": successful,
        "failed": failed,
        "results": results
    })


@translate_bp.route("/languages", methods=["GET"])
def languages():
    pairs = [
        {"from": src, "to": tgt}
        for src, tgt in sorted(available_pairs())
    ]
    return jsonify({
        "available_pairs": pairs
    })
