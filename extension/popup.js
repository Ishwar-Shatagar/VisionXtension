document.addEventListener("DOMContentLoaded", async () => {
  const toggleBtn = document.getElementById("toggle-monitoring-btn");
  const statusDot = document.getElementById("status-dot");
  const statusText = document.getElementById("status-text");
  const backendBadge = document.getElementById("backend-badge");
  const visualAiToggle = document.getElementById("visual-ai-toggle");
  const privacyModeToggle = document.getElementById("privacy-mode-toggle");
  const openDashboardBtn = document.getElementById("open-dashboard-btn");

  // Load current chrome.storage state
  const state = await chrome.storage.local.get([
    "monitoring_active",
    "visual_ai",
    "privacy_mode",
    "backend_status"
  ]);

  updateUI(state);

  // Poll backend health
  chrome.runtime.sendMessage({ type: "CHECK_HEALTH" });

  // Event Listeners
  toggleBtn.addEventListener("click", async () => {
    const current = await chrome.storage.local.get("monitoring_active");
    const nextState = !current.monitoring_active;
    await chrome.storage.local.set({ monitoring_active: nextState });

    chrome.runtime.sendMessage({ type: "TOGGLE_MONITORING", value: nextState });
    const newState = await chrome.storage.local.get([
      "monitoring_active",
      "visual_ai",
      "privacy_mode",
      "backend_status"
    ]);
    updateUI(newState);
  });

  visualAiToggle.addEventListener("change", async (e) => {
    await chrome.storage.local.set({ visual_ai: e.target.checked });
  });

  privacyModeToggle.addEventListener("change", async (e) => {
    await chrome.storage.local.set({ privacy_mode: e.target.checked });
  });

  openDashboardBtn.addEventListener("click", () => {
    chrome.tabs.create({ url: "http://localhost:8501" });
  });

  function updateUI(s) {
    const isActive = s.monitoring_active || false;
    if (isActive) {
      statusDot.className = "dot dot-on";
      statusText.textContent = "● Monitoring ON";
      toggleBtn.textContent = "STOP MONITORING";
      toggleBtn.className = "btn-primary btn-stop";
    } else {
      statusDot.className = "dot dot-off";
      statusText.textContent = "● Monitoring OFF";
      toggleBtn.textContent = "START MONITORING";
      toggleBtn.className = "btn-primary btn-start";
    }

    visualAiToggle.checked = s.visual_ai || false;
    privacyModeToggle.checked = s.privacy_mode !== undefined ? s.privacy_mode : true;

    if (s.backend_status === "connected") {
      backendBadge.className = "badge badge-connected";
      backendBadge.textContent = "Backend Connected";
    } else {
      backendBadge.className = "badge badge-offline";
      backendBadge.textContent = "Backend Offline";
    }
  }
});
