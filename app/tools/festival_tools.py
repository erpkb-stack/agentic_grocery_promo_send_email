"""
Festival calendar tools for the AI agent.
"""
from datetime import date, timedelta
from app.models import FestivalCalendar


def get_upcoming_festivals(days_ahead: int = 21) -> list:
    """Returns Indian festivals within the next N days."""
    today = date.today()
    cutoff = today + timedelta(days=days_ahead)
    festivals = FestivalCalendar.query.filter(
        FestivalCalendar.festival_date >= today,
        FestivalCalendar.festival_date <= cutoff
    ).order_by(FestivalCalendar.festival_date.asc()).all()
    return [f.to_dict() for f in festivals]


FESTIVAL_TOOL_DEFINITIONS = [
    {
        "name": "get_upcoming_festivals",
        "description": "Returns upcoming Indian festivals within the next N days with suggested campaign themes, product categories, and email tone. Use this to plan culturally relevant campaigns proactively.",
        "input_schema": {
            "type": "object",
            "properties": {
                "days_ahead": {"type": "integer", "description": "How many days ahead to look", "default": 21}
            },
            "required": []
        }
    }
]

TOOL_FUNCTION_MAP = {
    "get_upcoming_festivals": get_upcoming_festivals,
}
