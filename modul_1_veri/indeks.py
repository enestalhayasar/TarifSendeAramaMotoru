import argparse
import json
import math
import shutil
from collections import Counter
from collections.abc import Iterable
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.error import URLError
from urllib.request import urlopen

from .metin import kelimelere_ayir
from .parquet_oku import VARSAYILAN_VERI, tarifleri_oku


VARSAYILAN_INDEKS = Path(__file__).resolve().with_name("tarif_indeksi.json")
VERI_URL = (
    "https://huggingface.co/datasets/Ethosoft/Turkish-Recipe-Corpus/"
    "resolve/main/structured/train-00000-of-00001.parquet?download=true"
)


def veriyi_indir(yol: Path) -> None:
    gecici_yol = None
    try:
        with urlopen(VERI_URL, timeout=60) as yanit, NamedTemporaryFile(
            dir=yol.parent, suffix=".parquet.part", delete=False
        ) as dosya:
            gecici_yol = Path(dosya.name)
            shutil.copyfileobj(yanit, dosya)
        gecici_yol.replace(yol)
    finally:
        if gecici_yol is not None:
            gecici_yol.unlink(missing_ok=True)


def indeks_olustur(tarifler: Iterable[dict]) -> dict:
    belgeler = []
    belge_frekansi = Counter()
    for tarif in tarifler:
        metin = " ".join([tarif["ad"], *tarif["malzemeler"]])
        kelimeler = kelimelere_ayir(metin)
        terim_frekansi = Counter(kelimeler)
        belge_frekansi.update(terim_frekansi.keys())
        belgeler.append({
            **tarif,
            "tf": dict(terim_frekansi),
            "kelime_sayisi": len(kelimeler),
        })

    belge_sayisi = len(belgeler)
    if not belge_sayisi:
        raise ValueError("İndeks oluşturmak için en az bir tarif gerekir.")

    return {
        "surum": 1,
        "belge_sayisi": belge_sayisi,
        "df": dict(belge_frekansi),
        "idf": {
            terim: math.log10(belge_sayisi / df)
            for terim, df in belge_frekansi.items()
        },
        "belgeler": belgeler,
    }


def indeksi_kaydet(indeks: dict, yol: Path = VARSAYILAN_INDEKS) -> None:
    
    gecici_yol = None
    try:
        with NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=yol.parent, delete=False
        ) as dosya:
            gecici_yol = Path(dosya.name)
            json.dump(indeks, dosya, ensure_ascii=False, separators=(",", ":"))
        gecici_yol.replace(yol)
    finally:
        if gecici_yol is not None:
            gecici_yol.unlink(missing_ok=True)


def indeksi_yukle(yol: Path = VARSAYILAN_INDEKS) -> dict:
    with yol.open(encoding="utf-8") as dosya:
        indeks = json.load(dosya)
    if indeks.get("surum") != 1:
        raise ValueError("Desteklenmeyen indeks sürümü.")
    return indeks


def main():
    parser = argparse.ArgumentParser(description="Türkçe tariflerin seyrek indeksini oluştur.")
    parser.add_argument("--veri", type=Path, default=VARSAYILAN_VERI)
    args = parser.parse_args()
    if args.veri == VARSAYILAN_VERI and not args.veri.exists():
        print("Veri seti indiriliyor...", flush=True)
        try:
            veriyi_indir(args.veri)
        except (OSError, URLError) as hata:
            parser.exit(1, f"Veri indirilemedi: {hata}\nREADME.md içindeki indirme adımını izleyin.\n")
    indeks = indeks_olustur(tarifleri_oku(args.veri))
    indeksi_kaydet(indeks)
    print(f"{indeks['belge_sayisi']:,} tarif ve {len(indeks['df']):,} terim indekslendi.")
    print(VARSAYILAN_INDEKS)


if __name__ == "__main__":
    main()
