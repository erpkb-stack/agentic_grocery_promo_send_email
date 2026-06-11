from flask import Blueprint, render_template, jsonify
from app.models import EmailCampaign, Customer, Promotion, AgentRun, AIRecommendation, Product, AgentLog

admin_bp = Blueprint("admin", __name__)


@admin_bp.route("/")
def dashboard():
    stats = {
        "total_customers": Customer.query.filter(Customer.subscribed == True).count(),
        "active_promotions": Promotion.query.filter(Promotion.is_active == True).count(),
        "campaigns_this_month": EmailCampaign.query.filter(
            EmailCampaign.status == "sent"
        ).count(),
        "pending_ai_recommendations": AIRecommendation.query.filter(
            AIRecommendation.accepted_by_admin == None
        ).count(),
    }
    recent_campaigns = EmailCampaign.query.order_by(
        EmailCampaign.created_at.desc()
    ).limit(5).all()
    agent_runs = AgentRun.query.order_by(AgentRun.started_at.desc()).limit(3).all()
    return render_template(
        "admin/dashboard.html",
        stats=stats,
        recent_campaigns=recent_campaigns,
        agent_runs=agent_runs,
    )


# ── Page routes ────────────────────────────────────────────

@admin_bp.route("/campaigns")
def campaigns_page():
    campaigns = EmailCampaign.query.order_by(EmailCampaign.created_at.desc()).all()
    promotions = Promotion.query.filter(Promotion.is_active == True).all()
    return render_template("admin/campaigns.html", campaigns=campaigns, promotions=promotions)


@admin_bp.route("/campaigns/new")
def new_campaign():
    promotions = Promotion.query.filter(Promotion.is_active == True).all()
    return render_template("admin/campaign_form.html", promotions=promotions)


@admin_bp.route("/promotions")
def promotions_page():
    promotions = Promotion.query.order_by(Promotion.created_at.desc()).all()
    return render_template("admin/promotions.html", promotions=promotions)


@admin_bp.route("/promotions/new")
def new_promotion():
    products = Product.query.filter(Product.is_active == True).order_by(Product.category, Product.name).all()
    categories = sorted(set(p.category for p in products))
    return render_template("admin/promotion_form.html", products=products, categories=categories)


@admin_bp.route("/products")
def products_page():
    products = Product.query.filter(Product.is_active == True).order_by(Product.category, Product.name).all()
    categories = sorted(set(p.category for p in products))
    return render_template("admin/products.html", products=products, categories=categories)


@admin_bp.route("/products/new")
def new_product():
    categories = [
        "Rice & Grains", "Lentils & Pulses", "Spices & Masalas",
        "Flours & Rava", "Snacks", "Pickles & Chutneys", "Frozen Foods",
        "Fresh Vegetables", "Dairy", "Beverages", "Puja Items", "Personal Care",
    ]
    return render_template("admin/product_form.html", categories=categories)


@admin_bp.route("/customers")
def customers_page():
    customers = Customer.query.order_by(Customer.created_at.desc()).all()
    return render_template("admin/customers.html", customers=customers)


@admin_bp.route("/agent")
def agent_page():
    runs = AgentRun.query.order_by(AgentRun.started_at.desc()).limit(20).all()
    recommendations = AIRecommendation.query.filter(
        AIRecommendation.accepted_by_admin == None
    ).order_by(AIRecommendation.created_at.desc()).all()
    return render_template("admin/agent.html", runs=runs, recommendations=recommendations)


@admin_bp.route("/agent/run/<run_id>")
def agent_run_detail(run_id):
    run = AgentRun.query.filter_by(run_id=run_id).first_or_404()
    logs = AgentLog.query.filter_by(run_id=run_id).order_by(AgentLog.step_number).all()
    return render_template("admin/agent_run.html", run=run, logs=logs)


@admin_bp.route("/analytics")
def analytics_page():
    campaigns = EmailCampaign.query.filter(EmailCampaign.status == "sent").order_by(EmailCampaign.sent_at.desc()).all()
    return render_template("admin/analytics.html", campaigns=campaigns)
