# Tarif Sende Arama Motoru

Türkçe yemek tariflerini tarif adı ve malzemelerine göre arar. Web arayüzü, seçilen sıralama yöntemiyle en ilgili 10 tarifi gösterir.

## Ön Koşullar

- Git, Python 3.12 veya 3.13 ve internet bağlantısı.
- Ek sistem bağımlılığı ve ortam değişkeni gerekmez.

## Kurulum

1. Aşağıdaki komutları sırayla çalıştırarak depoyu klonlayın ve proje klasörüne girin.

   ```text
   git clone https://github.com/enestalhayasar/TarifSendeAramaMotoru TarifSendeAramaMotoru
   cd TarifSendeAramaMotoru
   ```

   Windows PowerShell'de `Test-Path .\requirements.txt` komutu `True` döndürürse doğru klasördesiniz.

2. Sanal ortam oluşturun.

   **Windows PowerShell**

   ```powershell
   python -m venv .venv
   ```

   **macOS / Linux**

   ```bash
   python3 -m venv .venv
   ```

3. Paketleri yükleyin. Komutlar sanal ortamdaki Python'u doğrudan kullanır.

   **Windows PowerShell**

   ```powershell
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

   **macOS / Linux**

   ```bash
   .venv/bin/python -m pip install -r requirements.txt
   ```

## Veri Hazırlığı

Aşağıdaki komut, yerel veri dosyası yoksa Ethosoft Turkish Recipe Corpus veri setinin `structured` bölümünü indirir ve arama indeksini oluşturur.

**Windows PowerShell**

```powershell
.\.venv\Scripts\python.exe -m modul_1_veri.indeks
```

**macOS / Linux**

```bash
.venv/bin/python -m modul_1_veri.indeks
```

Terminalde tarif ve terim sayısı yazdırılınca işlem tamamlanmıştır. Oluşan indeks `modul_1_veri/tarif_indeksi.json` konumundadır.

Otomatik indirme başarısız olursa [Parquet dosyasını](https://huggingface.co/datasets/Ethosoft/Turkish-Recipe-Corpus/resolve/main/structured/train-00000-of-00001.parquet?download=true) `train-00000-of-00001.parquet` adıyla `README.md` ile aynı klasöre kaydedin ve indeks komutunu yeniden çalıştırın.

## Çalıştırma

**Windows PowerShell**

```powershell
.\.venv\Scripts\python.exe -m modul_3_arayuz_deney.serve
```

**macOS / Linux**

```bash
.venv/bin/python -m modul_3_arayuz_deney.serve
```

Terminal açıkken tarayıcıda [http://127.0.0.1:8000/](http://127.0.0.1:8000/) adresine gidin. Kurulumu doğrulamak için `tavuk patates` aramasını deneyin. Sunucuyu `Ctrl+C` ile durdurabilirsiniz.

## Proje Yapısı

```text
TarifSendeAramaMotoru/
├── README.md
├── requirements.txt
├── .gitignore
├── modul_1_veri/           # Veri okuma ve indeks
├── modul_2_arama/          # Arama ve sıralama
└── modul_3_arayuz_deney/   # Web arayüzü ve deneyler
```
