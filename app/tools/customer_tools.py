"""
Customer segmentation tools for the AI agent.
"""
from datetime import datetime, timedelta
from app.models import Customer


def get_customer_segments(segment_type: str = "all") -> dict:
    """
    Returns customer groups.
    segment_type: all | delivery | pickup | churned | zip_<zipcode>
    """
    base = Customer.query.filter(Customer.subscribed == True)

    if segment_type == "delivery":
        customers = base.filter(Customer.order_preference.in_(["delivery", "both"])).all()
    elif segment_type == "pickup":
        customers = base.filter(Customer.order_preference.in_(["pickup", "both"])).all()
    elif segment_type == "churned":
        cutoff = datetime.utcnow() - timedelta(days=60)
        customers = base.filter(
            (Customer.last_order_date < cutoff) | (Customer.last_order_date == None)
        ).all()
    elif segment_type.startswith("zip_"):
        zip_code = segment_type.split("_", 1)[1]
        customers = base.filter(Customer.zip_code == zip_code).all()
    else:
        customers = base.all()

    return {
        "segment": segment_type,
        "count": len(customers),
        "emails": [c.email for c in customers],
        "sample": [{"name": c.first_name, "email": c.email, "language": c.preferred_language} for c in customers[:5]]
    }


CUSTOMER_TOOL_DEFINITIONS = [
    {
        "name": "get_customer_segments",
        "description": "Returns customer groups by segment type. Use to target the right audience for a campaign. Segment types: all, delivery, pickup, churned, zip_<zipcode>.",
        "input_schema": {
            "type": "object",
            "properties": {
                "segment_type": {
                    "type": "string",
                    "description": "Segment: all | delivery | pickup | churned | zip_78664",
                    "default": "all"
                }
            },
            "required": []
        }
    }
]

TOOL_FUNCTION_MAP = {
    "get_customer_segments": get_customer_segments,
}
