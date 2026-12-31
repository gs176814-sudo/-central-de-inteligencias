"""Local outbound bridge for Central command queue.

Current protocol only supports a harmless ping command. No Binance credentials,
account endpoints, order methods, or trading libraries are present.
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from urllib.parse import urlsplit

USER_AGENT = "CentralLocalExecutionBridge/0.1"


def load_env_file(path: Path) -> None:
    if not path.exists():
        return
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        if not os.environ.get(key.strip()):
            os.environ[key.strip()] = value.strip().strip('"').strip("'")


def save_env_value(path: Path, key: str, value: str) -> None:
    lines = path.read_text(encoding="utf-8").splitlines() if path.exists() else []
    prefix = key + "="
    replaced = False
    output = []
    for line in lines:
        if line.strip().startswith(prefix):
            output.append(prefix + value)
            replaced = True
        else:
            output.append(line)
    if not replaced:
        output.append(prefix + value)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text("\n".join(output).rstrip() + "\n", encoding="utf-8")
    temp.replace(path)


class BridgeClient:
    def __init__(self, server_url: str, token: str = "", timeout: int = 10):
        parsed = urlsplit(str(server_url).strip())
        host = (parsed.hostname or "").lower()
        loopback = host in {"localhost", "127.0.0.1", "::1"}
        if (not host or parsed.username or parsed.password or parsed.query or parsed.fragment
                or parsed.path not in {"", "/"}
                or parsed.scheme != "https" and not (parsed.scheme == "http" and loopback)):
            raise ValueError("CENTRAL_URL inválida: use HTTPS; HTTP só é permitido em loopback para testes locais.")
        self.server_url = server_url.rstrip("/")
        self.token = token
        self.timeout = timeout

    def _request(self, path: str, method: str = "GET", body: dict | None = None, token: str | None = None):
        headers = {"User-Agent": USER_AGENT, "Accept": "application/json"}
        auth = token if token is not None else self.token
        if auth:
            headers["Authorization"] = "Bearer " + auth
        data = None
        if body is not None:
            headers["Content-Type"] = "application/json"
            data = json.dumps(body, separators=(",", ":"), allow_nan=False).encode("utf-8")
        request = Request(self.server_url + path, data=data, method=method, headers=headers)
        try:
            with urlopen(request, timeout=self.timeout) as response:
                return json.loads(response.read().decode("utf-8"))
        except HTTPError as exc:
            if exc.code in (401, 403):
                raise RuntimeError("Autenticação da ponte rejeitada. Revogue e faça novo pareamento se necessário.") from exc
            if exc.code == 404:
                raise RuntimeError("Endpoint da ponte não encontrado. Verifique se a versão da Central foi publicada.") from exc
            raise RuntimeError("Central respondeu HTTP " + str(exc.code) + ".") from exc
        except (URLError, TimeoutError, OSError, ValueError) as exc:
            raise RuntimeError("Falha de comunicação com a Central: " + type(exc).__name__) from exc

    def pair(self, pairing_code: str, device_label: str) -> str:
        data = self._request(
            "/api/execution-bridge/pairing/complete",
            method="POST",
            body={"pairing_code": pairing_code, "device_label": device_label},
            token="",
        )
        token = data.get("device_token")
        if not isinstance(token, str) or len(token) < 32:
            raise RuntimeError("Resposta de pareamento inválida; token do dispositivo não recebido.")
        self.token = token
        return token

    def poll(self):
        return self._request("/api/execution-bridge/commands/poll").get("command")

    def finish(self, command_id: str, status: str, message: str):
        return self._request(
            "/api/execution-bridge/commands/" + command_id + "/result",
            method="POST",
            body={"status": status, "message": message},
        )


def handle_command(client: BridgeClient, command: dict) -> dict:
    command_id = command.get("id")
    kind = command.get("command")
    if not isinstance(command_id, str) or not command_id:
        raise RuntimeError("Comando sem identificador válido.")
    if kind == "ping":
        return client.finish(command_id, "succeeded", "Ponte local ativa; nenhum acesso à corretora ou operação financeira foi realizado.")
    return client.finish(command_id, "failed", "Comando não suportado nesta versão; nenhuma ação executada.")


def main() -> int:
    root = Path(__file__).resolve().parent
    env_path = root / ".env"
    load_env_file(env_path)
    server_url = os.getenv("CENTRAL_URL", "https://central-de-inteligencias-2vea.onrender.com").strip()
    token = os.getenv("EXECUTION_BRIDGE_TOKEN", "").strip()
    pairing_code = os.getenv("EXECUTION_BRIDGE_PAIRING_CODE", "").strip()
    client = BridgeClient(server_url, token)
    if not client.token:
        if not pairing_code:
            print("Ponte sem pareamento. Gere um código na Central e configure EXECUTION_BRIDGE_PAIRING_CODE no arquivo .env.")
            return 2
        try:
            client.token = client.pair(pairing_code, os.getenv("EXECUTION_BRIDGE_LABEL", "PC do CEO"))
            save_env_value(env_path, "EXECUTION_BRIDGE_TOKEN", client.token)
            save_env_value(env_path, "EXECUTION_BRIDGE_PAIRING_CODE", "")
            print("Pareamento concluído. Token local salvo em .env; não compartilhe esse arquivo.")
        except Exception as exc:
            print("Pareamento não concluído:", str(exc)[:220])
            return 2
    print("Ponte local conectada. Esta versão só processa ping; não acessa corretora nem envia ordens.")
    while True:
        try:
            command = client.poll()
            if command:
                try:
                    result = handle_command(client, command)
                    print("Comando", command.get("id"), result.get("status"))
                except Exception as exc:
                    print("Comando não concluído:", str(exc)[:220])
            time.sleep(3)
        except KeyboardInterrupt:
            print("Encerrando ponte local.")
            return 0
        except Exception as exc:
            print("AVISO:", str(exc)[:220])
            time.sleep(10)


if __name__ == "__main__":
    sys.exit(main())
