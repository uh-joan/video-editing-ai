"""Puja la branca main a GitHub (origin) sense necessitar git instal·lat: fa servir dulwich (tools/gitenv).

Ús (des de l'arrel del projecte):
  tools/gitenv/bin/python tools/puja_github.py

Demana l'usuari de GitHub i un token d'accés personal (github.com → Settings → Developer settings →
Personal access tokens → Fine-grained, amb permís "Contents: Read and write" sobre el repositori).
El token no es mostra, no es desa enlloc i no queda a l'historial del terminal.
"""
import getpass
from dulwich import porcelain
from dulwich.repo import Repo

r = Repo(".")
url = r.get_config().get((b"remote", b"origin"), b"url").decode()
print(f"Repositori: {url}")
usuari = input("Usuari de GitHub [uh-joan]: ").strip() or "uh-joan"
token = getpass.getpass("Token de GitHub (no es veurà): ").strip()
res = porcelain.push(r, url, b"refs/heads/main:refs/heads/main", username=usuari, password=token)
errors = {k: v for k, v in (res.ref_status or {}).items() if v}
print("Fet: main pujada a GitHub." if not errors else f"Errors: {errors}")
