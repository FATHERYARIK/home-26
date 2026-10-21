"""Минимальный клиент JSON API Archicad 29 + аддона Tapir (без зависимостей).

Archicad слушает http://127.0.0.1:19723 (или следующий свободный порт до 19743), пока открыт
проект. Единицы API — метры и радианы.

    from ac import AC
    ac = AC()
    ac.api("GetAllElements")                       # официальная команда API.*
    ac.tapir("CreateWalls", {"wallsData": [...]})  # команда аддона Tapir
"""

from __future__ import annotations

import json
import urllib.request

PORTS = range(19723, 19744)


class ArchicadError(RuntimeError):
    pass


class AC:
    def __init__(self, port: int | None = None) -> None:
        self.url = f"http://127.0.0.1:{port or self._find_port()}"

    @staticmethod
    def _find_port() -> int:
        for port in PORTS:
            try:
                AC._post(f"http://127.0.0.1:{port}", {"command": "API.IsAlive"}, timeout=1)
                return port
            except OSError:
                continue
        raise ArchicadError("Archicad не отвечает: откройте проект в Archicad 29")

    @staticmethod
    def _post(url: str, payload: dict, timeout: float = 120) -> dict:
        req = urllib.request.Request(
            url, data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"}
        )
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read())

    def api(self, command: str, parameters: dict | None = None) -> dict:
        payload = {"command": f"API.{command}"}
        if parameters is not None:
            payload["parameters"] = parameters
        res = self._post(self.url, payload)
        if not res.get("succeeded"):
            raise ArchicadError(f"{command}: {res.get('error')}")
        return res.get("result", {})

    def tapir(self, command: str, parameters: dict | None = None) -> dict:
        res = self.api(
            "ExecuteAddOnCommand",
            {
                "addOnCommandId": {"commandNamespace": "TapirCommand", "commandName": command},
                "addOnCommandParameters": parameters or {},
            },
        )["addOnCommandResponse"]
        if isinstance(res, dict) and res.get("success") is False:
            raise ArchicadError(f"{command}: {res.get('error')}")
        return res
