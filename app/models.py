from datetime import datetime
from app import db


class Customer(db.Model):
    __tablename__ = "customers"
    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(200), unique=True, nullable=False)
    phone = db.Column(db.String(20))
    zip_code = db.Column(db.String(10))
    preferred_language = db.Column(db.String(20), default="English")
    order_preference = db.Column(db.String(20), default="both")  # delivery/pickup/both
    subscribed = db.Column(db.Boolean, default=True)
    last_order_date = db.Column(db.DateTime)
    total_orders = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}


class Product(db.Model):
    __tablename__ = "products"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    name_hindi = db.Column(db.String(200))
    category = db.Column(db.String(100), nullable=False)
    subcategory = db.Column(db.String(100))
    sku = db.Column(db.String(50), unique=True)
    unit = db.Column(db.String(20), default="each")  # lb/kg/pack/each
    price = db.Column(db.Numeric(10, 2), nullable=False)
    cost_price = db.Column(db.Numeric(10, 2))
    stock_quantity = db.Column(db.Integer, default=0)
    image_url = db.Column(db.String(500))
    description = db.Column(db.Text)
    festival_tags = db.Column(db.String(500))  # comma-separated
    is_active = db.Column(db.Boolean, default=True)
    ai_recommended = db.Column(db.Boolean, default=False)
    ai_reason = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {c.name: str(getattr(self, c.name)) if hasattr(getattr(self, c.name), '__class__') and getattr(self, c.name).__class__.__name__ == 'Decimal' else getattr(self, c.name) for c in self.__table__.columns}


class Promotion(db.Model):
    __tablename__ = "promotions"
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    promo_code = db.Column(db.String(50), unique=True, nullable=False)
    discount_type = db.Column(db.String(20), nullable=False)  # percent/flat
    discount_value = db.Column(db.Numeric(10, 2), nullable=False)
    start_date = db.Column(db.DateTime, nullable=False)
    end_date = db.Column(db.DateTime, nullable=False)
    min_order_amount = db.Column(db.Numeric(10, 2), default=0)
    applies_to = db.Column(db.String(20), default="all")  # all/category/product
    category_filter = db.Column(db.String(100))
    is_active = db.Column(db.Boolean, default=True)
    ai_generated = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    products = db.relationship("PromotionProduct", backref="promotion", lazy=True)

    def to_dict(self):
        return {c.name: str(getattr(self, c.name)) if hasattr(getattr(self, c.name), '__class__') and getattr(self, c.name).__class__.__name__ == 'Decimal' else getattr(self, c.name) for c in self.__table__.columns}


class PromotionProduct(db.Model):
    __tablename__ = "promotion_products"
    id = db.Column(db.Integer, primary_key=True)
    promotion_id = db.Column(db.Integer, db.ForeignKey("promotions.id"), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey("products.id"), nullable=False)


class EmailCampaign(db.Model):
    __tablename__ = "email_campaigns"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    subject = db.Column(db.String(300), nullable=False)
    promotion_id = db.Column(db.Integer, db.ForeignKey("promotions.id"))
    template_name = db.Column(db.String(100), default="weekly_deals")
    email_body = db.Column(db.Text)
    scheduled_at = db.Column(db.DateTime)
    sent_at = db.Column(db.DateTime)
    status = db.Column(db.String(20), default="draft")  # draft/scheduled/sent/failed
    target_audience = db.Column(db.String(50), default="all")
    total_sent = db.Column(db.Integer, default=0)
    total_opened = db.Column(db.Integer, default=0)
    ai_generated = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}


class CampaignLog(db.Model):
    __tablename__ = "campaign_logs"
    id = db.Column(db.Integer, primary_key=True)
    campaign_id = db.Column(db.Integer, db.ForeignKey("email_campaigns.id"))
    customer_id = db.Column(db.Integer, db.ForeignKey("customers.id"))
    email = db.Column(db.String(200))
    status = db.Column(db.String(20), default="sent")  # sent/failed/bounced
    sent_at = db.Column(db.DateTime, default=datetime.utcnow)
    opened_at = db.Column(db.DateTime)


class Order(db.Model):
    __tablename__ = "orders"
    id = db.Column(db.Integer, primary_key=True)
    customer_id = db.Column(db.Integer, db.ForeignKey("customers.id"))
    order_type = db.Column(db.String(20), nullable=False)  # delivery/pickup
    delivery_address = db.Column(db.Text)
    pickup_time_slot = db.Column(db.String(100))
    total_amount = db.Column(db.Numeric(10, 2))
    promo_code = db.Column(db.String(50))
    discount_applied = db.Column(db.Numeric(10, 2), default=0)
    status = db.Column(db.String(30), default="pending")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class FestivalCalendar(db.Model):
    __tablename__ = "festival_calendar"
    id = db.Column(db.Integer, primary_key=True)
    festival_name = db.Column(db.String(100), nullable=False)
    festival_date = db.Column(db.Date, nullable=False)
    region = db.Column(db.String(100), default="All India")
    suggested_theme = db.Column(db.String(200))
    suggested_category = db.Column(db.String(100))
    email_tone = db.Column(db.String(50), default="celebratory")
    greeting = db.Column(db.String(200))

    def to_dict(self):
        return {c.name: str(getattr(self, c.name)) for c in self.__table__.columns}


class AgentRun(db.Model):
    __tablename__ = "agent_runs"
    id = db.Column(db.Integer, primary_key=True)
    run_id = db.Column(db.String(36), unique=True, nullable=False)
    triggered_by = db.Column(db.String(50), default="admin")  # cron/admin/event
    mode = db.Column(db.String(20), default="copilot")
    status = db.Column(db.String(20), default="running")
    final_summary = db.Column(db.Text)
    campaigns_created = db.Column(db.Integer, default=0)
    total_tokens_used = db.Column(db.Integer, default=0)
    started_at = db.Column(db.DateTime, default=datetime.utcnow)
    ended_at = db.Column(db.DateTime)

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}


class AgentLog(db.Model):
    __tablename__ = "agent_logs"
    id = db.Column(db.Integer, primary_key=True)
    run_id = db.Column(db.String(36))
    tool_name = db.Column(db.String(100))
    tool_input = db.Column(db.JSON)
    tool_output = db.Column(db.JSON)
    reasoning_text = db.Column(db.Text)
    step_number = db.Column(db.Integer)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class AIRecommendation(db.Model):
    __tablename__ = "ai_recommendations"
    id = db.Column(db.Integer, primary_key=True)
    recommendation_type = db.Column(db.String(50))  # promotion/timing/segment/subject_line
    content = db.Column(db.JSON)
    confidence_score = db.Column(db.Float)
    accepted_by_admin = db.Column(db.Boolean)
    campaign_id = db.Column(db.Integer, db.ForeignKey("email_campaigns.id"))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}
