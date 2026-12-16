import os, json, urllib.request

os.makedirs("app/src/main/assets/www", exist_ok=True)

html = """<!DOCTYPE html>
<html lang="bn">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>কুরআন • Quran</title>
  <link rel="stylesheet" href="styles.css" />
</head>
<body>
  <header class="topbar">
    <div class="brand"><span class="emblem">۞</span><div><h1 data-i18n="appTitle">কুরআন • Quran</h1><small data-i18n="subtitle">মূলধাতু-ভিত্তিক বাংলা অনুবাদ</small></div></div>
    <select id="surahSelect"></select>
  </header>
  <main>
    <section id="view-reader" class="view active"><div id="ayahContainer"></div></section>
    <section id="view-search" class="view">
      <div class="card"><input type="text" id="searchInput" placeholder="মূলধাতু, আরবি বা বাংলা অর্থ খুঁজুন..." /><button id="searchBtn" class="primary-btn">খুঁজুন</button></div>
      <div id="searchResults"></div>
    </section>
    <section id="view-settings" class="view">
      <div class="card">
        <h3>সেটিংস ও ব্যাকআপ</h3>
        <label class="row"><span>ভাষা (Language)</span>
          <select id="uiLangSelect">
            <option value="bn">বাংলা</option><option value="as">অসমীয়া</option>
            <option value="hi">हिन्दी</option><option value="id">Bahasa Indonesia</option><option value="en">English</option>
          </select>
        </label>
        <label class="row"><span>"Salamun Alaikum" সালাম</span><input type="checkbox" id="greetingToggle" checked /></label>
        <label class="row"><span>ভয়েস (TTS Voice)</span><select id="voiceSelect"></select></label>
        <label class="row"><span>ডার্ক মোড (Dark Mode)</span><input type="checkbox" id="darkModeToggle" /></label>
        <button id="exportBtn" class="gold-btn">ব্যাকআপ JSON তৈরি করুন</button>
        <textarea id="backupArea" rows="3" placeholder="রিস্টোর করার জন্য JSON পেস্ট করুন..."></textarea>
        <button id="importBtn" class="outline-btn">JSON রিস্টোর করুন</button>
      </div>
    </section>
  </main>
  <div id="editModal" class="modal hidden">
    <div class="modal-body">
      <h3>অনুবাদ সম্পাদনা (আরবি সুরক্ষিত)</h3>
      <div id="lockedArabicDisplay" class="arabic-locked"></div>
      <div id="wordFields"><label>বাংলা উচ্চারণ</label><input type="text" id="editPronInput" /><label>বাংলা অর্থ</label><input type="text" id="editMeanInput" /></div>
      <div id="ayahFields" style="display:none;"><label>আয়াতের পূর্ণ বাংলা অনুবাদ</label><textarea id="editTransInput" rows="3"></textarea><label>গবেষণা নোট</label><textarea id="editNoteInput" rows="2"></textarea></div>
      <div class="modal-actions">
        <button id="saveEditBtn" class="primary-btn">Save ✓</button>
        <button id="resetEditBtn" class="outline-btn">Reset</button>
        <button id="closeModalBtn" class="outline-btn">Close</button>
      </div>
    </div>
  </div>
  <nav class="bottom-nav">
    <button class="nav-btn active" data-tab="reader">সূরাসমূহ</button>
    <button class="nav-btn" data-tab="search">অনুসন্ধান</button>
    <button class="nav-btn" data-tab="settings">সেটিংস</button>
  </nav>
  <script src="app.js"></script>
</body>
</html>"""

css = """:root{--emerald:#065F46;--dark-em:#044E3A;--gold:#D4AF37;--cream:#FAF6EE;--card:#FFF;--text:#1F2937;--border:#E5DEC9}
body.dark{--cream:#0F172A;--card:#1E293B;--text:#F8FAFC;--border:#334155}
*{box-sizing:border-box}body{margin:0;font-family:sans-serif;background:var(--cream);color:var(--text);padding-bottom:65px}
.topbar{background:var(--emerald);color:#FAF6EE;padding:12px;display:flex;justify-content:space-between;align-items:center;border-bottom:2px solid var(--gold);position:sticky;top:0;z-index:10}
.brand{display:flex;align-items:center;gap:8px}.emblem{font-size:26px;color:var(--gold)}.brand h1{margin:0;font-size:17px}
#surahSelect{background:var(--dark-em);color:#FAF6EE;border:1px solid var(--gold);padding:6px;border-radius:8px;max-width:170px}
.view{display:none;padding:12px}.view.active{display:block}
.ayah-card,.card{background:var(--card);border:1px solid var(--border);border-radius:12px;padding:12px;margin-bottom:12px}
.ayah-header{display:flex;justify-content:space-between;align-items:center;margin-bottom:8px}
.badge{background:var(--emerald);color:var(--gold);padding:2px 9px;border-radius:99px;font-size:12px;font-weight:700}
.saved-badge{color:#059669;font-size:12px;font-weight:700;margin-right:6px}
.words-rtl{display:flex;flex-wrap:wrap;direction:rtl;gap:7px;margin:10px 0}
.word-card{direction:ltr;background:var(--cream);border:1px solid var(--border);border-radius:9px;padding:7px;min-width:105px;text-align:center}
.word-ar{font-size:23px;font-weight:700;color:var(--emerald)}body.dark .word-ar{color:var(--gold)}
.word-pron{font-size:12px;font-weight:600;margin-top:3px}.word-mean{font-size:13px;margin-top:3px}
.word-actions{display:flex;justify-content:center;gap:6px;margin-top:5px}
.icon-btn{background:transparent;border:1px solid var(--border);border-radius:6px;padding:3px 7px;color:var(--text)}
.ayah-translation{border-top:1px dashed var(--border);padding-top:8px;font-size:15px;line-height:1.6}
.research-note{background:rgba(212,175,55,0.14);border-left:3px solid var(--gold);padding:5px 8px;margin-top:6px;font-size:13px}
.bottom-nav{position:fixed;bottom:0;left:0;right:0;background:var(--emerald);display:flex;border-top:2px solid var(--gold)}
.nav-btn{flex:1;background:transparent;border:none;color:#D1FAE5;padding:12px;font-weight:600}.nav-btn.active{color:var(--gold);background:var(--dark-em)}
.modal{position:fixed;inset:0;background:rgba(0,0,0,0.6);display:flex;align-items:center;justify-content:center;padding:14px;z-index:50}
.modal.hidden{display:none}.modal-body{background:var(--card);border:2px solid var(--gold);border-radius:12px;padding:14px;width:100%;max-width:440px}
.arabic-locked{font-size:24px;text-align:center;padding:8px;background:var(--cream);border-radius:8px;margin:8px 0}
input,textarea,select{width:100%;padding:8px;margin:5px 0 10px;border:1px solid var(--border);border-radius:8px;background:var(--cream);color:var(--text)}
.primary-btn{background:var(--emerald);color:#FFF;border:none;padding:9px 14px;border-radius:8px}
.gold-btn{background:var(--gold);color:#111;font-weight:700;border:none;padding:9px 14px;border-radius:8px;width:100%;margin-bottom:8px}
.outline-btn{background:transparent;border:1px solid var(--border);color:var(--text);padding:8px 12px;border-radius:8px}
.row{display:flex;justify-content:space-between;align-items:center;margin:8px 0}.row input[type="checkbox"]{width:auto}"""

js = """let currentSurah=1,editCtx=null;
function loadSurahs(){const s=JSON.parse(AndroidBridge.getAllSurahs());const sel=document.getElementById("surahSelect");sel.innerHTML=s.map(x=>`<option value="${x.surah_number}">${x.surah_number}. ${x.name_bangla} (${x.name_arabic})</option>`).join("");sel.onchange=()=>{currentSurah=+sel.value;renderSurah(currentSurah)};renderSurah(1)}
function renderSurah(n){const ayahs=JSON.parse(AndroidBridge.getSurahAyahs(n));document.getElementById("ayahContainer").innerHTML=ayahs.map(a=>`<article class="ayah-card"><div class="ayah-header"><span class="badge">${a.surah_number}:${a.ayah_number}</span><div>${a.is_edited?'<span class="saved-badge">Edited & Saved ✓</span>':''}<button class="icon-btn" onclick="toggleBm('${a.ayah_id}')">${a.is_bookmarked?'★':'☆'}</button><button class="icon-btn" onclick='openAyahEdit(${JSON.stringify(a)})'>✏️</button></div></div><div class="words-rtl">${a.words.map(w=>`<div class="word-card"><div class="word-ar">${w.arabic}</div><div class="word-pron">${w.bn_pronunciation}</div><div class="word-mean">${w.bn_meaning}</div><div class="word-actions"><button class="icon-btn" onclick='AndroidBridge.playWordAudio(${JSON.stringify(w.audio_path)},${JSON.stringify(w.arabic)})'>🔊</button><button class="icon-btn" onclick='openWordEdit(${JSON.stringify(w)})'>✏️</button></div></div>`).join("")}</div><div class="ayah-translation">${a.bn_translation}</div>${a.note_text?`<div class="research-note">📝 ${a.note_text}</div>`:''}</article>`).join("")}
function openWordEdit(w){editCtx={type:"WORD",d:w};document.getElementById("lockedArabicDisplay").textContent=w.arabic;document.getElementById("wordFields").style.display="block";document.getElementById("ayahFields").style.display="none";document.getElementById("editPronInput").value=w.bn_pronunciation;document.getElementById("editMeanInput").value=w.bn_meaning;document.getElementById("editModal").classList.remove("hidden")}
function openAyahEdit(a){editCtx={type:"AYAH",d:a};document.getElementById("lockedArabicDisplay").textContent=a.arabic_uthmani;document.getElementById("wordFields").style.display="none";document.getElementById("ayahFields").style.display="block";document.getElementById("editTransInput").value=a.bn_translation;document.getElementById("editNoteInput").value=a.note_text||"";document.getElementById("editModal").classList.remove("hidden")}
document.getElementById("saveEditBtn").onclick=()=>{if(editCtx.type==="WORD")AndroidBridge.saveWordEdit(editCtx.d.word_id,document.getElementById("editPronInput").value,document.getElementById("editMeanInput").value);else AndroidBridge.saveAyahEdit(editCtx.d.ayah_id,document.getElementById("editTransInput").value,document.getElementById("editNoteInput").value);document.getElementById("editModal").classList.add("hidden");renderSurah(currentSurah)};
document.getElementById("resetEditBtn").onclick=()=>{AndroidBridge.resetEdit(editCtx.type==="WORD"?editCtx.d.word_id:editCtx.d.ayah_id);document.getElementById("editModal").classList.add("hidden");renderSurah(currentSurah)};
document.getElementById("closeModalBtn").onclick=()=>document.getElementById("editModal").classList.add("hidden");
function toggleBm(id){AndroidBridge.toggleBookmark(id);renderSurah(currentSurah)}
document.querySelectorAll(".nav-btn").forEach(b=>b.onclick=()=>{document.querySelectorAll(".nav-btn,.view").forEach(x=>x.classList.remove("active"));b.classList.add("active");document.getElementById("view-"+b.dataset.tab).classList.add("active")});
document.getElementById("searchBtn").onclick=()=>{const list=JSON.parse(AndroidBridge.search(document.getElementById("searchInput").value));document.getElementById("searchResults").innerHTML=list.map(i=>`<div class="card"><b>${i.ayah_id}</b> — ${i.arabic} (${i.bn_pronunciation}): <b>${i.bn_meaning}</b></div>`).join("")||"<p>কিছু পাওয়া যায়নি</p>"};
function initSettings(){const s=JSON.parse(AndroidBridge.getSettings());document.getElementById("uiLangSelect").value=s.uiLanguage;document.getElementById("greetingToggle").checked=s.greetingEnabled;document.getElementById("darkModeToggle").checked=s.darkMode;if(s.darkMode)document.body.classList.add("dark");const vs=document.getElementById("voiceSelect");vs.innerHTML='<option value="">Default Voice</option>'+JSON.parse(s.voices||"[]").map(v=>`<option value="${v.name}">${v.name}</option>`).join("");vs.value=s.ttsVoiceName;document.getElementById("uiLangSelect").onchange=e=>AndroidBridge.updateSettings(JSON.stringify({uiLanguage:e.target.value}));document.getElementById("greetingToggle").onchange=e=>AndroidBridge.updateSettings(JSON.stringify({greetingEnabled:e.target.checked}));vs.onchange=e=>AndroidBridge.updateSettings(JSON.stringify({ttsVoiceName:e.target.value}));document.getElementById("darkModeToggle").onchange=e=>{document.body.classList.toggle("dark",e.target.checked);AndroidBridge.updateSettings(JSON.stringify({darkMode:e.target.checked}))}}
document.getElementById("exportBtn").onclick=()=>document.getElementById("backupArea").value=AndroidBridge.exportBackupJson();
document.getElementById("importBtn").onclick=()=>{const r=JSON.parse(AndroidBridge.importBackupJson(document.getElementById("backupArea").value));alert(r.ok?"Restored "+r.count+" items ✓":r.error);renderSurah(currentSurah)};
window.addEventListener("DOMContentLoaded",()=>{initSettings();loadSurahs()});"""

open("app/src/main/assets/www/index.html","w",encoding="utf-8").write(html)
open("app/src/main/assets/www/styles.css","w",encoding="utf-8").write(css)
open("app/src/main/assets/www/app.js","w",encoding="utf-8").write(js)

print("Fetching verified 114 Surahs dataset...")
chapters = json.loads(urllib.request.urlopen("https://api.quran.com/api/v4/chapters?language=bn").read())["chapters"]
dataset = {"surahs": []}
for ch in chapters:
    s_num = ch["id"]
    print(f"Surah {s_num}/114...", end="\r")
    url = f"https://api.quran.com/api/v4/verses/by_chapter/{s_num}?words=true&word_fields=text_uthmani,transliteration&translation_fields=text&translations=161&per_page=300"
    verses = json.loads(urllib.request.urlopen(url).read())["verses"]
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

json.dump(dataset, open("app/src/main/assets/quran_verified_114.json", "w", encoding="utf-8"), ensure_ascii=False)
print("\nAll 114 Surahs saved! Pushing to GitHub...")
