const pageLabel = document.getElementById("page");
const contextField = document.getElementById("context");
const copyButton = document.getElementById("copy");
const refreshButton = document.getElementById("refresh");

async function readActiveTab() {
  pageLabel.textContent = "Lendo metadados da aba…";
  try {
    const [tab] = await chrome.tabs.query({ active: true, lastFocusedWindow: true });
    if (!tab || !tab.url) throw new Error("A aba atual não está disponível.");
    const parsed = new URL(tab.url);
    const metadata = {
      source: "central-inteligencias-chrome-companion",
      capturedAt: new Date().toISOString(),
      title: tab.title || "",
      url: tab.url,
      domain: parsed.hostname,
      mode: "read-only",
      contentRead: false,
      transmitted: false
    };
    pageLabel.textContent = metadata.title + "\n" + metadata.domain;
    contextField.value = JSON.stringify(metadata, null, 2);
  } catch (error) {
    pageLabel.textContent = error.message || "Não foi possível ler a aba atual.";
    contextField.value = "";
  }
}

copyButton.addEventListener("click", async () => {
  if (!contextField.value) return;
  try {
    await navigator.clipboard.writeText(contextField.value);
    copyButton.textContent = "Copiado";
    setTimeout(() => { copyButton.textContent = "Copiar metadados"; }, 1400);
  } catch {
    contextField.focus();
    contextField.select();
    copyButton.textContent = "Selecione e copie";
  }
});

refreshButton.addEventListener("click", readActiveTab);
readActiveTab();