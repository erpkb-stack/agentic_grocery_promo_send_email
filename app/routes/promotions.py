from flask import Blueprint, request, jsonify
from app import db
from app.models import Promotion, PromotionProduct

promotions_bp = Blueprint("promotions", __name__)


@promotions_bp.route("/", methods=["GET"])
def list_promotions():
    promos = Promotion.query.order_by(Promotion.created_at.desc()).all()
    return jsonify([p.to_dict() for p in promos])


@promotions_bp.route("/", methods=["POST"])
def create_promotion():
    data = request.json
    product_ids = data.pop("product_ids", [])
    promo = Promotion(**data)
    db.session.add(promo)
    db.session.flush()
    for pid in product_ids:
        db.session.add(PromotionProduct(promotion_id=promo.id, product_id=pid))
    db.session.commit()
    return jsonify(promo.to_dict()), 201


@promotions_bp.route("/<int:pid>", methods=["PUT"])
def update_promotion(pid):
    promo = Promotion.query.get_or_404(pid)
    for k, v in request.json.items():
        setattr(promo, k, v)
    db.session.commit()
    return jsonify(promo.to_dict())


@promotions_bp.route("/<int:pid>/activate", methods=["POST"])
def activate(pid):
    promo = Promotion.query.get_or_404(pid)
    promo.is_active = True
    db.session.commit()
    return jsonify({"activated": pid})
