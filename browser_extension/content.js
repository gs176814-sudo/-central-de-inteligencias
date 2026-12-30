(() => {
  if (window.__centralBrowserControlInstalled) return;
  window.__centralBrowserControlInstalled = true;

  const SENSITIVE = /password|passwd|senha|token|secret|card|cart[aã]o|cvv|cvc|bank|banco|payment|pagamento|withdraw|saque|transfer|transfer[eê]ncia|order|ordem|buy|comprar|sell|vender|trade|negociar|submit|enviar|confirmar|delete|excluir|remover|cancelar/i;

  function describe(el) {
    return [
      el?.innerText, el?.textContent, el?.getAttribute?.("aria-label"),
      el?.getAttribute?.("name"), el?.id, el?.getAttribute?.("autocomplete"),
      el?.getAttribute?.("type"), el?.getAttribute?.("title")
    ].filter(Boolean).join(" ").slice(0, 1000);
  }

  function rejectSensitive(el) {
    if (!el || SENSITIVE.test(describe(el))) {
      throw new Error("Ação bloqueada: elemento sensível, financeiro ou destrutivo.");
    }
    if (el.closest("form") && (el.matches("button,input[type=submit],input[type=image]"))) {
      throw new Error("Envio de formulário não é permitido.");
    }
  }

  chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
    if (message?.target !== "central-browser-content") return;
    try {
      const selector = String(message.selector || "").trim();
      if (!selector || selector.length > 300) throw new Error("Informe um seletor CSS válido (até 300 caracteres).");
      let el;
      try { el = document.querySelector(selector); }
      catch { throw new Error("Seletor CSS inválido."); }
      if (!el) throw new Error("Elemento não encontrado na página.");
      if (!el.isConnected || el.disabled || el.getAttribute("aria-disabled") === "true") {
        throw new Error("Elemento indisponível ou desabilitado.");
      }
      rejectSensitive(el);

      if (message.action === "click") {
        if (!el.matches("button,a,[role=button],input[type=button],input[type=reset]")) {
          throw new Error("Por segurança, clique permitido apenas em botão, link ou controle equivalente.");
        }
        el.click();
        sendResponse({ ok: true, message: "Clique executado.", title: document.title });
        return;
      }

      if (message.action === "type") {
        const type = (el.getAttribute("type") || "text").toLowerCase();
        const allowed = el.matches("textarea,[contenteditable=true],input") &&
          ["text","search","url"].includes(type) &&
          !el.matches("input[type=password],input[type=email],input[type=tel],input[type=number],input[type=hidden],input[type=file]");
        if (!allowed) throw new Error("Digitação permitida somente em campos comuns de texto, busca ou URL.");
        const value = String(message.value ?? "");
        if (!value || value.length > 2000) throw new Error("Texto vazio ou acima de 2.000 caracteres.");
        el.focus();
        if (el.isContentEditable) {
          el.textContent = value;
        } else {
          const setter = Object.getOwnPropertyDescriptor(
            Object.getPrototypeOf(el), "value"
          )?.set;
          if (setter) setter.call(el, value); else el.value = value;
        }
        el.dispatchEvent(new Event("input", { bubbles: true }));
        el.dispatchEvent(new Event("change", { bubbles: true }));
        sendResponse({ ok: true, message: "Texto inserido. O formulário não foi enviado.", title: document.title });
        return;
      }
      throw new Error("Ação não reconhecida.");
    } catch (error) {
      sendResponse({ ok: false, message: error?.message || "Ação recusada." });
    }
    return true;
  });
})();
