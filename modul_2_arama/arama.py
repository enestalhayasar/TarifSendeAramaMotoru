import argparse
import math
import re
from dataclasses import dataclass
from pathlib import Path

from modul_1_veri.indeks import VARSAYILAN_INDEKS, indeksi_yukle
from modul_1_veri.metin import kelimelere_ayir


@dataclass(frozen=True)
class AramaSonucu:
    belge_id: int
    ad: str
    kategori: str
    malzemeler: list[str]
    adimlar: list[str]
    skor: float


def l2_norm(vektor: dict[str, float]) -> float:
    return math.sqrt(sum(deger * deger for deger in vektor.values()))


def normalize(vektor: dict[str, float]) -> dict[str, float]:
    norm = l2_norm(vektor)
    if norm == 0:
        return {}
    return {terim: deger / norm for terim, deger in vektor.items()}


def nokta_carpimi(sol: dict[str, float], sag: dict[str, float]) -> float:
    if len(sol) > len(sag):
        sol, sag = sag, sol
    return sum(deger * sag.get(terim, 0.0) for terim, deger in sol.items())


def sorgu_tf(kelimeler: list[str]) -> dict[str, int]:
    sayac: dict[str, int] = {}
    for kelime in kelimeler:
        sayac[kelime] = sayac.get(kelime, 0) + 1
    return sayac


def agirliklandir(
    tf: dict[str, int],
    idf: dict[str, float],
    *,
    logaritmik_tf: bool,
    normalize_et: bool,
) -> dict[str, float]:
    agirliklar = {}
    for terim, tekrar in tf.items():
        if terim not in idf:
            continue
        yerel_tf = 1 + math.log10(tekrar) if logaritmik_tf else tekrar
        agirliklar[terim] = yerel_tf * idf[terim]
    return normalize(agirliklar) if normalize_et else agirliklar


def belge_vektoru(belge: dict, idf: dict[str, float], yontem: str) -> dict[str, float]:
    if yontem == "tfidf":
        return agirliklandir(belge["tf"], idf, logaritmik_tf=False, normalize_et=False)
    if yontem == "ltc.ntc":
        return agirliklandir(belge["tf"], idf, logaritmik_tf=True, normalize_et=True)
    if yontem == "nnc.atc":
        return normalize({t: float(n) for t, n in belge["tf"].items()})
    raise ValueError(f"Bilinmeyen yöntem: {yontem}")


def sorgu_vektoru(sorgu: str, idf: dict[str, float], yontem: str) -> dict[str, float]:
    tf = sorgu_tf(kelimelere_ayir(sorgu))
    if yontem == "tfidf":
        return agirliklandir(tf, idf, logaritmik_tf=False, normalize_et=False)
    if yontem == "ltc.ntc":
        return agirliklandir(tf, idf, logaritmik_tf=False, normalize_et=True)
    if yontem == "nnc.atc":
        en_yuksek = max(tf.values(), default=0)
        if not en_yuksek:
            return {}
        return normalize({
            t: (0.5 + 0.5 * n / en_yuksek) * idf[t]
            for t, n in tf.items() if t in idf
        })
    raise ValueError(f"Bilinmeyen yöntem: {yontem}")


def ara(indeks: dict, sorgu: str, yontem: str = "ltc.ntc", limit: int = 10) -> list[AramaSonucu]:
    sorgu_v = sorgu_vektoru(sorgu, indeks["idf"], yontem)
    if not sorgu_v:
        return []

    sonuclar = []
    for belge in indeks["belgeler"]:
        belge_v = belge_vektoru(belge, indeks["idf"], yontem)
        skor = nokta_carpimi(belge_v, sorgu_v)
        if skor <= 0:
            continue
        sonuclar.append(AramaSonucu(
            belge_id=belge["id"], ad=belge["ad"], kategori=belge["kategori"],
            malzemeler=belge["malzemeler"], adimlar=belge["adimlar"], skor=skor,
        ))
    sonuclar.sort(key=lambda sonuc: (-sonuc.skor, sonuc.belge_id))
    return sonuclar[:limit]


def main():
    parser = argparse.ArgumentParser(description="İndeksteki tariflerde TF-IDF araması yap.")
    parser.add_argument("sorgu", nargs="+", help="Aranacak kelimeler")
    parser.add_argument("--yontem", choices=("tfidf", "ltc.ntc", "nnc.atc"), default="ltc.ntc")
    parser.add_argument("--indeks", type=Path, default=VARSAYILAN_INDEKS)
    args = parser.parse_args()
    indeks = indeksi_yukle(args.indeks)
    for sira, sonuc in enumerate(ara(indeks, " ".join(args.sorgu), args.yontem), 1):
        print(f"{sira}. {sonuc.ad} | {sonuc.skor:.6f}")


if __name__ == "__main__":
    main()
