const CENTRAL_ORIGIN = "https://central-de-inteligencias-2vea.onrender.com";

function respond(id, payload) {
  window.postMessage({ channel: "CENTRAL_BROWSER_RESPONSE", id, payload }, location.origin);
}

window.addEventListener("message", async event => {
  if (event.source !== window || location.origin !== CENTRAL_ORIGIN) return;
  const data = event.data;
  if (!data || data.channel !== "CENTRAL_BROWSER_REQUEST" || typeof data.id !== "string") return;
  try {
    const result = await chrome.runtime.sendMessage({
      type: "CENTRAL_BRIDGE_REQUEST",
      action: data.action,
      selector: data.selector,
      value: data.value,
      url: data.url
    });
    respond(data.id, result);
  } catch (error) {
    respond(data.id, { ok: false, error: String(error?.message || error) });
  }
});

chrome.runtime.onMessage.addListener((message, _sender, sendResponse) => {
  if (message?.type !== "CENTRAL_EXECUTE") return false;
  try {
    let result;
    if (message.action === "inspect") {
      result = {
        ok: true,
        title: document.title,
        url: location.href,
        text: (document.body?.innerText || "").slice(0, 12000)
      };
    } else if (message.action === "click") {
      if (!message.selector) throw new Error("Informe um seletor CSS.");
      const element = document.querySelector(message.selector);
      if (!element) throw new Error("Elemento não encontrado.");
      if (element.matches("input[type=password], input[type=hidden]") ||
          element.closest("form") && element.matches("button[type=submit], input[type=submit]")) {
        throw new Error("Ação bloqueada: formulário/senha não pode ser acionado pela ponte.");
      }
      const label = (element.innerText || element.getAttribute("aria-label") || element.value || "").trim().toLowerCase();
      if (/comprar|vender|buy|sell|order|trade|deposit|withdraw|sacar|pix|pagar|payment/.test(label)) {
        throw new Error("Ação financeira bloqueada pela extensão.");
      }
      element.click();
      result = { ok: true, action: "click", selector: message.selector };
    } else if (message.action === "type") {
      if (!message.selector) throw new Error("Informe um seletor CSS.");
      const element = document.querySelector(message.selector);
      if (!element || !element.matches("input:not([type=password]):not([type=hidden]), textarea")) {
        throw new Error("Destino não é um campo de texto permitido.");
      }
      element.focus();
      const setter = Object.getOwnPropertyDescriptor(
        element instanceof HTMLTextAreaElement ? HTMLTextAreaElement.prototype : HTMLInputElement.prototype,
        "value"
      )?.set;
      setter.call(element, message.value || "");
      element.dispatchEvent(new Event("input", { bubbles: true }));
      element.dispatchEvent(new Event("change", { bubbles: true }));
      result = { ok: true, action: "type", selector: message.selector };
    } else if (message.action === "navigate") {
      const next = new URL(message.url);
      if (!["http:", "https:"].includes(next.protocol)) throw new Error("Protocolo de navegação não permitido.");
      location.assign(next.href);
      result = { ok: true, action: "navigate" };
    } else {
      throw new Error("Ação desconhecida.");
    }
    sendResponse(result);
  } catch (error) {
    sendResponse({ ok: false, error: String(error?.message || error) });
  }
  return true;
});
