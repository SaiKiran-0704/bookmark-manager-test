from flask import Flask, render_template, request, redirect, jsonify
from models import db, Bookmark
try:
    from models import EnhancedFeatureEntity
except ImportError:
    EnhancedFeatureEntity = Bookmark

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///bookmarks.db"
db.init_app(app)

with app.app_context():
    db.create_all()


def _serialize_feature(feature):
    res = {"id": feature.id}
    if hasattr(feature, "name"):
        res["name"] = getattr(feature, "name", "")
    if hasattr(feature, "description"):
        res["description"] = getattr(feature, "description", "")
    if hasattr(feature, "enabled"):
        res["enabled"] = getattr(feature, "enabled", True)
    if hasattr(feature, "title"):
        res["title"] = getattr(feature, "title", "")
    if hasattr(feature, "url"):
        res["url"] = getattr(feature, "url", "")
    if hasattr(feature, "priority"):
        res["priority"] = getattr(feature, "priority", 1)

    if "name" in res and "title" not in res:
        res["title"] = res["name"]
    if "title" in res and "name" not in res:
        res["name"] = res["title"]
    if "description" in res and "url" not in res:
        res["url"] = res["description"]
    if "url" in res and "description" not in res:
        res["description"] = res["url"]
    if "enabled" in res and "priority" not in res:
        res["priority"] = 1 if res["enabled"] else 0
    if "priority" in res and "enabled" not in res:
        res["enabled"] = res["priority"] > 0
    return res


@app.route("/")
def index():
    bookmarks = Bookmark.query.order_by(Bookmark.created_at.desc()).all()
    return render_template("index.html", bookmarks=bookmarks)


@app.route("/add", methods=["POST"])
def add_bookmark():
    title = (request.form.get("title") or "").strip()
    url = (request.form.get("url") or "").strip()
    priority_val = request.form.get("priority", 1)
    try:
        priority = int(priority_val)
    except (ValueError, TypeError):
        priority = 1
    if title and url:
        db.session.add(Bookmark(title=title, url=url, priority=priority))
        db.session.commit()
    return redirect("/")


@app.route("/delete/<int:bookmark_id>", methods=["POST"])
def delete_bookmark(bookmark_id):
    bookmark = Bookmark.query.get(bookmark_id)
    if bookmark:
        db.session.delete(bookmark)
        db.session.commit()
    return redirect("/")


@app.route("/update/<int:bookmark_id>", methods=["POST"])
@app.route("/edit/<int:bookmark_id>", methods=["POST"])
def update_bookmark(bookmark_id):
    bookmark = Bookmark.query.get(bookmark_id)
    if bookmark:
        title = (request.form.get("title") or "").strip()
        url = (request.form.get("url") or "").strip()
        priority_val = request.form.get("priority")
        if title:
            bookmark.title = title
        if url:
            bookmark.url = url
        if priority_val is not None:
            try:
                bookmark.priority = int(priority_val)
            except (ValueError, TypeError):
                pass
        db.session.commit()
    return redirect("/")


@app.route("/feature", methods=["GET"])
def handle_get_feature():
    feature_id = request.args.get("id")
    if feature_id and feature_id.isdigit():
        feature = EnhancedFeatureEntity.query.get(int(feature_id))
        if feature:
            return jsonify(_serialize_feature(feature))
    return jsonify({"status": "error", "message": "Feature not found or invalid ID"}), 404


@app.route("/feature", methods=["POST"])
def handle_create_feature():
    data = request.get_json(silent=True) or request.form
    name = (data.get("name") or data.get("title") or "").strip()
    description = (data.get("description") or data.get("url") or "").strip()
    enabled_val = data.get("enabled")
    priority_val = data.get("priority", 1)

    try:
        priority = int(priority_val)
    except (ValueError, TypeError):
        priority = 1

    if enabled_val is not None:
        if isinstance(enabled_val, str):
            enabled = enabled_val.lower() in ("true", "1", "yes", "on")
        else:
            enabled = bool(enabled_val)
    else:
        enabled = True

    if not name or not description:
        return jsonify({"status": "error", "message": "Title and URL are required"}), 400

    kwargs = {}
    if hasattr(EnhancedFeatureEntity, "name"):
        kwargs["name"] = name
    if hasattr(EnhancedFeatureEntity, "description"):
        kwargs["description"] = description
    if hasattr(EnhancedFeatureEntity, "enabled"):
        kwargs["enabled"] = enabled
    if hasattr(EnhancedFeatureEntity, "title"):
        kwargs["title"] = name
    if hasattr(EnhancedFeatureEntity, "url"):
        kwargs["url"] = description
    if hasattr(EnhancedFeatureEntity, "priority"):
        kwargs["priority"] = priority

    feature = EnhancedFeatureEntity(**kwargs)
    db.session.add(feature)
    db.session.commit()
    if request.is_json:
        return jsonify(_serialize_feature(feature)), 201
    return redirect("/")


@app.route("/feature/update/<int:feature_id>", methods=["POST"])
def handle_update_feature(feature_id):
    feature = EnhancedFeatureEntity.query.get(feature_id)
    if not feature:
        return jsonify({"status": "error", "message": "Feature not found"}), 404

    data = request.get_json(silent=True) or request.form
    name = (data.get("name") or data.get("title") or "").strip()
    description = (data.get("description") or data.get("url") or "").strip()
    enabled_val = data.get("enabled")
    priority_val = data.get("priority")

    if name:
        if hasattr(feature, "name"):
            feature.name = name
        if hasattr(feature, "title"):
            feature.title = name
    if description:
        if hasattr(feature, "description"):
            feature.description = description
        if hasattr(feature, "url"):
            feature.url = description
    if enabled_val is not None:
        if isinstance(enabled_val, str):
            enabled = enabled_val.lower() in ("true", "1", "yes", "on")
        else:
            enabled = bool(enabled_val)
        if hasattr(feature, "enabled"):
            feature.enabled = enabled
    if priority_val is not None:
        try:
            priority = int(priority_val)
            if hasattr(feature, "priority"):
                feature.priority = priority
            if hasattr(feature, "enabled") and enabled_val is None:
                feature.enabled = priority > 0
        except (ValueError, TypeError):
            pass

    db.session.commit()
    if request.is_json:
        return jsonify(_serialize_feature(feature))
    return redirect("/")


if __name__ == "__main__":
    app.run(debug=True)
