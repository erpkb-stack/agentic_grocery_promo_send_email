from flask import Blueprint, request, jsonify
from app import db
from app.models import Customer
import pandas as pd, io

customers_bp = Blueprint("customers", __name__)


@customers_bp.route("/", methods=["GET"])
def list_customers():
    customers = Customer.query.order_by(Customer.created_at.desc()).all()
    return jsonify([c.to_dict() for c in customers])


@customers_bp.route("/", methods=["POST"])
def create_customer():
    c = Customer(**request.json)
    db.session.add(c)
    db.session.commit()
    return jsonify(c.to_dict()), 201


@customers_bp.route("/<int:cid>/unsubscribe", methods=["PUT"])
def unsubscribe(cid):
    c = Customer.query.get_or_404(cid)
    c.subscribed = False
    db.session.commit()
    return jsonify({"unsubscribed": cid})


@customers_bp.route("/import", methods=["POST"])
def import_csv():
    file = request.files.get("file")
    if not file:
        return jsonify({"error": "No file"}), 400
    df = pd.read_csv(io.StringIO(file.read().decode("utf-8")))
    added = 0
    for _, row in df.iterrows():
        if not Customer.query.filter_by(email=row.get("email")).first():
            db.session.add(Customer(**row.to_dict()))
            added += 1
    db.session.commit()
    return jsonify({"imported": added})
