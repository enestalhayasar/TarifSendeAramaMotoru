import re
import unicodedata


TURKCE_I = str.maketrans({"I": "ı", "İ": "i"})
KELIME = re.compile(r"[^\W\d_]+")


def kelimelere_ayir(metin: str) -> list[str]:
    """Türkçe küçük harfe çevir ve tekrarları koruyarak kelimeleri çıkar."""
    metin = unicodedata.normalize("NFC", metin)
    return KELIME.findall(metin.translate(TURKCE_I).lower())
