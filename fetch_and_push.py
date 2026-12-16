import json, urllib.request

def get_json(url):
    req = urllib.request.Request(url, headers={
        "User-Agent": "Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 Chrome/126.0 Mobile Safari/537.36",
        "Accept": "application/json"
    })
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))

print("Fetching 114 Surahs...")
try:
    chapters = get_json("https://api.quran.com/api/v4/chapters?language=bn")["chapters"]
    dataset = {"surahs": []}
    for ch in chapters:
        s_num = ch["id"]
        print(f"Surah {s_num}/114...", end="\r")
        url = f"https://api.quran.com/api/v4/verses/by_chapter/{s_num}?words=true&word_fields=text_uthmani,transliteration&translation_fields=text&translations=161&per_page=300"
        verses = get_json(url)["verses"]
        ayahs = []
        for v in verses:
            a_num = v["verse_number"]
            words = []
            for w in v.get("words", []):
                if w.get("char_type_name") != "word": continue
                pos = w["position"]
                words.append({
                    "position": pos,
                    "arabic": w.get("text_uthmani", ""),
                    "bn_pronunciation": (w.get("transliteration") or {}).get("text") or "",
                    "bn_meaning": (w.get("translation") or {}).get("text") or "",
                    "audio": f"audio/words/{s_num}_{a_num}_{pos}.mp3"
                })
            ayahs.append({
                "ayah_number": a_num,
                "arabic_uthmani": v.get("text_uthmani", ""),
                "default_bn_translation": (v.get("translations") or [{}])[0].get("text", ""),
                "words": words
            })
        dataset["surahs"].append({
            "surah_number": s_num,
            "name_arabic": ch["name_arabic"],
            "name_bangla": ch["translated_name"]["name"],
            "name_english": ch["name_simple"],
            "revelation_type": ch["revelation_place"].capitalize(),
            "ayah_count": ch["verses_count"],
            "ayahs": ayahs
        })
except Exception as e:
    print(f"\nSwitching to AlQuran Cloud fallback ({e})...")
    ar_data = get_json("https://api.alquran.cloud/v1/quran/quran-uthmani")["data"]["surahs"]
    bn_data = get_json("https://api.alquran.cloud/v1/quran/bn.bengali")["data"]["surahs"]
    tr_data = get_json("https://api.alquran.cloud/v1/quran/en.transliteration")["data"]["surahs"]
    dataset = {"surahs": []}
    for i in range(114):
        s_ar, s_bn, s_tr = ar_data[i], bn_data[i], tr_data[i]
        s_num = s_ar["number"]
        ayahs = []
        for j in range(len(s_ar["ayahs"])):
            a_ar = s_ar["ayahs"][j]
            a_num = a_ar["numberInSurah"]
            ar_words = a_ar["text"].split()
            tr_words = s_tr["ayahs"][j]["text"].split()
            words = []
            for idx, w_ar in enumerate(ar_words):
                pos = idx + 1
                words.append({
                    "position": pos,
                    "arabic": w_ar,
                    "bn_pronunciation": tr_words[idx] if idx < len(tr_words) else "",
                    "bn_meaning": "",
                    "audio": f"audio/words/{s_num}_{a_num}_{pos}.mp3"
                })
            ayahs.append({
                "ayah_number": a_num,
                "arabic_uthmani": a_ar["text"],
                "default_bn_translation": s_bn["ayahs"][j]["text"],
                "words": words
            })
        dataset["surahs"].append({
            "surah_number": s_num,
            "name_arabic": s_ar["name"],
            "name_bangla": s_ar["englishName"],
            "name_english": s_ar["englishName"],
            "revelation_type": s_ar["revelationType"],
            "ayah_count": len(ayahs),
            "ayahs": ayahs
        })

with open("app/src/main/assets/quran_verified_114.json", "w", encoding="utf-8") as f:
    json.dump(dataset, f, ensure_ascii=False)
print("\nSaved 114 Surahs successfully!")
