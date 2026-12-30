const ACTIONS = new Set(["click", "type"]);

chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
  if (!message || message.target !== "central-browser-control" || !ACTIONS.has(message.action)) return;
  (async () => {
    try {
      const [tab] = await chrome.tabs.query({ active: true, lastFocusedWindow: true });
      if (!tab?.id || !/^https?:/.test(tab.url || "")) {
        throw new Error("A aba ativa precisa ser uma página HTTP ou HTTPS.");
      }
      await chrome.scripting.executeScript({
        target: { tabId: tab.id },
        files: ["content.js"]
      });
      const result = await chrome.tabs.sendMessage(tab.id, {
        target: "central-browser-content",
        action: message.action,
        selector: message.selector,
        value: message.value
      });
      sendResponse(result);
    } catch (error) {
      sendResponse({ ok: false, message: error?.message || "Falha ao executar a ação." });
    }
  })();
  return true;
});
