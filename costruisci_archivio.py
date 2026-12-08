import gzip
import json
import os
import sys
from collections import defaultdict
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
DATI = BASE / "dati"
OUT = BASE / "build"
OUT.mkdir(exist_ok=True)
MAX_FILM = 10000
MIN_VOTI = 3000
ATTORI_MAX = 8
RUOLI = {"director": "R", "actor": "A", "actress": "A", "composer": "M", "cinematographer": "F"}
BLOCCHI = 5


def righe_gz(nome):
    with gzip.open(DATI / nome, "rt", encoding="utf-8") as f:
        next(f)
        for riga in f:
            yield riga.rstrip("\n").split("\t")


def salva(nome, dati):
    (OUT / nome).write_text(json.dumps(dati, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


def carica(nome):
    return json.loads((OUT / nome).read_text(encoding="utf-8"))


def fase_film():
    voti = {}
    for t, media, n in righe_gz("title.ratings.tsv.gz"):
        if int(n) >= MIN_VOTI:
            voti[t] = (float(media), int(n))
    film = {}
    for t, tipo, titolo, originale, adulto, anno, _, durata, generi in righe_gz("title.basics.tsv.gz"):
        if tipo != "movie" or adulto == "1" or t not in voti or anno == "\\N":
            continue
        film[t] = {"t": titolo, "o": originale, "y": int(anno), "d": int(durata) if durata.isdigit() else None,
                   "g": [] if generi == "\\N" else generi.split(","), "r": voti[t][0], "v": voti[t][1]}
    scelti = sorted(film, key=lambda k: -film[k]["v"])[:MAX_FILM]
    salva("film.json", {k: film[k] for k in scelti})
    print("film", len(scelti))


def fase_titoli():
    film = carica("film.json")
    priorita = {"imdbDisplay": 0, "\\N": 1}
    scelti = {}
    with open(OUT / "akas_it.tsv", encoding="utf-8") as f:
        for riga in f:
            t, _, titolo, regione, _, tipi, attributi, _ = riga.rstrip("\n").split("\t")
            if t not in film or "working" in tipi or "alternative" in tipi or "literal" in attributi:
                continue
            p = priorita.get(tipi, 2)
            if t not in scelti or p < scelti[t][0]:
                scelti[t] = (p, titolo)
    salva("titoli_it.json", {t: v[1] for t, v in scelti.items()})
    print("titoli italiani", len(scelti))


def fase_crediti(blocco):
    film = set(carica("film.json"))
    percorso = DATI / "title.principals.tsv"
    totale = os.path.getsize(percorso)
    inizio = totale * blocco // BLOCCHI
    fine = totale * (blocco + 1) // BLOCCHI
    crediti = []
    with open(percorso, "rb") as f:
        f.seek(inizio)
        if inizio:
            f.readline()
        while f.tell() <= fine:
            riga = f.readline()
            if not riga:
                break
            campi = riga.decode("utf-8").rstrip("\n").split("\t", 4)
            if len(campi) < 4 or campi[0] not in film or campi[3] not in RUOLI:
                continue
            codice = RUOLI[campi[3]]
            if codice == "A" and int(campi[1]) > ATTORI_MAX:
                continue
            crediti.append([campi[0], campi[2], codice, int(campi[1])])
    salva(f"crediti_{blocco}.json", crediti)
    print("blocco", blocco, len(crediti))


def fase_nomi():
    crediti = [c for b in range(BLOCCHI) for c in carica(f"crediti_{b}.json")]
    conteggio = defaultdict(set)
    for t, n, c, _ in crediti:
        conteggio[n].add(t)
    tenere = {n for n, fs in conteggio.items() if len(fs) >= 2} | {n for _, n, c, _ in crediti if c == "R"}
    nomi = {}
    with gzip.open(DATI / "name.basics.tsv.gz", "rt", encoding="utf-8") as f:
        next(f)
        for riga in f:
            n, nome, _ = riga.split("\t", 2)
            if n in tenere:
                nomi[n] = nome
    salva("nomi.json", nomi)
    print("persone", len(nomi))


def fase_unisci():
    film = carica("film.json")
    titoli = carica("titoli_it.json")
    nomi = carica("nomi.json")
    crediti = defaultdict(list)
    for b in range(BLOCCHI):
        for t, n, c, o in carica(f"crediti_{b}.json"):
            if n in nomi:
                crediti[t].append((n, c, o))
    indice, persone, righe = {}, [], []
    for t in sorted(film, key=lambda k: -film[k]["v"]):
        f = film[t]
        voci = {}
        for n, c, o in sorted(crediti[t], key=lambda x: ("RAMF".index(x[1]), x[2])):
            if n not in indice:
                indice[n] = len(persone)
                persone.append(nomi[n])
            i = indice[n]
            if c not in voci.get(i, ""):
                voci[i] = voci.get(i, "") + c
        titolo = titoli.get(t, f["t"])
        originale = f["o"] if f["o"] != titolo else ""
        righe.append([titolo, originale, f["y"], f["d"], f["r"], f["v"], ",".join(f["g"]), [[i, r] for i, r in voci.items()], t])
    salva("archivio.json", {"persone": persone, "film": righe})
    print("archivio", len(righe), "film", len(persone), "persone", (OUT / "archivio.json").stat().st_size // 1024, "KB")


if __name__ == "__main__":
    fase = sys.argv[1]
    if fase == "crediti":
        fase_crediti(int(sys.argv[2]))
    else:
        {"film": fase_film, "titoli": fase_titoli, "nomi": fase_nomi, "unisci": fase_unisci}[fase]()
