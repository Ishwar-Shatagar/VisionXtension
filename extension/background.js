const API_BASE_URL = "http://127.0.0.1:8000/api/v1";

// Backend connectivity tracking
let backendOnline = false;
let healthCheckFailCount = 0;
const MAX_HEALTH_CHECK_INTERVAL_MS = 60000; // cap backoff at 60s
let healthCheckTimerId = null;

// Initial state setup
chrome.runtime.onInstalled.addListener(() => {
  chrome.storage.local.set({
    monitoring_active: false,
    visual_ai: false,
    privacy_mode: true,
    backend_status: "checking",
    today_time_seconds: 0
  });
  console.log("VisionXtention Service Worker Installed. Monitoring is OFF by default.");
  checkBackendHealth();
});

chrome.runtime.onStartup.addListener(() => {
  checkBackendHealth();
});

// Check backend status with exponential backoff to avoid console spam
async function checkBackendHealth() {
  try {
    const response = await fetch("http://127.0.0.1:8000/health");
    if (response.ok) {
      if (!backendOnline) {
        console.log("[VisionXtention] Backend reachable");
      }
      backendOnline = true;
      healthCheckFailCount = 0;
      chrome.storage.local.set({ backend_status: "connected" });
      flushPendingActivities();
    } else {
      backendOnline = false;
      chrome.storage.local.set({ backend_status: "offline" });
      if (healthCheckFailCount === 0) {
        console.warn("[VisionXtention] Backend returned non-OK status");
      }
      healthCheckFailCount++;
    }
  } catch (err) {
    backendOnline = false;
    chrome.storage.local.set({ backend_status: "offline" });
    if (healthCheckFailCount === 0) {
      // Only log the first failure so the console stays clean
      console.warn("[VisionXtention] Backend offline (will retry silently):", err.message);
    } else {
      console.debug("[VisionXtention] Backend still offline (attempt", healthCheckFailCount + 1, ")");
    }
    healthCheckFailCount++;
  }

  // Schedule next health check with exponential backoff (base 10s, max 60s)
  scheduleNextHealthCheck();
}

function scheduleNextHealthCheck() {
  if (healthCheckTimerId) clearTimeout(healthCheckTimerId);
  const backoffMs = Math.min(10000 * Math.pow(2, Math.min(healthCheckFailCount, 3)), MAX_HEALTH_CHECK_INTERVAL_MS);
  healthCheckTimerId = setTimeout(checkBackendHealth, backoffMs);
}

let activeTabInterval = null;
let currentTabDetails = null;
let tabStartTime = null;

// Pending activity queue stored in chrome.storage.local under 'pending_activities'
async function enqueuePendingActivity(payload) {
  try {
    const data = await chrome.storage.local.get('pending_activities');
    const list = data.pending_activities || [];
    list.push({ payload, ts: new Date().toISOString() });
    await chrome.storage.local.set({ pending_activities: list, pending_count: list.length });
    console.log(`[VisionXtention] Activity queued locally (pending_count=${list.length})`);
  } catch (e) {
    console.error('[VisionXtention] Failed to enqueue pending activity', e);
  }
}

async function flushPendingActivities() {
  try {
    const data = await chrome.storage.local.get(['pending_activities']);
    const list = data.pending_activities || [];
    if (!list.length) return;

    console.log(`[VisionXtention] Flushing ${list.length} pending activities`);

    const remaining = [];
    for (const item of list) {
      try {
        const res = await fetch(`${API_BASE_URL}/activities`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(item.payload)
        });
        if (!res.ok) {
          console.warn('[VisionXtention] Failed to flush activity, will retry later');
          remaining.push(item);
        }
      } catch (err) {
        remaining.push(item);
      }
    }

    await chrome.storage.local.set({ pending_activities: remaining, pending_count: remaining.length });
    if (remaining.length === 0) console.log('[VisionXtention] Pending activities synchronized');
  } catch (e) {
    console.error('[VisionXtention] Error flushing pending activities', e);
  }
}

// Kick off the first health check; subsequent ones are scheduled by scheduleNextHealthCheck()
checkBackendHealth();

async function syncBrowserState() {
  const { monitoring_active } = await chrome.storage.local.get("monitoring_active");
  // Skip silently when monitoring is off OR backend is known offline
  if (!monitoring_active || !backendOnline) return;

  try {
    const tabs = await chrome.tabs.query({});
    const windows = await chrome.windows.getAll({});
    const activeTabs = await chrome.tabs.query({ active: true, currentWindow: true });

    const totalOpenTabs = tabs.length;
    const windowCount = windows.length;
    const bgTabsCount = Math.max(0, totalOpenTabs - activeTabs.length);

    let activeDomain = "None";
    let activeTitle = "No Active Tab";
    let activeUrl = "";

    if (activeTabs.length > 0 && activeTabs[0].url) {
      try {
        const u = new URL(activeTabs[0].url);
        activeDomain = u.hostname;
        activeTitle = activeTabs[0].title || u.hostname;
        activeUrl = activeTabs[0].url;
      } catch (err) {}
    }

    const openTabsList = tabs.map(t => {
      let domain = "";
      if (t.url) {
        try { domain = new URL(t.url).hostname; } catch(e) {}
      }
      return {
        tab_id: t.id,
        window_id: t.windowId,
        title: t.title || domain || "Tab",
        url: t.url || "",
        domain: domain,
        active: t.active || false
      };
    });

    const openDomains = Array.from(new Set(openTabsList.map(t => t.domain).filter(Boolean)));

    const payload = {
      total_open_tabs: totalOpenTabs,
      background_tabs_count: bgTabsCount,
      window_count: windowCount,
      active_tab_domain: activeDomain,
      active_tab_title: activeTitle,
      active_tab_url: activeUrl,
      currently_open_domains: openDomains,
      open_tabs_detail: openTabsList
    };

    await fetch(`${API_BASE_URL}/browser/state`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });
  } catch (err) {
    // Demote to debug — backend going offline mid-request is expected
    backendOnline = false;
    chrome.storage.local.set({ backend_status: "offline" });
    console.debug("[VisionXtention] Browser state sync skipped (backend offline):", err.message);
    scheduleNextHealthCheck();
  }
}

// Set periodic browser state heartbeat (every 5 seconds)
setInterval(syncBrowserState, 5000);

// Tab Activation listener
chrome.tabs.onActivated.addListener(async (activeInfo) => {
  const { monitoring_active } = await chrome.storage.local.get("monitoring_active");
  if (!monitoring_active) return;

  try {
    const tab = await chrome.tabs.get(activeInfo.tabId);
    handleTabTransition(tab);
    syncBrowserState();
  } catch (e) {
    console.error("Error handling tab activation:", e);
  }
});

// Tab URL/Title update listener
chrome.tabs.onUpdated.addListener(async (tabId, changeInfo, tab) => {
  const { monitoring_active } = await chrome.storage.local.get("monitoring_active");
  if (!monitoring_active || !tab.active || !changeInfo.url) return;

  handleTabTransition(tab);
  syncBrowserState();
});

function handleTabTransition(tab) {
  if (!tab || !tab.url || tab.url.startsWith("chrome://")) return;

  const now = new Date();

  // Finalize current tab interval
  if (currentTabDetails && tabStartTime) {
    const durationSec = Math.round((now - tabStartTime) / 1000);
    if (durationSec >= 1) {
      sendActivityData(currentTabDetails, durationSec);
    }
  }

  // Start new tab interval
  try {
    const urlObj = new URL(tab.url);
    currentTabDetails = {
      domain: urlObj.hostname,
      url: tab.url,
      title: tab.title || urlObj.hostname
    };
    tabStartTime = now;
  } catch (err) {
    currentTabDetails = null;
    tabStartTime = null;
  }
}

// Send activity payload to FastAPI Backend
async function sendActivityData(tabDetails, durationSeconds) {
  const settings = await chrome.storage.local.get(["monitoring_active", "visual_ai", "privacy_mode"]);
  if (!settings.monitoring_active) return;

  console.log(`[VisionXtention] Active tab detected: ${tabDetails.domain}`);
  console.log(`[VisionXtention] Sending activity payload (${durationSeconds}s)`);

  let screenshotBase64 = null;
  if (settings.visual_ai && !settings.privacy_mode) {
    try {
      screenshotBase64 = await captureCurrentTab();
    } catch (e) {
      console.warn("[VisionXtention] Screenshot capture skipped/failed:", e);
    }
  }

  const payload = {
    domain: tabDetails.domain,
    url: tabDetails.url,
    title: tabDetails.title,
    duration_seconds: durationSeconds,
    screenshot_base64: screenshotBase64
  };

  try {
    const res = await fetch(`${API_BASE_URL}/activities`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });
    if (res.ok) {
      console.log("[VisionXtention] Activity successfully sent to backend");
      chrome.storage.local.set({ backend_status: "connected" });
      // After successful send, attempt to flush any pending activities
      flushPendingActivities();
      return true;
    } else {
      console.warn('[VisionXtention] Backend returned non-OK when sending activity, queuing locally');
      await enqueuePendingActivity(payload);
      chrome.storage.local.set({ backend_status: "offline" });
      return false;
    }
  } catch (err) {
    console.error("[VisionXtention] Failed to post activity data to backend:", err);
    chrome.storage.local.set({ backend_status: "offline" });
    await enqueuePendingActivity(payload);
    return false;
  }
}

function captureCurrentTab() {
  return new Promise((resolve, reject) => {
    chrome.tabs.captureVisibleTab(null, { format: "jpeg", quality: 60 }, (dataUrl) => {
      if (chrome.runtime.lastError || !dataUrl) {
        return reject(chrome.runtime.lastError);
      }
      // Strip header: data:image/jpeg;base64,
      const base64Data = dataUrl.split(",")[1];
      resolve(base64Data);
    });
  });
}

// Popup message listener
chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
  if (request.type === "CHECK_HEALTH") {
    checkBackendHealth();
    sendResponse({ status: "acknowledged" });
  } else if (request.type === "TOGGLE_MONITORING") {
    if (request.value) {
      console.log("[VisionXtention] Monitoring started");
    } else {
      console.log("[VisionXtention] Monitoring stopped");
      if (currentTabDetails && tabStartTime) {
        const now = new Date();
        const durationSec = Math.round((now - tabStartTime) / 1000);
        if (durationSec >= 1) sendActivityData(currentTabDetails, durationSec);
        currentTabDetails = null;
        tabStartTime = null;
      }
    }
    sendResponse({ status: "updated" });
  }
  return true;
});
