from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlparse
import argparse
import json
import os
import sys

import calculadora_probabilidad as calculadora

ROOT = Path(__file__).resolve().parent


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def do_POST(self):
        if urlparse(self.path).path != "/api/calcular":
            self.send_error(404)
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0 or length > 32_000:
                raise ValueError("Solicitud vacía o demasiado grande.")
            body = json.loads(self.rfile.read(length))
            tipo=body["tipo"]; params=body["parametros"]
            if tipo=="descriptiva":
                datos=calculadora.calcular_descriptiva_web(params)
                datos["probability"]=None
            else:
                calculo_tipo=tipo; calculo_params=params
                if tipo=="proceso_poisson":
                    calculo_tipo="poisson"; calculo_params={"lam":float(params["lam"])*float(params["t"])}
                datos=calculadora.calcular_distribucion_web(tipo,params)
                prob=calculadora.probabilidad_web(
                    datos, body["evento"], float(body["a"]),
                    float(body["b"]) if body.get("b") not in (None, "") else None,
                    calculo_tipo, calculo_params,
                )
                datos["probability"]=prob
            datos["event"] = body["evento"]
            self._json(200, datos)
        except (ValueError, KeyError, TypeError, json.JSONDecodeError, OverflowError) as exc:
            self._json(400, {"error": str(exc)})

    def _json(self, status, data):
        raw = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def log_message(self, fmt, *args):
        print(f"{self.address_string()} - {fmt % args}")


def main():
    parser = argparse.ArgumentParser(description="Calculadora de probabilidad web")
    parser.add_argument("--host", default="127.0.0.1", help="Dirección de escucha (127.0.0.1 local; 0.0.0.0 red)")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    os.chdir(ROOT)
    server = ThreadingHTTPServer((args.host, args.port), Handler)
    print(f"Calculadora disponible en http://localhost:{args.port}")
    print("Presiona Ctrl+C para detenerla.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServidor detenido.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
