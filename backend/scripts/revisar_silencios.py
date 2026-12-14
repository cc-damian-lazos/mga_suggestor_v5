"""Lista rasgos que el texto de un guideline nombra y la ficha del market no menciona.

No decide nada: cada línea hay que leerla ("New Mexico" o "paquete" son falsos positivos).
Uso, desde backend/:  .venv/bin/python scripts/revisar_silencios.py
"""
import json, re, collections
from mga_suggestor import matching as M
from mga_suggestor.paths import official_dir
PAT = {
 "hotshot": r"hot ?-?shot", "dumps / arena y grava": r"\bdumps?\b|arena|grava|sand|gravel|volteo",
 "auto hauler": r"auto ?haul|car haul|transportistas? de (autos|autom)", "mudanzas": r"household|mudanza|enseres|movers",
 "materiales peligrosos / combustible": r"haz ?-?mat|hazardous|peligros|combustible|fuel|chemical",
 "pasajeros": r"pasajer|passenger|\bbus(es)?\b|public auto|nemt", "grúas": r"tow|gr[uú]as|wrecker|remolque|reposses",
 "box / straight trucks": r"box ?truck|straight truck", "pickups": r"pick ?-?ups?\b|dually", "cargo vans": r"cargo ?vans?",
 "reparto / última milla": r"amazon|last ?mile|courier|última milla|paquet|expedit",
 "RVs": r"\brvs?\b|recreativo|travel trailer",
 "licencias mexicanas": r"(?<!new )mexic|\bMX\b",
}
sets, ms = {}, {}
for f in sorted(official_dir().glob("*.json")):
    d = json.load(open(f))
    for s in d.get("guidelineSets",[]): sets[s["slug"]] = s
    for m in d.get("markets",[]): ms[m["slug"]] = m
def raws(o):
    if isinstance(o, dict):
        if "rawText" in o: yield o["file"], " ".join(o["rawText"].split())
        for v in o.values(): yield from raws(v)
    elif isinstance(o, list):
        for v in o: yield from raws(v)
class P:  # cliente establecido ficticio, solo para preguntar si la ficha habla del rasgo
    state = "TX"; yearsInBusiness = 5
    def is_new_venture(self): return False
found = collections.defaultdict(list)
for slug, m in ms.items():
    pf = m["prefilter"]
    for trait, pat in PAT.items():
        if trait == "licencias mexicanas":
            d = pf.get("drivers") or {}
            silent = d.get("mexican") in (None, "not_applicable") and not d.get("mexicanStates") and not d.get("usLicenseRequired")
        else:
            P.state = (pf.get("states") or ["TX"])[0]
            silent = not M._menciona(pf, P(), M._RASGOS[trait])
        if not silent: continue
        for sn in m["guidelineSets"]:
            for file, text in raws(sets[sn]):
                mm = re.search(pat, text, re.I if trait != "licencias mexicanas" else 0) or (trait=="licencias mexicanas" and re.search(r"(?<!new )mexic", text, re.I))
                if mm:
                    i = max(0, mm.start() - 70)
                    found[(sn, trait, file, text[i:mm.end() + 70])].append(slug)
for (sn, trait, file, snip), slugs in sorted(found.items()):
    print(f"[{sn} | {trait} | {file} | {len(set(slugs))} mk] {snip}")
print(len(found))
