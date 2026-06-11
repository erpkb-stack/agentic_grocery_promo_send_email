"""
Email sending service using SMTP.
"""
import smtplib, os
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from datetime import datetime
from jinja2 import Environment, FileSystemLoader
from app import db
from app.models import EmailCampaign, CampaignLog, Customer


def send_campaign(campaign_id: int) -> dict:
    """Send an email campaign to its target audience."""
    campaign = EmailCampaign.query.get(campaign_id)
    if not campaign:
        return {"error": "Campaign not found"}

    # Fetch audience
    base = Customer.query.filter(Customer.subscribed == True)
    if campaign.target_audience == "delivery":
        customers = base.filter(Customer.order_preference.in_(["delivery", "both"])).all()
    elif campaign.target_audience == "pickup":
        customers = base.filter(Customer.order_preference.in_(["pickup", "both"])).all()
    else:
        customers = base.all()

    sent, failed = 0, 0
    smtp_host = os.getenv("SMTP_HOST", "smtp.gmail.com")
    smtp_port = int(os.getenv("SMTP_PORT", "587"))
    smtp_user = os.getenv("SMTP_USER", "")
    smtp_pass = os.getenv("SMTP_PASSWORD", "")
    store_name = os.getenv("STORE_NAME", "Spice & Rice Indian Grocery")

    try:
        server = smtplib.SMTP(smtp_host, smtp_port)
        server.starttls()
        server.login(smtp_user, smtp_pass)

        for customer in customers:
            try:
                msg = MIMEMultipart("alternative")
                msg["Subject"] = campaign.subject
                msg["From"] = f"{store_name} <{smtp_user}>"
                msg["To"] = customer.email

                greeting = _get_greeting(customer.preferred_language)
                body = (campaign.email_body or "")
                body = body.replace("{{first_name}}", customer.first_name)
                body = body.replace("{{greeting}}", greeting)

                msg.attach(MIMEText(body, "html"))
                server.sendmail(smtp_user, customer.email, msg.as_string())

                db.session.add(CampaignLog(
                    campaign_id=campaign_id,
                    customer_id=customer.id,
                    email=customer.email,
                    status="sent",
                    sent_at=datetime.utcnow(),
                ))
                sent += 1
            except Exception:
                db.session.add(CampaignLog(
                    campaign_id=campaign_id,
                    customer_id=customer.id,
                    email=customer.email,
                    status="failed",
                ))
                failed += 1

        server.quit()
    except Exception as e:
        campaign.status = "failed"
        db.session.commit()
        return {"error": str(e)}

    campaign.status = "sent"
    campaign.sent_at = datetime.utcnow()
    campaign.total_sent = sent
    db.session.commit()

    return {"sent": sent, "failed": failed, "campaign_id": campaign_id}


def _get_greeting(language: str) -> str:
    greetings = {
        "Hindi": "Namaste 🙏",
        "Tamil": "Vanakkam 🙏",
        "Telugu": "Namaskaram 🙏",
        "Bengali": "Namaskar 🙏",
        "Kannada": "Namaskara 🙏",
        "Malayalam": "Namaskaram 🙏",
    }
    return greetings.get(language, "Hello")
