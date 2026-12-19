import sys
import math
from pathlib import Path
from statistics import mean, median

PROJE_KLASORU = Path(__file__).resolve().parents[1]
if str(PROJE_KLASORU) not in sys.path:
    sys.path.insert(0, str(PROJE_KLASORU))

from modul_1_veri.indeks import VARSAYILAN_INDEKS, indeksi_yukle
from modul_1_veri.metin import kelimelere_ayir
from modul_2_arama.arama import (
    agirliklandir,
    ara,
    nokta_carpimi,
    sorgu_vektoru,
)


ORNEK_SORGULAR = ("tavuk patates", "balık limon", "et soğan", "mercimek havuç", "domates biber")


def ilgili_belgeleri_bul(indeks: dict, sorgu: str) -> set[int]:
    """Tüm sorgu terimlerini içeren tariflere otomatik alakalılık etiketi verir."""
    sorgu_terimleri = set(kelimelere_ayir(sorgu))
    ilgili = set()
    for belge in indeks["belgeler"]:
        metin = " ".join([belge["ad"], *belge["malzemeler"]])
        if sorgu_terimleri <= set(kelimelere_ayir(metin)):
            ilgili.add(belge["id"])
    return ilgili


def precision_at_10(belge_ids: list[int], ilgili: set[int]) -> float:
    return sum(belge_id in ilgili for belge_id in belge_ids[:10]) / 10


def recall_at_10(belge_ids: list[int], ilgili: set[int]) -> float:
    if not ilgili:
        return 0.0
    return sum(belge_id in ilgili for belge_id in belge_ids[:10]) / len(ilgili)


def ndcg_at_10(belge_ids: list[int], ilgili: set[int]) -> float:
    if not ilgili:
        return 0.0
    dcg = sum(
        1 / math.log2(sira + 2)
        for sira, belge_id in enumerate(belge_ids[:10])
        if belge_id in ilgili
    )
    ideal_sayi = min(10, len(ilgili))
    idcg = sum(1 / math.log2(sira + 2) for sira in range(ideal_sayi))
    return dcg / idcg if idcg else 0.0


def ara_l2(indeks: dict, sorgu: str, normalize_et: bool) -> list[tuple[int, float, int]]:
    """ltc.ntc'nin belge normalizasyonu açık/kapalı varyantını çalıştırır."""
    sorgu_v = sorgu_vektoru(sorgu, indeks["idf"], "ltc.ntc")
    sonuclar = []
    for belge in indeks["belgeler"]:
        belge_v = agirliklandir(
            belge["tf"], indeks["idf"], logaritmik_tf=True, normalize_et=normalize_et
        )
        skor = nokta_carpimi(belge_v, sorgu_v)
        if skor > 0:
            sonuclar.append((belge["id"], skor, belge["kelime_sayisi"]))
    sonuclar.sort(key=lambda sonuc: (-sonuc[1], sonuc[0]))
    return sonuclar[:10]


def calistir():
    indeks = indeksi_yukle(VARSAYILAN_INDEKS)
    etiketler = {sorgu: ilgili_belgeleri_bul(indeks, sorgu) for sorgu in ORNEK_SORGULAR}
    belge_uzunluklari = {belge["id"]: belge["kelime_sayisi"] for belge in indeks["belgeler"]}
    uzunluk_esigi = median(belge_uzunluklari.values())
    print(f"Tarif sayısı: {indeks['belge_sayisi']} | Uzunluk medyanı: {uzunluk_esigi:g}")
    for sorgu, ilgili in etiketler.items():
        print(f"  {sorgu}: {len(ilgili)} otomatik ilgili tarif")
    ltc_sonuclari = {}
    for yontem in ("tfidf", "ltc.ntc", "nnc.atc"):
        precisionlar = []
        recallar = []
        ndcgler = []
        for sorgu, ilgili in etiketler.items():
            sonuclar = ara(indeks, sorgu, yontem, 10)
            ids = [s.belge_id for s in sonuclar]
            if yontem == "ltc.ntc":
                ltc_sonuclari[sorgu] = ids
            precisionlar.append(precision_at_10(ids, ilgili))
            recallar.append(recall_at_10(ids, ilgili))
            ndcgler.append(ndcg_at_10(ids, ilgili))
        print(
            f"{yontem}: Precision@10 = {mean(precisionlar):.4f} | "
            f"Recall@10 = {mean(recallar):.4f} | "
            f"nDCG@10 = {mean(ndcgler):.4f}"
        )

    print("L2 normalizasyonu deneyi (ltc.ntc belge tarafı):")
    for normalize_et in (False, True):
        precisionlar = []
        ndcgler = []
        uzunluklar = []
        for sorgu, ilgili in etiketler.items():
            ids = (ltc_sonuclari[sorgu] if normalize_et
                   else [sonuc[0] for sonuc in ara_l2(indeks, sorgu, False)])
            precisionlar.append(precision_at_10(ids, ilgili))
            ndcgler.append(ndcg_at_10(ids, ilgili))
            uzunluklar.extend(belge_uzunluklari[belge_id] for belge_id in ids)
        etiket = "açık" if normalize_et else "kapalı"
        kisa_sayi = sum(uzunluk <= uzunluk_esigi for uzunluk in uzunluklar)
        print(
            f"  L2 {etiket}: Precision@10 = {mean(precisionlar):.4f} | "
            f"nDCG@10 = {mean(ndcgler):.4f} | "
            f"İlk 10 ortalama kelime sayısı = {mean(uzunluklar) if uzunluklar else 0:.1f} | "
            f"Kısa = {kisa_sayi} | Uzun = {len(uzunluklar) - kisa_sayi}"
        )


if __name__ == "__main__":
    calistir()
