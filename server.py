"""Backend da Etapa 2: as chaves da Plaid ficam SÓ aqui (variáveis de ambiente / .env).

O navegador nunca vê o Client ID nem o secret: ele chama GET /api/dados e recebe
contas e transações já organizadas. Sem chaves, devolve os dados fictícios locais.

Uso:  python server.py   ->  http://localhost:8000
Só biblioteca padrão do Python, sem instalar nada.
"""
import json
import os
import time
import urllib.request
import urllib.error
from datetime import date, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

BASE = Path(__file__).parent
PLAID = "https://sandbox.plaid.com"  # só Sandbox: dados fictícios
INSTITUICAO = "ins_109508"  # First Platypus Bank (banco de teste da Plaid)
CATEGORIAS = {
    "FOOD_AND_DRINK": "Alimentação", "RENT_AND_UTILITIES": "Moradia", "TRANSPORTATION": "Transporte",
    "TRAVEL": "Viagem", "ENTERTAINMENT": "Lazer", "MEDICAL": "Saúde", "INCOME": "Renda",
    "GENERAL_MERCHANDISE": "Compras", "PERSONAL_CARE": "Cuidados pessoais",
    "LOAN_PAYMENTS": "Pagamentos", "TRANSFER_IN": "Transferência", "TRANSFER_OUT": "Transferência",
    "BANK_FEES": "Tarifas", "GENERAL_SERVICES": "Serviços", "HOME_IMPROVEMENT": "Casa",
}
_cache = {"t": 0, "dados": None}


def carregar_env():
    arq = BASE / ".env"
    if arq.exists():
        for linha in arq.read_text(encoding="utf-8").splitlines():
            linha = linha.strip()
            if linha and not linha.startswith("#") and "=" in linha:
                k, v = linha.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"'))


def plaid(caminho, corpo):
    corpo = {"client_id": os.environ["PLAID_CLIENT_ID"], "secret": os.environ["PLAID_SECRET"], **corpo}
    req = urllib.request.Request(PLAID + caminho, json.dumps(corpo).encode(), {"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        erro = json.load(e)
        raise RuntimeError(f"Plaid {caminho}: {erro.get('error_code')}")


def dados_plaid():
    pub = plaid("/sandbox/public_token/create", {
        "institution_id": INSTITUICAO, "initial_products": ["transactions"]})["public_token"]
    token = plaid("/item/public_token/exchange", {"public_token": pub})["access_token"]
    contas = plaid("/accounts/balance/get", {"access_token": token})["accounts"]
    fim, ini = date.today(), date.today() - timedelta(days=30)
    for _ in range(10):  # a Plaid leva alguns segundos para preparar as transações
        try:
            tr = plaid("/transactions/get", {"access_token": token, "start_date": str(ini), "end_date": str(fim)})
            break
        except RuntimeError as e:
            if "PRODUCT_NOT_READY" not in str(e):
                raise
            time.sleep(2)
    else:
        raise RuntimeError("transações não ficaram prontas")
    return {
        "fonte": "Plaid Sandbox (fictício)",
        "contas": [{"id": c["account_id"], "nome": c["name"], "tipo": c["type"],
                    "saldo": c["balances"]["current"] or 0} for c in contas],
        "transacoes": [{
            "d": t["date"], "n": t["name"], "v": t["amount"], "c": t["account_id"],
            "cat": CATEGORIAS.get((t.get("personal_finance_category") or {}).get("primary"), "Outros"),
        } for t in tr["transactions"]],
    }


def dados():
    if "PLAID_CLIENT_ID" in os.environ and "PLAID_SECRET" in os.environ:
        if _cache["dados"] and time.time() - _cache["t"] < 600:
            return _cache["dados"]
        try:
            _cache.update(t=time.time(), dados=dados_plaid())
            return _cache["dados"]
        except Exception as e:  # nunca devolve a mensagem completa, só o motivo curto
            print("Falha na Plaid, usando dados locais:", e)
    return json.loads((BASE / "dados_ficticios.json").read_text(encoding="utf-8"))


ESTATICOS = {"/": "index.html", "/index.html": "index.html", "/dados_ficticios.json": "dados_ficticios.json"}
TIPOS = {".html": "text/html; charset=utf-8", ".json": "application/json; charset=utf-8"}


class H(BaseHTTPRequestHandler):
    def responder(self, corpo, tipo, status=200):
        self.send_response(status)
        self.send_header("Content-Type", tipo)
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(corpo)

    def do_GET(self):
        caminho = self.path.split("?")[0]
        if caminho == "/api/dados":
            return self.responder(json.dumps(dados(), ensure_ascii=False).encode(), TIPOS[".json"])
        if caminho in ESTATICOS:  # lista fechada: .env e server.py nunca são servidos
            arq = BASE / ESTATICOS[caminho]
            return self.responder(arq.read_bytes(), TIPOS[arq.suffix])
        self.responder(b"Nao encontrado", "text/plain", 404)


if __name__ == "__main__":
    carregar_env()
    modo = "Plaid Sandbox" if "PLAID_CLIENT_ID" in os.environ else "dados locais fictícios (sem chaves)"
    porta = int(os.environ.get("PORT", 8000))
    print(f"Servidor em http://localhost:{porta} · modo: {modo}")
    ThreadingHTTPServer(("127.0.0.1", porta), H).serve_forever()
