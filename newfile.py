import requests
from urllib.parse import quote

def wiki_ara(sorgu, lang="tr"):
    # Wikipedia API kuralları gereği bir User-Agent tanımlamak iyidir
    headers = {
        'User-Agent': 'WikiArastirmaBot/1.0 (iletisim@eposta.com)'
    }
    
    try:
        # ADIM 1: Arama yap, doğru başlığı bul
        search_url = f"https://{lang}.wikipedia.org/w/api.php"
        search_params = {
            "action": "query",
            "format": "json",
            "list": "search",
            "srsearch": sorgu,
            "srlimit": 1,
            "utf8": 1
        }

        r = requests.get(search_url, params=search_params, headers=headers, timeout=15)
        data = r.json()

        if "query" in data and data["query"]["search"]:
            title = data["query"]["search"][0]["title"]

            # ADIM 2: Özet bilgiyi çek
            summary_params = {
                "action": "query",
                "format": "json",
                "titles": title,
                "prop": "extracts",
                "explaintext": True,
                "exintro": True,
                "redirects": 1
            }

            r2 = requests.get(search_url, params=summary_params, headers=headers, timeout=15)
            data2 = r2.json()

            pages = data2["query"]["pages"]
            page = next(iter(pages.values()))

            baslik = page.get("title")
            aciklama = page.get("extract")
            pageid = page.get("pageid", -1)

            if aciklama and pageid > 0:
                link = f"https://{lang}.wikipedia.org/wiki/{quote(title.replace(' ', '_'))}"
                return baslik, aciklama, link

        # Türkçe bulunamazsa ve dil hala Türkçe ise İngilizceye geç
        if lang == "tr":
            print("  (Türkçe bulunamadı, İngilizce deneniyor...)")
            return wiki_ara(sorgu, lang="en")

    except Exception as e:
        print(f"  ⚠️ Hata oluştu: {e}")

    return None, None, None

# Programın ana döngüsü
print("🤖 WIKIPEDIA ARAŞTIRMA ASİSTANI v3.0")
print("=" * 50)

while True:
    soru = input("\n❓ Ne öğrenmek istiyorsun? (q çıkış): ").strip()

    if soru.lower() in ["q", "çık", "exit", "quit"]:
        break

    if not soru:
        continue

    print(f"\n🔍 '{soru}' aranıyor...")
    baslik, aciklama, link = wiki_ara(soru)

    if aciklama:
        print(f"\n{'-' * 50}")
        print(f"📌 BAŞLIK: {baslik}")
        # Çok uzun özetleri ilk 500 karakterle sınırlayabilirsin (opsiyonel)
        print(f"\n🧠 ÖZET: {aciklama[:1000]}{'...' if len(aciklama) > 1000 else ''}")
        print(f"\n🔗 KAYNAK: {link}")
        print(f"{'-' * 50}")
    else:
        print("\n❌ Bilgi bulunamadı.")
