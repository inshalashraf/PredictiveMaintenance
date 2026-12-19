const API = window.PM_API_BASE_URL || "http://127.0.0.1:8000";
const $ = id => document.getElementById(id);
const pct = value => (value * 100).toFixed(1) + "%";
async function request(path, options = {}) {
  const response = await fetch(API + path, {
    ...options,
    headers: { "Content-Type": "application/json", ...(options.headers || {}) }
  });
  if (!response.ok) {
    let detail = "API request failed (" + response.status + ")";
    try { detail = (await response.json()).detail || detail; } catch (_) {}
    throw new Error(detail);
  }
  return response.status === 204 ? null : response.json();
}
function escapeHtml(value) {
  return String(value).replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
}
async function loadWorkOrders() {
  const orders = await request("/api/maintenance");
  $("workOrderRows").innerHTML = orders.length ? orders.map(order => {
    const options = ["Open", "In Progress", "Completed"].map(status =>
      "<option value='" + status + "'" + (order.status === status ? " selected" : "") + ">" + status + "</option>"
    ).join("");
    return "<tr><td>" + escapeHtml(order.asset_name) + "</td><td>" + escapeHtml(order.description) +
      "</td><td>" + escapeHtml(order.priority) + "</td><td>" + escapeHtml(order.due_date) +
      "</td><td><select id='status-" + order.id + "' data-current='" + escapeHtml(order.status) + "'>" + options +
      "</select></td><td><button class='save-status' data-id='" + order.id + "' disabled>Save</button></td></tr>";
  }).join("") : "<tr><td colspan='6'>No maintenance work orders yet.</td></tr>";

  document.querySelectorAll(".save-status").forEach(button => {
    const id = button.dataset.id;
    const select = $("status-" + id);
    const syncSaveState = () => {
      button.disabled = select.value === select.dataset.current;
    };
    select.addEventListener("change", syncSaveState);
    syncSaveState();

    button.addEventListener("click", async () => {
      const status = select.value;
      if (status === select.dataset.current) return;
      $("workOrderMessage").textContent = "";
      button.disabled = true;
      try {
        const updated = await request("/api/maintenance/" + id + "/status", {
          method: "PATCH", body: JSON.stringify({ status })
        });
        select.dataset.current = updated.status;
        $("workOrderMessage").textContent = "Work order #" + id + " updated to " + updated.status + ".";
        await loadDashboard();
      } catch (error) {
        $("workOrderMessage").textContent = error.message;
        syncSaveState();
      }
    });
  });
}
async function loadDashboard() {
  $("error").textContent = "";
  try {
    const [summary, assets] = await Promise.all([request("/api/summary"), request("/api/assets")]);
    const predictions = await Promise.all(assets.map(asset => request("/api/assets/" + asset.id + "/prediction")));
    $("apiDot").style.background = "#39b879"; $("apiStatus").textContent = "API connected";
    $("totalAssets").textContent = summary.total_assets; $("operational").textContent = summary.operational;
    $("attention").textContent = summary.needs_attention; $("critical").textContent = summary.critical;
    $("workOrders").textContent = "Open work orders: " + summary.open_work_orders +
      " · Completed: " + summary.completed_work_orders;
    $("assetRows").innerHTML = assets.map((asset, index) => {
      const prediction = predictions[index];
      return "<tr><td><strong>" + escapeHtml(asset.name) + "</strong></td><td>" + escapeHtml(asset.location) +
        "</td><td>" + asset.temperature_c.toFixed(1) + " °C</td><td>" + asset.vibration_mm_s.toFixed(1) +
        " mm/s</td><td>" + pct(prediction.failure_probability) + "</td><td><span class='status " +
        prediction.risk_level.toLowerCase() + "'>" + prediction.risk_level + "</span></td><td><button data-id='" +
        asset.id + "' class='details'>Recommendation</button></td></tr>";
    }).join("");
    document.querySelectorAll(".details").forEach(button => button.addEventListener("click", async () => {
      const prediction = await request("/api/assets/" + button.dataset.id + "/prediction");
      window.alert(prediction.recommended_action + "\n\nDemo risk estimate: " + pct(prediction.failure_probability));
    }));
    const counts = ["Low", "Medium", "High"].map(level => predictions.filter(p => p.risk_level === level).length);
    $("riskBars").innerHTML = ["Low", "Medium", "High"].map((label, index) =>
      "<div class='bar-row'><span>" + label + " risk</span><div class='bar'><span style='width:" +
      (predictions.length ? counts[index] / predictions.length * 100 : 0) + "%'></span></div><strong>" +
      counts[index] + "</strong></div>"
    ).join("");
    await loadWorkOrders();
  } catch (error) {
    $("apiDot").style.background = "#d45d5d"; $("apiStatus").textContent = "API unavailable";
    $("error").textContent = error.message + ". Start the FastAPI service and refresh.";
    $("assetRows").innerHTML = "<tr><td colspan='7'>Unable to load data.</td></tr>";
  }
}
$("refreshBtn").addEventListener("click", loadDashboard);
loadDashboard();
