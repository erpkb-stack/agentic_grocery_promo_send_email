# 🌶️ Spice & Rice — Indian Grocery Promotion Automation with Agentic AI

A full-stack Python + MySQL application that uses Claude AI (Anthropic) as an autonomous agent to plan, generate, and optimize promotional email campaigns for an Indian grocery store in the US.

---

## 🚀 Quick Start

### 1. Clone / unzip and navigate
```bash
cd indian_grocery_promo
```

### 2. Create virtual environment
```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure environment
```bash
cp .env.example .env
# Edit .env — set DB credentials, ANTHROPIC_API_KEY, SMTP settings
```

### 5. Create MySQL database
```sql
CREATE DATABASE indian_grocery_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 6. Run database migrations
```bash
flask db init
flask db migrate -m "initial"
flask db upgrade
```

### 7. Seed sample data
```bash
python seed_data.py
```

### 8. Start the app
```bash
python run.py
```
To test email feature
curl -X POST http://localhost:5000/api/campaigns/1/send


To setup Gmail for email configuration
Step 1 — Enable 2-Step Verification (required first)
Go to: https://myaccount.google.com/security
Make sure 2-Step Verification is ON. If not, turn it on first.





Open **http://localhost:5000** in your browser.

---

## 🤖 AI Agent Modes

| Mode | Description |
|---|---|
| **AutoPilot** | Agent runs weekly on cron — creates & schedules campaigns autonomously |
| **Co-pilot** | Admin describes intent → AI suggests products, discount, subject lines |
| **Analytics** | Post-campaign plain-English analysis with next-step recommendations |

### Trigger the agent manually
```bash
curl -X POST http://localhost:5000/api/agent/run
```

### Ask the co-pilot
```bash
curl -X POST http://localhost:5000/api/agent/suggest \
  -H "Content-Type: application/json" \
  -d '{"intent": "Clear Besan stock before Karva Chauth"}'
```

---

## 📁 Project Structure

```
indian_grocery_promo/
├── app/
│   ├── __init__.py           # Flask app factory
│   ├── models.py             # All SQLAlchemy models
│   ├── routes/               # API + page routes
│   ├── services/
│   │   ├── agent_service.py  # 🤖 GroceryPromoAgent (ReAct loop)
│   │   ├── email_service.py  # SMTP email sender
│   │   └── scheduler_service.py
│   ├── tools/                # Agent tool functions + definitions
│   ├── templates/            # Jinja2 HTML (admin + email)
│   └── static/               # CSS, JS
├── seed_data.py              # 30+ products, customers, festivals
├── config.py
├── run.py
└── requirements.txt
```

---

## 🗓️ Festival Calendar (pre-seeded)

Diwali, Navratri, Karva Chauth, Holi, Eid, Onam, Pongal, Raksha Bandhan, Janmashtami, Ugadi

---

## 🔑 Key Environment Variables

| Variable | Description |
|---|---|
| `ANTHROPIC_API_KEY` | Your Claude API key |
| `AGENT_MODE` | `autopilot` / `copilot` / `analytics` |
| `DB_*` | MySQL connection details |
| `SMTP_*` | Email sending credentials |
| `FREE_DELIVERY_THRESHOLD` | Minimum order for free delivery (default: $75) |

---

## 📡 API Reference

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/agent/run` | Trigger autonomous agent run |
| POST | `/api/agent/suggest` | Co-pilot suggestions |
| GET | `/api/agent/runs` | List all agent runs |
| GET | `/api/agent/runs/<run_id>` | Full reasoning chain |
| GET | `/api/products/` | List products |
| POST | `/api/promotions/` | Create promotion |
| POST | `/api/campaigns/<id>/send` | Send campaign |
| POST | `/api/campaigns/<id>/schedule` | Schedule campaign |
| GET | `/api/campaigns/<id>/stats` | Campaign performance |

---

## 🛡️ Agent Guardrails

- Never promotes out-of-stock items
- Never creates discounts below 10% margin
- Full reasoning chain logged to `agent_logs` table
- Human-in-the-loop approval in Co-pilot mode

---

Built with ❤️ using Python, Flask, MySQL, and Anthropic Claude.
