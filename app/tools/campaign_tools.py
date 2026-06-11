"""
Campaign and promotion tools for the AI agent.
"""
import random, string
from datetime import datetime, timedelta
from app import db
from app.models import EmailCampaign, Promotion, PromotionProduct, AgentLog


def create_promotion(
    title: str,
    discount_type: str,
    discount_value: float,
    product_ids: list,
    start_date: str,
    end_date: str,
    promo_code: str = None,
    min_order_amount: float = 0,
) -> dict:
    """Agent creates a promotion autonomously."""
    if not promo_code:
        promo_code = "AI" + "".join(random.choices(string.ascii_uppercase + string.digits, k=6))

    promo = Promotion(
        title=title,
        promo_code=promo_code,
        discount_type=discount_type,
        discount_value=discount_value,
        start_date=datetime.fromisoformat(start_date),
        end_date=datetime.fromisoformat(end_date),
        min_order_amount=min_order_amount,
        applies_to="product" if product_ids else "all",
        is_active=True,
        ai_generated=True,
    )
    db.session.add(promo)
    db.session.flush()

    for pid in product_ids:
        db.session.add(PromotionProduct(promotion_id=promo.id, product_id=pid))

    db.session.commit()
    return {"promotion_id": promo.id, "promo_code": promo_code, "title": title}


def schedule_campaign(
    name: str,
    subject: str,
    promotion_id: int,
    email_body: str,
    send_datetime: str,
    audience_segment: str = "all",
    template_name: str = "weekly_deals",
) -> dict:
    """Agent creates and schedules a campaign."""
    campaign = EmailCampaign(
        name=name,
        subject=subject,
        promotion_id=promotion_id,
        template_name=template_name,
        email_body=email_body,
        scheduled_at=datetime.fromisoformat(send_datetime),
        target_audience=audience_segment,
        status="scheduled",
        ai_generated=True,
    )
    db.session.add(campaign)
    db.session.commit()
    return {"campaign_id": campaign.id, "scheduled_at": send_datetime, "status": "scheduled"}


def get_campaign_performance(campaign_id: int) -> dict:
    """Returns performance metrics for a past campaign."""
    campaign = EmailCampaign.query.get(campaign_id)
    if not campaign:
        return {"error": "Campaign not found"}
    open_rate = (
        round((campaign.total_opened / campaign.total_sent) * 100, 1)
        if campaign.total_sent > 0 else 0
    )
    return {
        "campaign_id": campaign_id,
        "name": campaign.name,
        "subject": campaign.subject,
        "total_sent": campaign.total_sent,
        "total_opened": campaign.total_opened,
        "open_rate_pct": open_rate,
        "template": campaign.template_name,
        "audience": campaign.target_audience,
        "sent_at": str(campaign.sent_at),
    }


def generate_email_content(
    template_type: str,
    product_names: list,
    promo_title: str,
    promo_code: str,
    tone: str = "celebratory",
    festival_name: str = None,
) -> dict:
    """
    Stub — actual content generation is done by the agent itself.
    Returns a placeholder; the agent writes real copy inline.
    """
    return {
        "template_type": template_type,
        "festival": festival_name,
        "products_highlighted": product_names,
        "promo": promo_title,
        "promo_code": promo_code,
        "tone": tone,
        "note": "Agent should write subject line and full email body as part of its reasoning.",
    }


CAMPAIGN_TOOL_DEFINITIONS = [
    {
        "name": "create_promotion",
        "description": "Autonomously creates a promotion in the database with specified products and discount. Always check margins before calling — never go below 10% margin.",
        "input_schema": {
            "type": "object",
            "properties": {
                "title": {"type": "string"},
                "discount_type": {"type": "string", "enum": ["percent", "flat"]},
                "discount_value": {"type": "number"},
                "product_ids": {"type": "array", "items": {"type": "integer"}},
                "start_date": {"type": "string", "description": "ISO format: 2025-10-20"},
                "end_date": {"type": "string"},
                "promo_code": {"type": "string", "description": "Optional — auto-generated if omitted"},
                "min_order_amount": {"type": "number", "default": 0},
            },
            "required": ["title", "discount_type", "discount_value", "product_ids", "start_date", "end_date"]
        }
    },
    {
        "name": "schedule_campaign",
        "description": "Creates and schedules an email campaign for a given promotion and audience.",
        "input_schema": {
            "type": "object",
            "properties": {
                "name": {"type": "string"},
                "subject": {"type": "string", "description": "Email subject line"},
                "promotion_id": {"type": "integer"},
                "email_body": {"type": "string", "description": "Full HTML email body"},
                "send_datetime": {"type": "string", "description": "ISO format datetime"},
                "audience_segment": {"type": "string", "default": "all"},
                "template_name": {"type": "string", "default": "weekly_deals"},
            },
            "required": ["name", "subject", "promotion_id", "email_body", "send_datetime"]
        }
    },
    {
        "name": "get_campaign_performance",
        "description": "Returns open rate and performance stats for a past campaign. Use before creating a new campaign to learn what worked.",
        "input_schema": {
            "type": "object",
            "properties": {
                "campaign_id": {"type": "integer"}
            },
            "required": ["campaign_id"]
        }
    },
    {
        "name": "generate_email_content",
        "description": "Signals the agent to write culturally appropriate email subject and body copy for a campaign.",
        "input_schema": {
            "type": "object",
            "properties": {
                "template_type": {"type": "string", "enum": ["weekly_deals", "festival_special", "new_arrivals", "clearance", "reorder_reminder"]},
                "product_names": {"type": "array", "items": {"type": "string"}},
                "promo_title": {"type": "string"},
                "promo_code": {"type": "string"},
                "tone": {"type": "string", "enum": ["celebratory", "urgent", "warm", "informative"]},
                "festival_name": {"type": "string", "description": "Festival name if applicable"}
            },
            "required": ["template_type", "product_names", "promo_title", "promo_code"]
        }
    },
]

TOOL_FUNCTION_MAP = {
    "create_promotion": create_promotion,
    "schedule_campaign": schedule_campaign,
    "get_campaign_performance": get_campaign_performance,
    "generate_email_content": generate_email_content,
}
