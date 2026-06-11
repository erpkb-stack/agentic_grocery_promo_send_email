from flask import Blueprint, request, jsonify
from app import db
from app.models import Product
import pandas as pd, io

products_bp = Blueprint("products", __name__)


@products_bp.route("/", methods=["GET"])
def list_products():
    category = request.args.get("category")
    q = Product.query.filter(Product.is_active == True)
    if category:
        q = q.filter(Product.category == category)
    return jsonify([p.to_dict() for p in q.order_by(Product.name).all()])


@products_bp.route("/", methods=["POST"])
def create_product():
    data = request.json
    p = Product(**data)
    db.session.add(p)
    db.session.commit()
    return jsonify(p.to_dict()), 201


@products_bp.route("/<int:pid>", methods=["PUT"])
def update_product(pid):
    p = Product.query.get_or_404(pid)
    for k, v in request.json.items():
        setattr(p, k, v)
    db.session.commit()
    return jsonify(p.to_dict())


@products_bp.route("/<int:pid>", methods=["DELETE"])
def delete_product(pid):
    p = Product.query.get_or_404(pid)
    p.is_active = False
    db.session.commit()
    return jsonify({"deleted": pid})


@products_bp.route("/import", methods=["POST"])
def import_csv():
    file = request.files.get("file")
    if not file:
        return jsonify({"error": "No file uploaded"}), 400
    df = pd.read_csv(io.StringIO(file.read().decode("utf-8")))
    added = 0
    for _, row in df.iterrows():
        p = Product(**row.to_dict())
        db.session.add(p)
        added += 1
    db.session.commit()
    return jsonify({"imported": added})


@products_bp.route("/categories", methods=["GET"])
def categories():
    cats = [
        "Rice & Grains", "Lentils & Pulses", "Spices & Masalas",
        "Flours & Rava", "Snacks", "Pickles & Chutneys", "Frozen Foods",
        "Fresh Vegetables", "Dairy", "Beverages", "Puja Items", "Personal Care",
    ]
    return jsonify(cats)
