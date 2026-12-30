const tabInfo = document.getElementById("tab");
const status = document.getElementById("status");
let activeTab = null;

async function refresh() {
  const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
  activeTab = tab;
  tabInfo.textContent = tab ? (tab.title || tab.url || "Aba atual") : "Nenhuma aba ativa.";
  const { enabledTabId } = await chrome.storage.local.get("enabledTabId");
  status.textContent = enabledTabId === tab?.id
    ? "Esta aba está autorizada para comandos da Central."
    : "Esta aba ainda não está autorizada.";
}
document.getElementById("enable").addEventListener("click", async () => {
  if (!activeTab?.id || !/^https?:/.test(activeTab.url || "")) {
    status.textContent = "Não é possível autorizar esta página.";
    return;
  }
  const host = new URL(activeTab.url).hostname.toLowerCase();
  if (["binance.com","iqoption.com","quotex.com","metatrader.com"].some(d => host === d || host.endsWith("." + d))) {
    status.textContent = "Domínio financeiro bloqueado por segurança.";
    return;
  }
  await chrome.storage.local.set({ enabledTabId: activeTab.id, enabledTabOrigin: new URL(activeTab.url).origin });
  status.textContent = "Aba autorizada. Somente esta aba receberá comandos.";
});
document.getElementById("disable").addEventListener("click", async () => {
  await chrome.storage.local.remove(["enabledTabId","enabledTabOrigin"]);
  status.textContent = "Autorização revogada.";
});
refresh();
