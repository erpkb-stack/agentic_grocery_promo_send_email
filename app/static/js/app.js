// ── AI Co-pilot ───────────────────────────────────────────
async function askCopilot() {
  const input = document.getElementById("copilot-input");
  const result = document.getElementById("copilot-result");
  const intent = input.value.trim();
  if (!intent) return;

  result.classList.remove("hidden");
  result.textContent = "🤖 Analyzing store data...";

  try {
    const res = await fetch("/api/agent/suggest", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ intent }),
    });
    const data = await res.json();
    result.textContent = data.suggestion || JSON.stringify(data, null, 2);
  } catch (e) {
    result.textContent = "Error: " + e.message;
  }
}

// ── Run Agent ─────────────────────────────────────────────
async function runAgent() {
  if (!confirm("Run the AI Agent autonomously? It will analyze store data and create a campaign.")) return;
  const btn = event.target;
  btn.disabled = true;
  btn.textContent = "🤖 Agent running…";

  try {
    const res = await fetch("/api/agent/run", { method: "POST" });
    const data = await res.json();
    alert("✅ Agent run complete!\n\n" + (data.summary || data.error || JSON.stringify(data)));
    window.location.reload();
  } catch (e) {
    alert("Error: " + e.message);
  } finally {
    btn.disabled = false;
    btn.textContent = "🤖 Run AI Agent Now";
  }
}

// ── AutoPilot Toggle ──────────────────────────────────────
const toggle = document.getElementById("autopilot-toggle");
if (toggle) {
  toggle.addEventListener("change", function () {
    const mode = this.checked ? "autopilot" : "copilot";
    console.log("Agent mode set to:", mode);
    // In production: POST /api/agent/set-mode
  });
}

// ── Enter key for copilot ─────────────────────────────────
document.addEventListener("DOMContentLoaded", () => {
  const inp = document.getElementById("copilot-input");
  if (inp) inp.addEventListener("keydown", e => { if (e.key === "Enter") askCopilot(); });
});
