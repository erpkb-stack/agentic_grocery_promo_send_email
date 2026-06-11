from flask import Blueprint, request, jsonify
from app import db
from app.models import EmailCampaign
from app.services.email_service import send_campaign

campaigns_bp = Blueprint("campaigns", __name__)


@campaigns_bp.route("/", methods=["GET"])
def list_campaigns():
    campaigns = EmailCampaign.query.order_by(EmailCampaign.created_at.desc()).all()
    return jsonify([c.to_dict() for c in campaigns])


@campaigns_bp.route("/", methods=["POST"])
def create_campaign():
    data = request.json
    c = EmailCampaign(**data)
    db.session.add(c)
    db.session.commit()
    return jsonify(c.to_dict()), 201


@campaigns_bp.route("/<int:cid>/send", methods=["POST"])
def send_now(cid):
    result = send_campaign(cid)
    return jsonify(result)


@campaigns_bp.route("/<int:cid>/schedule", methods=["POST"])
def schedule(cid):
    data = request.json
    c = EmailCampaign.query.get_or_404(cid)
    c.scheduled_at = data.get("send_datetime")
    c.status = "scheduled"
    db.session.commit()
    return jsonify({"scheduled": cid, "at": data.get("send_datetime")})


@campaigns_bp.route("/<int:cid>/stats", methods=["GET"])
def stats(cid):
    c = EmailCampaign.query.get_or_404(cid)
    open_rate = round((c.total_opened / c.total_sent) * 100, 1) if c.total_sent else 0
    return jsonify({
        "campaign_id": cid,
        "total_sent": c.total_sent,
        "total_opened": c.total_opened,
        "open_rate_pct": open_rate,
        "status": c.status,
    })
