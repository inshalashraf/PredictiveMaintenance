const API = window.PM_API_BASE_URL || "http://127.0.0.1:8000";
const $ = id => document.getElementById(id);
const pct = value => (value * 100).toFixed(1) + "%";
async function request(path) {
  const response = await fetch(API + path);
  if (!response.ok) throw new Error("API request failed (" + response.status + ")");
  return response.json();
}
function escapeHtml(value) {
  return String(value).replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
}
async function loadDashboard() {
  $("error").textContent = "";
  try {
    const [summary, assets] = await Promise.all([request("/api/summary"), request("/api/assets")]);
    const predictions = await Promise.all(assets.map(a => request("/api/assets/" + a.id + "/prediction")));
    $("apiDot").style.background = "#39b879"; $("apiStatus").textContent = "API connected";
    $("totalAssets").textContent = summary.total_assets; $("operational").textContent = summary.operational;
    $("attention").textContent = summary.needs_attention; $("critical").textContent = summary.critical;
    $("workOrders").textContent = "Open work orders: " + summary.open_work_orders;
    $("assetRows").innerHTML = assets.map((a,i) => {
      const p = predictions[i];
      return "<tr><td><strong>" + escapeHtml(a.name) + "</strong></td><td>" + escapeHtml(a.location) +
        "</td><td>" + a.temperature_c.toFixed(1) + " °C</td><td>" + a.vibration_mm_s.toFixed(1) +
        " mm/s</td><td>" + pct(p.failure_probability) + "</td><td><span class='status " +
        p.risk_level.toLowerCase() + "'>" + p.risk_level + "</span></td><td><button data-id='" + a.id +
        "' class='details'>Recommendation</button></td></tr>";
    }).join("");
    document.querySelectorAll(".details").forEach(btn => btn.addEventListener("click", async () => {
      const p = await request("/api/assets/" + btn.dataset.id + "/prediction");
      window.alert(p.recommended_action + "\n\nDemo risk estimate: " + pct(p.failure_probability));
    }));
    const counts = ["Low","Medium","High"].map(level => predictions.filter(p => p.risk_level === level).length);
    $("riskBars").innerHTML = ["Low","Medium","High"].map((label,i) =>
      "<div class='bar-row'><span>" + label + " risk</span><div class='bar'><span style='width:" +
      (predictions.length ? counts[i]/predictions.length*100 : 0) + "%'></span></div><strong>" + counts[i] + "</strong></div>"
    ).join("");
  } catch (error) {
    $("apiDot").style.background = "#d45d5d"; $("apiStatus").textContent = "API unavailable";
    $("error").textContent = error.message + ". Start the FastAPI service and refresh.";
    $("assetRows").innerHTML = "<tr><td colspan='7'>Unable to load data.</td></tr>";
  }
}
$("refreshBtn").addEventListener("click", loadDashboard);
loadDashboard();
