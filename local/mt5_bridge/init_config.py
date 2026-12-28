from pathlib import Path
import json
import secrets

ROOT = Path(__file__).resolve().parent
env_path = ROOT / ".env"
config_path = ROOT / "config.json"

if not config_path.exists():
    config_path.write_text(
        (ROOT / "config.example.json").read_text(encoding="utf-8"),
        encoding="utf-8",
    )

values = {}
if env_path.exists():
    for line in env_path.read_text(encoding="utf-8").splitlines():
        if "=" in line and not line.strip().startswith("#"):
            key, value = line.split("=", 1)
            values[key.strip()] = value.strip()

if not values.get("CENTRAL_URL"):
    values["CENTRAL_URL"] = "https://central-de-inteligencias-2vea.onrender.com"
if len(values.get("MT5_BRIDGE_TOKEN", "")) < 32:
    values["MT5_BRIDGE_TOKEN"] = secrets.token_urlsafe(48)

env_path.write_text(
    "CENTRAL_URL=" + values["CENTRAL_URL"] + "\n"
    + "MT5_BRIDGE_TOKEN=" + values["MT5_BRIDGE_TOKEN"] + "\n",
    encoding="utf-8",
)
print("Configuração local criada. Abra .env e copie MT5_BRIDGE_TOKEN para a variável homônima no Render.")
print("Não envie esse token pelo chat e não o adicione ao Git.")
