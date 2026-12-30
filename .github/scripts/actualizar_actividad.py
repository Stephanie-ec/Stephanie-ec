"""Escribe en README.md los 3 repositorios públicos con actividad más reciente.

Solo usa la biblioteca estándar. Variables de entorno (GitHub Actions las define):
GITHUB_REPOSITORY, GITHUB_REPOSITORY_OWNER, GITHUB_API_URL y GITHUB_TOKEN.
"""
import json
import os
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

INICIO = "<!-- ACTIVIDAD:INICIO -->"
FIN = "<!-- ACTIVIDAD:FIN -->"
CANTIDAD = 3
MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]
LIMA = timezone(timedelta(hours=-5))


def leer_repos():
    api = os.environ.get("GITHUB_API_URL", "https://api.github.com")
    usuario = os.environ["GITHUB_REPOSITORY_OWNER"]
    # Este listado solo devuelve repositorios públicos.
    url = f"{api}/users/{usuario}/repos?type=owner&sort=pushed&direction=desc&per_page=100"
    cabeceras = {"Accept": "application/vnd.github+json", "User-Agent": "actualizar-perfil"}
    if os.environ.get("GITHUB_TOKEN"):
        cabeceras["Authorization"] = f"Bearer {os.environ['GITHUB_TOKEN']}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=cabeceras), timeout=30) as r:
        return json.load(r)


def fecha(iso):
    d = datetime.fromisoformat(iso.replace("Z", "+00:00")).astimezone(LIMA)
    return f"{d.day} {MESES[d.month - 1]} {d.year}"


def crear_lista(repos, perfil):
    elegidos = [
        r for r in repos
        if not r["private"] and r["pushed_at"] and r["full_name"].lower() != perfil.lower()
    ]
    elegidos.sort(key=lambda r: r["pushed_at"], reverse=True)
    if not elegidos:
        raise SystemExit("La API no devolvió repositorios; no se cambia el README.")
    return "\n".join(
        f"- [{r['name']}]({r['html_url']}) · {fecha(r['pushed_at'])}" for r in elegidos[:CANTIDAD]
    )


def reemplazar(texto, lista):
    if texto.count(INICIO) != 1 or texto.count(FIN) != 1 or texto.index(INICIO) > texto.index(FIN):
        raise SystemExit("README.md debe tener una vez cada marcador, en orden.")
    antes, resto = texto.split(INICIO)
    _, despues = resto.split(FIN)
    return f"{antes}{INICIO}\n{lista}\n{FIN}{despues}"


def main():
    readme = Path("README.md")
    actual = readme.read_text(encoding="utf-8")
    nuevo = reemplazar(actual, crear_lista(leer_repos(), os.environ["GITHUB_REPOSITORY"]))
    if nuevo == actual:
        print("Sin cambios.")
        return
    readme.write_text(nuevo, encoding="utf-8")
    print("README.md actualizado.")


if __name__ == "__main__":
    main()
