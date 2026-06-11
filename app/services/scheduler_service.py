"""
APScheduler-based campaign scheduler.
"""
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from datetime import datetime
import os


scheduler = BackgroundScheduler()


def check_and_send_scheduled_campaigns():
    """Called every 15 min — sends campaigns whose scheduled_at has passed."""
    from app import create_app
    from app.models import EmailCampaign
    from app.services.email_service import send_campaign
    from app import db

    app = create_app()
    with app.app_context():
        due = EmailCampaign.query.filter(
            EmailCampaign.status == "scheduled",
            EmailCampaign.scheduled_at <= datetime.utcnow(),
        ).all()
        for campaign in due:
            send_campaign(campaign.id)


def run_weekly_agent():
    """Triggers the autonomous agent on the configured schedule."""
    from app import create_app
    from app.services.agent_service import GroceryPromoAgent

    app = create_app()
    with app.app_context():
        agent = GroceryPromoAgent()
        agent.run_autonomous_campaign(triggered_by="cron")


def start_scheduler():
    cron_day = os.getenv("AGENT_CRON_DAY", "monday")
    cron_hour = int(os.getenv("AGENT_CRON_HOUR", "6"))

    # Check for due campaigns every 15 minutes
    scheduler.add_job(
        check_and_send_scheduled_campaigns,
        trigger="interval",
        minutes=15,
        id="campaign_sender",
    )

    # Run AI agent on configured schedule
    scheduler.add_job(
        run_weekly_agent,
        trigger=CronTrigger(day_of_week=cron_day[:3], hour=cron_hour, minute=0),
        id="weekly_agent",
    )

    if not scheduler.running:
        scheduler.start()
