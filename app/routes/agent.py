from flask import Blueprint, request, jsonify
from app.models import AgentRun, AgentLog, AIRecommendation
from app.services.agent_service import GroceryPromoAgent

agent_bp = Blueprint("agent", __name__)


@agent_bp.route("/run", methods=["POST"])
def run_agent():
    """Trigger a full autonomous agent run."""
    agent = GroceryPromoAgent()
    result = agent.run_autonomous_campaign(triggered_by="admin")
    return jsonify(result)


@agent_bp.route("/runs", methods=["GET"])
def list_runs():
    runs = AgentRun.query.order_by(AgentRun.started_at.desc()).limit(20).all()
    return jsonify([r.to_dict() for r in runs])


@agent_bp.route("/runs/<run_id>", methods=["GET"])
def run_detail(run_id):
    run = AgentRun.query.filter_by(run_id=run_id).first_or_404()
    logs = AgentLog.query.filter_by(run_id=run_id).order_by(AgentLog.step_number).all()
    return jsonify({
        "run": run.to_dict(),
        "steps": [
            {
                "step": l.step_number,
                "tool": l.tool_name,
                "input": l.tool_input,
                "output": l.tool_output,
                "reasoning": l.reasoning_text,
            }
            for l in logs
        ],
    })


@agent_bp.route("/suggest", methods=["POST"])
def suggest():
    """Co-pilot: get AI suggestions for an admin intent."""
    data = request.json
    intent = data.get("intent", "")
    if not intent:
        return jsonify({"error": "intent required"}), 400
    agent = GroceryPromoAgent()
    result = agent.suggest_campaign(intent)
    return jsonify(result)


@agent_bp.route("/analyze/<int:campaign_id>", methods=["GET"])
def analyze(campaign_id):
    agent = GroceryPromoAgent()
    analysis = agent.analyze_campaign_results(campaign_id)
    return jsonify({"analysis": analysis})


@agent_bp.route("/recommendations", methods=["GET"])
def recommendations():
    recs = AIRecommendation.query.filter(
        AIRecommendation.accepted_by_admin == None
    ).order_by(AIRecommendation.created_at.desc()).all()
    return jsonify([r.to_dict() for r in recs])


@agent_bp.route("/recommendations/<int:rid>/accept", methods=["POST"])
def accept_rec(rid):
    rec = AIRecommendation.query.get_or_404(rid)
    rec.accepted_by_admin = True
    from app import db
    db.session.commit()
    return jsonify({"accepted": rid})


@agent_bp.route("/recommendations/<int:rid>/reject", methods=["POST"])
def reject_rec(rid):
    rec = AIRecommendation.query.get_or_404(rid)
    rec.accepted_by_admin = False
    from app import db
    db.session.commit()
    return jsonify({"rejected": rid})
