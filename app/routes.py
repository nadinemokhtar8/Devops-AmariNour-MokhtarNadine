from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, abort
from .models import Incident
from . import db
from datetime import datetime, timezone


def now_utc():
    return datetime.now(timezone.utc).replace(tzinfo=None)

main = Blueprint("main", __name__)


# ─────────────────────────── Dashboard ───────────────────────────

@main.route("/")
def index():
    """Dashboard with incident statistics."""
    total = Incident.query.count()
    open_count = Incident.query.filter_by(status="open").count()
    in_progress_count = Incident.query.filter_by(status="in_progress").count()
    resolved_count = Incident.query.filter_by(status="resolved").count()
    critical_count = Incident.query.filter_by(priority="critical").count()
    high_count = Incident.query.filter_by(priority="high").count()

    recent = (
        Incident.query.order_by(Incident.created_at.desc()).limit(5).all()
    )

    stats = {
        "total": total,
        "open": open_count,
        "in_progress": in_progress_count,
        "resolved": resolved_count,
        "critical": critical_count,
        "high": high_count,
    }
    return render_template("index.html", stats=stats, recent_incidents=recent)


# ─────────────────────────── List ────────────────────────────────

@main.route("/incidents")
def list_incidents():
    """Display all incidents with optional search/filter."""
    query = Incident.query

    search = request.args.get("search", "").strip()
    priority_filter = request.args.get("priority", "")
    status_filter = request.args.get("status", "")

    if search:
        query = query.filter(
            (Incident.title.ilike(f"%{search}%")) |
            (Incident.description.ilike(f"%{search}%")) |
            (Incident.service.ilike(f"%{search}%"))
        )
    if priority_filter:
        query = query.filter_by(priority=priority_filter)
    if status_filter:
        query = query.filter_by(status=status_filter)

    incidents = query.order_by(Incident.created_at.desc()).all()

    return render_template(
        "list.html",
        incidents=incidents,
        search=search,
        priority_filter=priority_filter,
        status_filter=status_filter,
        priorities=Incident.PRIORITY_CHOICES,
        statuses=Incident.STATUS_CHOICES,
    )


# ─────────────────────────── Create ──────────────────────────────

@main.route("/incidents/new", methods=["GET", "POST"])
def create_incident():
    """Create a new incident."""
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        service = request.form.get("service", "").strip()
        priority = request.form.get("priority", "medium")
        reported_by = request.form.get("reported_by", "").strip()

        errors = []
        if not title:
            errors.append("Le titre est obligatoire.")
        if not description:
            errors.append("La description est obligatoire.")
        if not service:
            errors.append("Le service affecté est obligatoire.")
        if not reported_by:
            errors.append("Le nom du rapporteur est obligatoire.")
        if priority not in Incident.PRIORITY_CHOICES:
            errors.append("Priorité invalide.")

        if errors:
            for err in errors:
                flash(err, "danger")
            return render_template(
                "form.html",
                action="create",
                priorities=Incident.PRIORITY_CHOICES,
                statuses=Incident.STATUS_CHOICES,
                form_data=request.form,
            )

        incident = Incident(
            title=title,
            description=description,
            service=service,
            priority=priority,
            reported_by=reported_by,
            status="open",
        )
        db.session.add(incident)
        db.session.commit()
        flash(f"Incident #{incident.id} créé avec succès.", "success")
        return redirect(url_for("main.view_incident", incident_id=incident.id))

    return render_template(
        "form.html",
        action="create",
        priorities=Incident.PRIORITY_CHOICES,
        statuses=Incident.STATUS_CHOICES,
        form_data={},
    )


# ─────────────────────────── View ────────────────────────────────

@main.route("/incidents/<int:incident_id>")
def view_incident(incident_id):
    """Display incident details."""
    incident = db.session.get(Incident, incident_id) or abort(404)
    return render_template("detail.html", incident=incident)


# ─────────────────────────── Edit ────────────────────────────────

@main.route("/incidents/<int:incident_id>/edit", methods=["GET", "POST"])
def edit_incident(incident_id):
    """Edit an existing incident."""
    incident = db.session.get(Incident, incident_id) or abort(404)

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        service = request.form.get("service", "").strip()
        priority = request.form.get("priority", "medium")
        status = request.form.get("status", "open")
        reported_by = request.form.get("reported_by", "").strip()

        errors = []
        if not title:
            errors.append("Le titre est obligatoire.")
        if not description:
            errors.append("La description est obligatoire.")
        if not service:
            errors.append("Le service affecté est obligatoire.")
        if not reported_by:
            errors.append("Le nom du rapporteur est obligatoire.")
        if priority not in Incident.PRIORITY_CHOICES:
            errors.append("Priorité invalide.")
        if status not in Incident.STATUS_CHOICES:
            errors.append("Statut invalide.")

        if errors:
            for err in errors:
                flash(err, "danger")
            return render_template(
                "form.html",
                action="edit",
                incident=incident,
                priorities=Incident.PRIORITY_CHOICES,
                statuses=Incident.STATUS_CHOICES,
                form_data=request.form,
            )

        incident.title = title
        incident.description = description
        incident.service = service
        incident.priority = priority
        incident.status = status
        incident.reported_by = reported_by
        incident.updated_at = now_utc()
        db.session.commit()
        flash(f"Incident #{incident.id} mis à jour avec succès.", "success")
        return redirect(url_for("main.view_incident", incident_id=incident.id))

    return render_template(
        "form.html",
        action="edit",
        incident=incident,
        priorities=Incident.PRIORITY_CHOICES,
        statuses=Incident.STATUS_CHOICES,
        form_data=incident.__dict__,
    )


# ─────────────────────────── Delete ──────────────────────────────

@main.route("/incidents/<int:incident_id>/delete", methods=["POST"])
def delete_incident(incident_id):
    """Delete an incident."""
    incident = db.session.get(Incident, incident_id) or abort(404)
    incident_id_str = incident.id
    db.session.delete(incident)
    db.session.commit()
    flash(f"Incident #{incident_id_str} supprimé.", "warning")
    return redirect(url_for("main.list_incidents"))


# ─────────────────────────── API ─────────────────────────────────

@main.route("/api/incidents", methods=["GET"])
def api_list():
    """REST API: list all incidents as JSON."""
    incidents = Incident.query.order_by(Incident.created_at.desc()).all()
    return jsonify([i.to_dict() for i in incidents])


@main.route("/api/incidents/<int:incident_id>", methods=["GET"])
def api_get(incident_id):
    """REST API: get a single incident."""
    incident = db.session.get(Incident, incident_id) or abort(404)
    return jsonify(incident.to_dict())


@main.route("/api/incidents", methods=["POST"])
def api_create():
    """REST API: create an incident from JSON."""
    data = request.get_json()
    if not data:
        return jsonify({"error": "No JSON body provided"}), 400

    required = ["title", "description", "service", "reported_by"]
    missing = [f for f in required if not data.get(f)]
    if missing:
        return jsonify({"error": f"Missing fields: {', '.join(missing)}"}), 400

    priority = data.get("priority", "medium")
    if priority not in Incident.PRIORITY_CHOICES:
        return jsonify({"error": f"Invalid priority. Choose from {Incident.PRIORITY_CHOICES}"}), 400

    incident = Incident(
        title=data["title"],
        description=data["description"],
        service=data["service"],
        reported_by=data["reported_by"],
        priority=priority,
        status="open",
    )
    db.session.add(incident)
    db.session.commit()
    return jsonify(incident.to_dict()), 201


@main.route("/api/incidents/<int:incident_id>", methods=["PUT"])
def api_update(incident_id):
    """REST API: update an incident."""
    incident = db.session.get(Incident, incident_id) or abort(404)
    data = request.get_json()
    if not data:
        return jsonify({"error": "No JSON body provided"}), 400

    if "title" in data:
        incident.title = data["title"]
    if "description" in data:
        incident.description = data["description"]
    if "service" in data:
        incident.service = data["service"]
    if "reported_by" in data:
        incident.reported_by = data["reported_by"]
    if "priority" in data:
        if data["priority"] not in Incident.PRIORITY_CHOICES:
            return jsonify({"error": "Invalid priority"}), 400
        incident.priority = data["priority"]
    if "status" in data:
        if data["status"] not in Incident.STATUS_CHOICES:
            return jsonify({"error": "Invalid status"}), 400
        incident.status = data["status"]

    incident.updated_at = now_utc()
    db.session.commit()
    return jsonify(incident.to_dict())


@main.route("/api/incidents/<int:incident_id>", methods=["DELETE"])
def api_delete(incident_id):
    """REST API: delete an incident."""
    incident = db.session.get(Incident, incident_id) or abort(404)
    db.session.delete(incident)
    db.session.commit()
    return jsonify({"message": f"Incident {incident_id} deleted"}), 200


# ─────────────────────────── Health ──────────────────────────────

@main.route("/health")
def health():
    """Health check endpoint for Docker/CI."""
    return jsonify({"status": "ok", "service": "incident-manager"}), 200
