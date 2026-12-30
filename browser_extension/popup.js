const selectorInput = document.getElementById("selector");
const valueInput = document.getElementById("value");
const statusBox = document.getElementById("status");
const buttons = [...document.querySelectorAll("button")];

async function run(action) {
  const selector = selectorInput.value.trim();
  if (!selector) {
    statusBox.textContent = "Informe o seletor CSS do elemento.";
    return;
  }
  buttons.forEach(button => button.disabled = true);
  statusBox.textContent = "Executando na aba ativa…";
  try {
    const result = await chrome.runtime.sendMessage({
      target: "central-browser-control",
      action,
      selector,
      value: valueInput.value
    });
    statusBox.textContent = result?.message || "Sem confirmação da extensão.";
  } catch (error) {
    statusBox.textContent = error?.message || "Não foi possível comunicar com a extensão.";
  } finally {
    buttons.forEach(button => button.disabled = false);
  }
}

document.getElementById("click").addEventListener("click", () => run("click"));
document.getElementById("type").addEventListener("click", () => run("type"));
