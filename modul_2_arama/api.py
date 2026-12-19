import sys
from pathlib import Path

PROJE_KLASORU = Path(__file__).resolve().parents[1]
if str(PROJE_KLASORU) not in sys.path:
    sys.path.insert(0, str(PROJE_KLASORU))

from flask import Flask, jsonify, request

from modul_1_veri.indeks import VARSAYILAN_INDEKS, indeksi_yukle
from .arama import ara


def uygulama_olustur(indeks_yolu: Path = VARSAYILAN_INDEKS) -> Flask:
    uygulama = Flask(__name__)
    indeks = indeksi_yukle(indeks_yolu)

    @uygulama.get("/api/arama")
    def arama_endpoint():
        sorgu = request.args.get("q", "").strip()
        yontem = request.args.get("yontem", "ltc.ntc")
        if not sorgu:
            return jsonify({"hata": "q parametresi gerekli."}), 400
        try:
            sonuclar = ara(indeks, sorgu, yontem, 10)
        except ValueError as hata:
            return jsonify({"hata": str(hata)}), 400
        return jsonify({
            "sorgu": sorgu,
            "yontem": yontem,
            "sonuclar": [
                {
                    "id": sonuc.belge_id,
                    "ad": sonuc.ad,
                    "kategori": sonuc.kategori,
                    "malzemeler": sonuc.malzemeler,
                    "adimlar": sonuc.adimlar,
                    "skor": round(sonuc.skor, 8),
                }
                for sonuc in sonuclar
            ],
        })

    return uygulama


app = uygulama_olustur() if VARSAYILAN_INDEKS.is_file() else None


if __name__ == "__main__":
    if app is None:
        raise SystemExit("Önce python -m modul_1_veri.indeks komutuyla indeks oluşturun.")
    app.run()
