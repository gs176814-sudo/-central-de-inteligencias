const CENTRAL_ORIGIN = "https://central-de-inteligencias-2vea.onrender.com";
const BLOCKED_HOSTS = ["binance.com", "iqoption.com", "quotex.com", "metatrader.com"];

function isBlockedHost(url) {
  try {
    const host = new URL(url).hostname.toLowerCase();
    return BLOCKED_HOSTS.some(domain => host === domain || host.endsWith("." + domain));
  } catch { return true; }
}

async function getEnabledTab() {
  const { enabledTabId } = await chrome.storage.local.get("enabledTabId");
  if (!Number.isInteger(enabledTabId)) return null;
  try {
    const tab = await chrome.tabs.get(enabledTabId);
    if (isBlockedHost(tab.url)) return null;
    return tab;
  } catch {
    await chrome.storage.local.remove(["enabledTabId", "enabledTabOrigin"]);
    return null;
  }
}

chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
  if (message?.type !== "CENTRAL_BRIDGE_REQUEST") return false;
  if (!sender.tab || sender.url !== CENTRAL_ORIGIN + "/" && !sender.url?.startsWith(CENTRAL_ORIGIN + "/")) {
    sendResponse({ ok: false, error: "Origem da Central não autorizada." });
    return false;
  }

  (async () => {
    const target = await getEnabledTab();
    if (!target) {
      sendResponse({ ok: false, error: "Nenhuma aba foi autorizada no popup da extensão." });
      return;
    }
    if (message.action === "status") {
      sendResponse({ ok: true, enabled: true, tabId: target.id, title: target.title, url: target.url });
      return;
    }
    if (!["inspect", "click", "type", "navigate"].includes(message.action)) {
      sendResponse({ ok: false, error: "Ação não permitida." });
      return;
    }
    if (isBlockedHost(target.url)) {
      sendResponse({ ok: false, error: "Controle bloqueado neste domínio por segurança financeira." });
      return;
    }
    const result = await chrome.tabs.sendMessage(target.id, {
      type: "CENTRAL_EXECUTE",
      action: message.action,
      selector: String(message.selector || "").slice(0, 500),
      value: String(message.value || "").slice(0, 2000),
      url: String(message.url || "").slice(0, 2000)
    });
    sendResponse(result || { ok: false, error: "A aba não respondeu." });
  })().catch(error => sendResponse({ ok: false, error: String(error?.message || error) }));
  return true;
});
