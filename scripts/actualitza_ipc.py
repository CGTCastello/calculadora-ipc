#!/usr/bin/env python3
"""Descarrega l'IPC general de la província de Castelló (INE, taula 24081)
i escriu data/ipc.json amb les mitjanes anuals i l'última dada mensual.

Només usa la biblioteca estàndard. Si la resposta de l'INE no té la forma
esperada, avorta sense tocar el JSON existent.
"""

import json
import sys
import unicodedata
import urllib.request
from datetime import date
from pathlib import Path

TAULA = 24081
URL = f"https://servicios.ine.es/wstempus/js/ES/DATOS_TABLA/{TAULA}?nult=400"
EIXIDA = Path(__file__).resolve().parent.parent / "data" / "ipc.json"
MESOS = ["gener", "febrer", "març", "abril", "maig", "juny", "juliol",
         "agost", "setembre", "octubre", "novembre", "desembre"]


def norm(s):
    return unicodedata.normalize("NFKD", s.lower()).encode("ascii", "ignore").decode()


def falla(msg):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(1)


def main():
    req = urllib.request.Request(URL, headers={"User-Agent": "calculadora-ipc"})
    with urllib.request.urlopen(req, timeout=120) as r:
        series = json.load(r)

    candidates = [s for s in series
                  if "castell" in norm(s.get("Nombre", ""))
                  and "indice general" in norm(s.get("Nombre", ""))
                  and norm(s.get("Nombre", "")).rstrip(". ").endswith("indice")]
    if len(candidates) != 1:
        falla(f"esperava 1 sèrie de Castelló, n'he trobat {len(candidates)}")
    serie = candidates[0]

    mensual = {}
    for p in serie.get("Data") or []:
        if p.get("Valor") is None or not 1 <= p.get("FK_Periodo", 0) <= 12:
            continue
        mensual[f"{p['Anyo']}-{p['FK_Periodo']:02d}"] = p["Valor"]
    if len(mensual) < 200:
        falla(f"només {len(mensual)} mesos, esperava una sèrie llarga")

    ultim = max(mensual)
    if not 60 <= mensual[ultim] <= 200:
        falla(f"últim valor implausible: {mensual[ultim]}")

    per_any = {}
    for ym, v in mensual.items():
        per_any.setdefault(ym[:4], []).append(v)
    # Només anys complets: la mitjana d'un any a mitges no és comparable.
    anual = {a: round(sum(v) / len(v), 3)
             for a, v in sorted(per_any.items()) if len(v) == 12}
    base = min(anual, key=lambda a: abs(anual[a] - 100))

    any_u, mes_u = ultim.split("-")
    dades = {
        "font": {
            "nom": "INE — IPC. Índex general, província de Castelló",
            "url": f"https://www.ine.es/jaxiT3/Tabla.htm?t={TAULA}",
            "serie": serie.get("COD"),
            "base": base,
        },
        "actualitzat": date.today().isoformat(),
        "ultim": {
            "periode": ultim,
            "etiqueta": f"{MESOS[int(mes_u) - 1]} {any_u}",
            "valor": mensual[ultim],
        },
        "anual": anual,
    }

    nou = json.dumps(dades, ensure_ascii=False, indent=2) + "\n"
    if EIXIDA.exists():
        vell = json.loads(EIXIDA.read_text(encoding="utf-8"))
        if vell.get("ultim") == dades["ultim"] and vell.get("anual") == anual:
            print(f"Sense canvis (última dada: {ultim}).")
            return
    EIXIDA.parent.mkdir(parents=True, exist_ok=True)
    EIXIDA.write_text(nou, encoding="utf-8")
    print(f"Actualitzat: última dada {ultim} = {mensual[ultim]}")


if __name__ == "__main__":
    main()
