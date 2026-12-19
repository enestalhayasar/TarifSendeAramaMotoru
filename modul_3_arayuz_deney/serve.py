import sys
from pathlib import Path

from flask import Flask, jsonify, render_template, request

PROJE_KLASORU = Path(__file__).resolve().parents[1]
if str(PROJE_KLASORU) not in sys.path:
    sys.path.insert(0, str(PROJE_KLASORU))

from modul_1_veri.indeks import VARSAYILAN_INDEKS, indeksi_yukle
from modul_2_arama.arama import ara


app = Flask(__name__, template_folder="templates", static_folder="static")
if not VARSAYILAN_INDEKS.is_file():
    raise SystemExit("Önce python -m modul_1_veri.indeks komutuyla indeks oluşturun.")
indeks = indeksi_yukle(VARSAYILAN_INDEKS)


@app.get("/")
def ana_sayfa():
    return render_template("index.html")


@app.get("/api/arama")
def arama():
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
            {"id": s.belge_id, "ad": s.ad, "kategori": s.kategori,
             "malzemeler": s.malzemeler, "adimlar": s.adimlar, "skor": s.skor}
            for s in sonuclar
        ],
    })


if __name__ == "__main__":
    app.run(port=8000)
