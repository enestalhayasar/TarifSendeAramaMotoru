import argparse
from collections.abc import Iterator
from pathlib import Path


VARSAYILAN_VERI = Path(__file__).resolve().parents[1] / "train-00000-of-00001.parquet"
ALANLAR = ("recipe_name", "ingredients", "steps", "category")


def tarifleri_oku(yol: Path) -> Iterator[dict]:
    """Tarifleri belleğe topluca yüklemeden, dosya sırasıyla oku."""
    from pyarrow.parquet import ParquetFile

    with ParquetFile(yol) as dosya:
        eksik = set(ALANLAR) - set(dosya.schema_arrow.names)
        if eksik:
            raise ValueError(f"Eksik Parquet alanları: {', '.join(sorted(eksik))}")

        tarif_id = 0
        for grup in dosya.iter_batches(batch_size=1024, columns=list(ALANLAR)):
            for tarif in grup.to_pylist():
                tarif_id += 1
                yield {
                    "id": tarif_id,
                    "ad": tarif["recipe_name"] or "",
                    "malzemeler": [metin for metin in tarif["ingredients"] or [] if metin],
                    "adimlar": [metin for metin in tarif["steps"] or [] if metin],
                    "kategori": tarif["category"] or "",
                }


def main():
    from itertools import islice

    parser = argparse.ArgumentParser(description="Parquet dosyasından örnek tarifler göster.")
    parser.add_argument("--veri", type=Path, default=VARSAYILAN_VERI)
    args = parser.parse_args()
    for tarif in islice(tarifleri_oku(args.veri), 3):
        print(f"{tarif['id']}. {tarif['ad']}")
        print("Malzemeler:", ", ".join(tarif["malzemeler"]))
        print("İlk adım:", next(iter(tarif["adimlar"]), "Belirtilmemiş"))


if __name__ == "__main__":
    main()
