"""
GroceryPromoAgent — Agentic AI service using Claude with Tool Use (ReAct loop).
Modes: autopilot | copilot | analytics
"""
import uuid, json, os
from datetime import datetime, timedelta
from typing import Optional

import anthropic

from app import db
from app.models import AgentRun, AgentLog, AIRecommendation
from app.tools import ALL_TOOL_DEFINITIONS, ALL_TOOL_FUNCTIONS


SYSTEM_PROMPT = """You are an autonomous promotional marketing agent for an Indian grocery store in the US called "{store_name}".

Your goals:
- Maximize sales by promoting slow-moving and seasonal Indian grocery products
- Build culturally relevant campaigns around Indian festivals (Diwali, Holi, Navratri, Eid, Onam, Pongal, Raksha Bandhan, Karva Chauth, etc.)
- Personalize offers: delivery customers get free-delivery thresholds, pickup customers get exclusive pickup discounts
- Improve email open rates and promo code redemption every week
- NEVER promote out-of-stock items (stock_quantity must be > 0)
- NEVER create a discount that drops the margin below 10%

Reasoning approach:
1. Always call get_upcoming_festivals() first to check for cultural context
2. Call get_slow_moving_products() to find clearance opportunities
3. Call get_top_selling_products() to find spotlight items
4. Call get_customer_segments() to decide the right audience
5. Design the promotion, write subject line + email body, then call create_promotion() and schedule_campaign()
6. End with a clear structured summary of all decisions made

Cultural awareness:
- Use "Namaste 🙏" for Hindi-speaking customers, "Vanakkam 🙏" for Tamil, "Namaskar 🙏" for Bengali
- Reference festival significance naturally — don't just name-drop
- Festive email tone should feel warm and family-oriented
- Flash-sale tone should feel urgent but not pushy

Store details: {store_name} | {store_address} | Free delivery on orders over ${free_delivery_threshold}
"""


class GroceryPromoAgent:

    def __init__(self):
        self.client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY", ""))
        self.model = "claude-sonnet-4-20250514"
        self.tools = ALL_TOOL_DEFINITIONS
        self.system = SYSTEM_PROMPT.format(
            store_name=os.getenv("STORE_NAME", "Spice & Rice Indian Grocery"),
            store_address=os.getenv("STORE_ADDRESS", ""),
            free_delivery_threshold=os.getenv("FREE_DELIVERY_THRESHOLD", "75"),
        )

    # ── Public entry points ────────────────────────────────────────────────

    def run_autonomous_campaign(self, triggered_by: str = "admin") -> dict:
        """
        Full autonomous ReAct loop.
        Agent reasons, calls tools, observes results, repeats until done.
        """
        run_id = str(uuid.uuid4())
        agent_run = AgentRun(
            run_id=run_id,
            triggered_by=triggered_by,
            mode="autopilot",
            status="running",
        )
        db.session.add(agent_run)
        db.session.commit()

        messages = [
            {
                "role": "user",
                "content": (
                    "Analyze the store data and autonomously create and schedule "
                    "the best promotional email campaign for this week. "
                    "Use all available tools as needed. "
                    f"Today is {datetime.utcnow().strftime('%A, %B %d %Y')}. "
                    "End with a structured summary of every decision you made."
                ),
            }
        ]

        total_tokens = 0
        step = 0
        final_summary = ""

        try:
            while True:
                response = self.client.messages.create(
                    model=self.model,
                    max_tokens=4096,
                    system=self.system,
                    tools=self.tools,
                    messages=messages,
                )
                total_tokens += response.usage.input_tokens + response.usage.output_tokens

                if response.stop_reason == "tool_use":
                    tool_results = []
                    for block in response.content:
                        if block.type == "tool_use":
                            step += 1
                            result = self._execute_tool(block.name, block.input)
                            tool_results.append({
                                "type": "tool_result",
                                "tool_use_id": block.id,
                                "content": json.dumps(result),
                            })
                            # Log each step
                            self._log_step(run_id, step, block.name, block.input, result,
                                           self._extract_text(response.content))

                    messages.append({"role": "assistant", "content": response.content})
                    messages.append({"role": "user", "content": tool_results})

                elif response.stop_reason == "end_turn":
                    final_summary = self._extract_text(response.content)
                    break

                else:
                    break  # max_tokens or other stop

            agent_run.status = "completed"
            agent_run.final_summary = final_summary
            agent_run.total_tokens_used = total_tokens
            agent_run.ended_at = datetime.utcnow()
            db.session.commit()

            return {"run_id": run_id, "status": "completed", "summary": final_summary, "tokens_used": total_tokens}

        except Exception as e:
            agent_run.status = "failed"
            agent_run.final_summary = str(e)
            agent_run.ended_at = datetime.utcnow()
            db.session.commit()
            raise

    def suggest_campaign(self, admin_intent: str) -> dict:
        """
        Co-pilot mode: admin describes a goal, agent returns structured suggestions
        without executing any write actions.
        """
        messages = [
            {
                "role": "user",
                "content": (
                    f"The store admin wants to: '{admin_intent}'. "
                    "Use your tools to analyze the data, then return a JSON suggestion with: "
                    "recommended_products (list of product ids + names), "
                    "suggested_discount (type + value), "
                    "suggested_promo_code, "
                    "suggested_subject_lines (3 options), "
                    "suggested_audience_segment, "
                    "suggested_send_datetime, "
                    "reasoning (plain English explanation). "
                    "Do NOT call create_promotion or schedule_campaign — suggestions only."
                    f"Today is {datetime.utcnow().strftime('%A, %B %d %Y')}."
                ),
            }
        ]

        messages_copy = list(messages)
        while True:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=2048,
                system=self.system,
                tools=[t for t in self.tools if t["name"] not in ("create_promotion", "schedule_campaign")],
                messages=messages_copy,
            )
            if response.stop_reason == "tool_use":
                tool_results = []
                for block in response.content:
                    if block.type == "tool_use":
                        result = self._execute_tool(block.name, block.input)
                        tool_results.append({
                            "type": "tool_result",
                            "tool_use_id": block.id,
                            "content": json.dumps(result),
                        })
                messages_copy.append({"role": "assistant", "content": response.content})
                messages_copy.append({"role": "user", "content": tool_results})
            else:
                return {"suggestion": self._extract_text(response.content)}

    def analyze_campaign_results(self, campaign_id: int) -> str:
        """
        Analytics mode: reads a campaign's performance and returns plain-English insights.
        """
        response = self.client.messages.create(
            model=self.model,
            max_tokens=1024,
            system=self.system,
            tools=[t for t in self.tools if t["name"] == "get_campaign_performance"],
            messages=[{
                "role": "user",
                "content": (
                    f"Analyze the performance of campaign ID {campaign_id}. "
                    "Use get_campaign_performance to retrieve stats, then write a plain-English "
                    "analysis explaining what worked, what didn't, and 3 specific recommendations "
                    "for the next campaign."
                )
            }]
        )
        # Handle tool use if needed
        if response.stop_reason == "tool_use":
            tool_results = []
            for block in response.content:
                if block.type == "tool_use":
                    result = self._execute_tool(block.name, block.input)
                    tool_results.append({"type": "tool_result", "tool_use_id": block.id, "content": json.dumps(result)})
            followup = self.client.messages.create(
                model=self.model,
                max_tokens=1024,
                system=self.system,
                tools=self.tools,
                messages=[
                    {"role": "user", "content": f"Analyze campaign ID {campaign_id}."},
                    {"role": "assistant", "content": response.content},
                    {"role": "user", "content": tool_results},
                ]
            )
            return self._extract_text(followup.content)
        return self._extract_text(response.content)

    # ── Private helpers ────────────────────────────────────────────────────

    def _execute_tool(self, name: str, inputs: dict) -> dict:
        fn = ALL_TOOL_FUNCTIONS.get(name)
        if fn is None:
            return {"error": f"Tool '{name}' not found"}
        try:
            return fn(**inputs)
        except Exception as e:
            return {"error": str(e)}

    def _extract_text(self, content_blocks) -> str:
        return " ".join(
            block.text for block in content_blocks
            if hasattr(block, "text")
        )

    def _log_step(self, run_id: str, step: int, tool_name: str, tool_input: dict, tool_output: dict, reasoning: str):
        log = AgentLog(
            run_id=run_id,
            tool_name=tool_name,
            tool_input=tool_input,
            tool_output=tool_output,
            reasoning_text=reasoning[:2000] if reasoning else "",
            step_number=step,
        )
        db.session.add(log)
        db.session.commit()
