import os

kotlin_files = {
    "app/src/main/java/com/quran/bangla/db/DatabaseHelper.kt": """package com.quran.bangla.db

import android.content.Context
import android.database.sqlite.SQLiteDatabase
import android.database.sqlite.SQLiteOpenHelper

class DatabaseHelper(context: Context) : SQLiteOpenHelper(context, DB_NAME, null, DB_VERSION) {
    companion object {
        const val DB_NAME = "quran_bangla_permanent.db"
        const val DB_VERSION = 1
        const val T_SURAHS = "surahs"
        const val T_AYAHS = "ayahs"
        const val T_WORDS = "quran_words"
        const val T_USER_EDITS = "user_edits"
        const val T_EDIT_HISTORY = "edit_history"
        const val T_NOTES = "research_notes"
        const val T_BOOKMARKS = "bookmarks"
    }

    override fun onCreate(db: SQLiteDatabase) {
        db.execSQL("CREATE TABLE $T_SURAHS (surah_number INTEGER PRIMARY KEY, name_arabic TEXT NOT NULL, name_bangla TEXT NOT NULL, name_english TEXT NOT NULL, revelation_type TEXT NOT NULL, ayah_count INTEGER NOT NULL)")
        db.execSQL("CREATE TABLE $T_AYAHS (ayah_id TEXT PRIMARY KEY, surah_number INTEGER NOT NULL, ayah_number INTEGER NOT NULL, arabic_uthmani TEXT NOT NULL, default_bn_translation TEXT NOT NULL, is_muqattaat INTEGER DEFAULT 0, UNIQUE(surah_number, ayah_number))")
        db.execSQL("CREATE TABLE $T_WORDS (word_id TEXT PRIMARY KEY, ayah_id TEXT NOT NULL, surah_number INTEGER NOT NULL, ayah_number INTEGER NOT NULL, word_position INTEGER NOT NULL, arabic_word TEXT NOT NULL, root_letters TEXT, grammar_info TEXT, default_bn_pronunciation TEXT NOT NULL, default_bn_meaning TEXT NOT NULL, audio_asset_path TEXT)")
        db.execSQL("CREATE TABLE $T_USER_EDITS (target_id TEXT PRIMARY KEY, target_type TEXT NOT NULL, edited_bn_meaning TEXT, edited_bn_pronunciation TEXT, edited_bn_translation TEXT, updated_at INTEGER NOT NULL)")
        db.execSQL("CREATE TABLE $T_EDIT_HISTORY (history_id INTEGER PRIMARY KEY AUTOINCREMENT, target_id TEXT NOT NULL, target_type TEXT NOT NULL, prev_bn_meaning TEXT, prev_bn_pronunciation TEXT, prev_bn_translation TEXT, saved_at INTEGER NOT NULL)")
        db.execSQL("CREATE TABLE $T_NOTES (ayah_id TEXT PRIMARY KEY, note_text TEXT NOT NULL, updated_at INTEGER NOT NULL)")
        db.execSQL("CREATE TABLE $T_BOOKMARKS (ayah_id TEXT PRIMARY KEY, created_at INTEGER NOT NULL)")
        db.execSQL("CREATE INDEX idx_ayahs_surah ON $T_AYAHS(surah_number)")
        db.execSQL("CREATE INDEX idx_words_ayah ON $T_WORDS(ayah_id)")
        db.execSQL("CREATE INDEX idx_words_root ON $T_WORDS(root_letters)")
    }

    override fun onUpgrade(db: SQLiteDatabase, oldVersion: Int, newVersion: Int) {}
}
""",
    "app/src/main/java/com/quran/bangla/db/QuranDatabase.kt": """package com.quran.bangla.db

import android.content.Context
import android.database.sqlite.SQLiteDatabase
import org.json.JSONObject
import java.io.BufferedReader

class QuranDatabase(private val context: Context) {
    private val helper = DatabaseHelper(context.applicationContext)
    val readable: SQLiteDatabase get() = helper.readableDatabase
    val writable: SQLiteDatabase get() = helper.writableDatabase

    fun ensureSeeded() {
        val count = readable.rawQuery("SELECT COUNT(*) FROM ${DatabaseHelper.T_SURAHS}", null).use {
            if (it.moveToFirst()) it.getInt(0) else 0
        }
        if (count >= 114) return
        val assetsList = context.assets.list("") ?: emptyArray()
        if (assetsList.contains("quran_verified_114.json")) {
            importFromAssets("quran_verified_114.json")
        }
    }

    private fun importFromAssets(filename: String) {
        val jsonText = context.assets.open(filename).bufferedReader().use(BufferedReader::readText)
        val surahs = JSONObject(jsonText).getJSONArray("surahs")
        val db = writable
        db.beginTransaction()
        try {
            for (i in 0 until surahs.length()) {
                val s = surahs.getJSONObject(i)
                val sNum = s.getInt("surah_number")
                db.execSQL(
                    "INSERT OR IGNORE INTO ${DatabaseHelper.T_SURAHS} VALUES (?, ?, ?, ?, ?, ?)",
                    arrayOf(sNum, s.getString("name_arabic"), s.getString("name_bangla"),
                        s.getString("name_english"), s.getString("revelation_type"), s.getInt("ayah_count"))
                )
                val ayahs = s.getJSONArray("ayahs")
                for (j in 0 until ayahs.length()) {
                    val a = ayahs.getJSONObject(j)
                    val aNum = a.getInt("ayah_number")
                    val ayahId = "$sNum:$aNum"
                    db.execSQL(
                        "INSERT OR IGNORE INTO ${DatabaseHelper.T_AYAHS} VALUES (?, ?, ?, ?, ?, ?)",
                        arrayOf(ayahId, sNum, aNum, a.getString("arabic_uthmani"),
                            a.getString("default_bn_translation"), a.optInt("is_muqattaat", 0))
                    )
                    val words = a.getJSONArray("words")
                    for (k in 0 until words.length()) {
                        val w = words.getJSONObject(k)
                        val pos = w.getInt("position")
                        val wordId = "$sNum:$aNum:$pos"
                        db.execSQL(
                            "INSERT OR IGNORE INTO ${DatabaseHelper.T_WORDS} VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                            arrayOf(wordId, ayahId, sNum, aNum, pos, w.getString("arabic"),
                                w.optString("root", ""), w.optString("grammar", ""),
                                w.getString("bn_pronunciation"), w.getString("bn_meaning"),
                                w.optString("audio", "audio/words/${sNum}_${aNum}_${pos}.mp3"))
                        )
                    }
                }
            }
            db.setTransactionSuccessful()
        } finally {
            db.endTransaction()
        }
    }
}
""",
    "app/src/main/java/com/quran/bangla/db/QuranRepository.kt": """package com.quran.bangla.db

import android.content.ContentValues
import android.database.sqlite.SQLiteDatabase
import org.json.JSONArray
import org.json.JSONObject

class QuranRepository(private val qdb: QuranDatabase) {

    fun getAllSurahsJson(): String {
        val arr = JSONArray()
        qdb.readable.rawQuery("SELECT * FROM ${DatabaseHelper.T_SURAHS} ORDER BY surah_number ASC", null).use {
            while (it.moveToNext()) {
                arr.put(JSONObject().apply {
                    put("surah_number", it.getInt(0))
                    put("name_arabic", it.getString(1))
                    put("name_bangla", it.getString(2))
                    put("name_english", it.getString(3))
                    put("revelation_type", it.getString(4))
                    put("ayah_count", it.getInt(5))
                })
            }
        }
        return arr.toString()
    }

    fun getSurahAyahsJson(surahNumber: Int): String {
        val result = JSONArray()
        val ac = qdb.readable.rawQuery(\"\"\"
            SELECT a.ayah_id, a.surah_number, a.ayah_number, a.arabic_uthmani,
                   COALESCE(e.edited_bn_translation, a.default_bn_translation) AS bn_translation,
                   CASE WHEN e.target_id IS NOT NULL THEN 1 ELSE 0 END AS is_edited,
                   COALESCE(n.note_text, '') AS note_text,
                   CASE WHEN b.ayah_id IS NOT NULL THEN 1 ELSE 0 END AS is_bookmarked
            FROM ${DatabaseHelper.T_AYAHS} a
            LEFT JOIN ${DatabaseHelper.T_USER_EDITS} e ON e.target_id = a.ayah_id AND e.target_type = 'AYAH'
            LEFT JOIN ${DatabaseHelper.T_NOTES} n ON n.ayah_id = a.ayah_id
            LEFT JOIN ${DatabaseHelper.T_BOOKMARKS} b ON b.ayah_id = a.ayah_id
            WHERE a.surah_number = ? ORDER BY a.ayah_number ASC
        \"\"\", arrayOf(surahNumber.toString()))

        ac.use {
            while (it.moveToNext()) {
                val ayahId = it.getString(0)
                val wordsArr = JSONArray()
                qdb.readable.rawQuery(\"\"\"
                    SELECT w.word_id, w.word_position, w.arabic_word, w.root_letters, w.grammar_info,
                           COALESCE(we.edited_bn_pronunciation, w.default_bn_pronunciation) AS bn_pron,
                           COALESCE(we.edited_bn_meaning, w.default_bn_meaning) AS bn_mean,
                           CASE WHEN we.target_id IS NOT NULL THEN 1 ELSE 0 END AS word_edited,
                           w.audio_asset_path
                    FROM ${DatabaseHelper.T_WORDS} w
                    LEFT JOIN ${DatabaseHelper.T_USER_EDITS} we ON we.target_id = w.word_id AND we.target_type = 'WORD'
                    WHERE w.ayah_id = ? ORDER BY w.word_position ASC
                \"\"\", arrayOf(ayahId)).use { wc ->
                    while (wc.moveToNext()) {
                        wordsArr.put(JSONObject().apply {
                            put("word_id", wc.getString(0))
                            put("position", wc.getInt(1))
                            put("arabic", wc.getString(2))
                            put("root", wc.getString(3))
                            put("grammar", wc.getString(4))
                            put("bn_pronunciation", wc.getString(5))
                            put("bn_meaning", wc.getString(6))
                            put("is_edited", wc.getInt(7) == 1)
                            put("audio_path", wc.getString(8))
                        })
                    }
                }
                result.put(JSONObject().apply {
                    put("ayah_id", ayahId)
                    put("surah_number", it.getInt(1))
                    put("ayah_number", it.getInt(2))
                    put("arabic_uthmani", it.getString(3))
                    put("bn_translation", it.getString(4))
                    put("is_edited", it.getInt(5) == 1)
                    put("note_text", it.getString(6))
                    put("is_bookmarked", it.getInt(7) == 1)
                    put("words", wordsArr)
                })
            }
        }
        return result.toString()
    }

    fun saveWordEdit(wordId: String, bnPron: String, bnMean: String): Boolean {
        val db = qdb.writable
        val now = System.currentTimeMillis()
        val cv = ContentValues().apply {
            put("target_id", wordId)
            put("target_type", "WORD")
            put("edited_bn_meaning", bnMean.trim())
            put("edited_bn_pronunciation", bnPron.trim())
            put("updated_at", now)
        }
        db.insertWithOnConflict(DatabaseHelper.T_USER_EDITS, null, cv, SQLiteDatabase.CONFLICT_REPLACE)
        return true
    }

    fun saveAyahEdit(ayahId: String, bnTrans: String, noteText: String): Boolean {
        val db = qdb.writable
        val now = System.currentTimeMillis()
        val cv = ContentValues().apply {
            put("target_id", ayahId)
            put("target_type", "AYAH")
            put("edited_bn_translation", bnTrans.trim())
            put("updated_at", now)
        }
        db.insertWithOnConflict(DatabaseHelper.T_USER_EDITS, null, cv, SQLiteDatabase.CONFLICT_REPLACE)
        val nv = ContentValues().apply {
            put("ayah_id", ayahId)
            put("note_text", noteText.trim())
            put("updated_at", now)
        }
        db.insertWithOnConflict(DatabaseHelper.T_NOTES, null, nv, SQLiteDatabase.CONFLICT_REPLACE)
        return true
    }

    fun resetEdit(targetId: String): Boolean {
        qdb.writable.delete(DatabaseHelper.T_USER_EDITS, "target_id = ?", arrayOf(targetId))
        return true
    }

    fun toggleBookmark(ayahId: String): Boolean {
        val db = qdb.writable
        val exists = db.rawQuery("SELECT 1 FROM ${DatabaseHelper.T_BOOKMARKS} WHERE ayah_id = ?", arrayOf(ayahId)).use { it.moveToFirst() }
        return if (exists) {
            db.delete(DatabaseHelper.T_BOOKMARKS, "ayah_id = ?", arrayOf(ayahId))
            false
        } else {
            db.insert(DatabaseHelper.T_BOOKMARKS, null, ContentValues().apply {
                put("ayah_id", ayahId)
                put("created_at", System.currentTimeMillis())
            })
            true
        }
    }

    fun search(query: String): String {
        val q = "%${query.trim()}%"
        val arr = JSONArray()
        qdb.readable.rawQuery(\"\"\"
            SELECT w.word_id, w.ayah_id, w.arabic_word, w.root_letters,
                   COALESCE(we.edited_bn_pronunciation, w.default_bn_pronunciation) AS bn_pron,
                   COALESCE(we.edited_bn_meaning, w.default_bn_meaning) AS bn_mean
            FROM ${DatabaseHelper.T_WORDS} w
            LEFT JOIN ${DatabaseHelper.T_USER_EDITS} we ON we.target_id = w.word_id AND we.target_type = 'WORD'
            WHERE w.root_letters LIKE ? OR w.arabic_word LIKE ? OR bn_mean LIKE ? OR bn_pron LIKE ?
            LIMIT 100
        \"\"\", arrayOf(q, q, q, q)).use {
            while (it.moveToNext()) {
                arr.put(JSONObject().apply {
                    put("word_id", it.getString(0))
                    put("ayah_id", it.getString(1))
                    put("arabic", it.getString(2))
                    put("root", it.getString(3))
                    put("bn_pronunciation", it.getString(4))
                    put("bn_meaning", it.getString(5))
                })
            }
        }
        return arr.toString()
    }
}
""",
    "app/src/main/java/com/quran/bangla/util/SettingsManager.kt": """package com.quran.bangla.util

import android.content.Context

class SettingsManager(context: Context) {
    private val prefs = context.getSharedPreferences("quran_bangla_prefs", Context.MODE_PRIVATE)
    var greetingEnabled: Boolean
        get() = prefs.getBoolean("greeting_enabled", true)
        set(v) = prefs.edit().putBoolean("greeting_enabled", v).apply()
    var ttsVoiceName: String
        get() = prefs.getString("tts_voice_name", "") ?: ""
        set(v) = prefs.edit().putString("tts_voice_name", v).apply()
    var uiLanguage: String
        get() = prefs.getString("ui_language", "bn") ?: "bn"
        set(v) = prefs.edit().putString("ui_language", v).apply()
    var darkMode: Boolean
        get() = prefs.getBoolean("dark_mode", false)
        set(v) = prefs.edit().putBoolean("dark_mode", v).apply()
}
""",
    "app/src/main/java/com/quran/bangla/util/AudioManager.kt": """package com.quran.bangla.util

import android.content.Context
import android.media.MediaPlayer
import android.speech.tts.TextToSpeech
import org.json.JSONArray
import org.json.JSONObject
import java.util.Locale

class AudioManager(private val context: Context, private val settings: SettingsManager) {
    private var tts: TextToSpeech? = null
    private var ttsReady = false
    private var mediaPlayer: MediaPlayer? = null

    init {
        tts = TextToSpeech(context.applicationContext) { status ->
            if (status == TextToSpeech.SUCCESS) {
                ttsReady = true
                applyVoice()
            }
        }
    }

    private fun applyVoice() {
        val engine = tts ?: return
        val saved = settings.ttsVoiceName
        if (saved.isNotEmpty()) {
            engine.voices?.firstOrNull { it.name == saved }?.let { engine.voice = it; return }
        }
        engine.language = Locale("ar")
    }

    fun speakGreetingIfEnabled() {
        if (!settings.greetingEnabled || !ttsReady) return
        if (mediaPlayer?.isPlaying == true || tts?.isSpeaking == true) return
        applyVoice()
        tts?.setSpeechRate(0.95f)
        tts?.speak("Salamun Alaikum", TextToSpeech.QUEUE_ADD, null, "GREETING")
    }

    fun getVoicesJson(): String {
        val arr = JSONArray()
        tts?.voices?.forEach { v ->
            arr.put(JSONObject().apply { put("name", v.name); put("locale", v.locale.toLanguageTag()) })
        }
        return arr.toString()
    }

    fun playWordAudio(assetPath: String, arabicFallback: String) {
        stopAudio()
        try {
            val afd = context.assets.openFd(assetPath)
            mediaPlayer = MediaPlayer().apply {
                setDataSource(afd.fileDescriptor, afd.startOffset, afd.length)
                afd.close()
                prepare()
                start()
            }
        } catch (_: Exception) {
            if (ttsReady) {
                tts?.language = Locale("ar")
                tts?.speak(arabicFallback, TextToSpeech.QUEUE_FLUSH, null, "WORD")
            }
        }
    }

    fun stopAudio() {
        try { mediaPlayer?.stop(); mediaPlayer?.release() } catch (_: Exception) {}
        mediaPlayer = null
        tts?.stop()
    }

    fun shutdown() { stopAudio(); tts?.shutdown() }
}
""",
    "app/src/main/java/com/quran/bangla/util/BackupRestoreManager.kt": """package com.quran.bangla.util

import android.content.ContentValues
import android.database.sqlite.SQLiteDatabase
import com.quran.bangla.db.DatabaseHelper
import com.quran.bangla.db.QuranDatabase
import org.json.JSONArray
import org.json.JSONObject

class BackupRestoreManager(private val qdb: QuranDatabase) {
    fun exportJson(): String {
        val root = JSONObject().put("app", "com.quran.bangla").put("exported_at", System.currentTimeMillis())
        val edits = JSONArray()
        qdb.readable.rawQuery("SELECT * FROM ${DatabaseHelper.T_USER_EDITS}", null).use { c ->
            while (c.moveToNext()) {
                edits.put(JSONObject().apply {
                    put("target_id", c.getString(0)); put("target_type", c.getString(1))
                    put("edited_bn_meaning", c.optString(2)); put("edited_bn_pronunciation", c.optString(3))
                    put("edited_bn_translation", c.optString(4)); put("updated_at", c.getLong(5))
                })
            }
        }
        return root.put("user_edits", edits).toString(2)
    }

    fun importJson(raw: String): String {
        return try {
            val root = JSONObject(raw)
            if (root.optString("app") != "com.quran.bangla") return """{"ok":false,"error":"Invalid file"}"""
            val edits = root.optJSONArray("user_edits") ?: JSONArray()
            val db = qdb.writable
            var count = 0
            for (i in 0 until edits.length()) {
                val e = edits.getJSONObject(i)
                val cv = ContentValues().apply {
                    put("target_id", e.getString("target_id"))
                    put("target_type", e.getString("target_type"))
                    put("edited_bn_meaning", e.optString("edited_bn_meaning"))
                    put("edited_bn_pronunciation", e.optString("edited_bn_pronunciation"))
                    put("edited_bn_translation", e.optString("edited_bn_translation"))
                    put("updated_at", e.optLong("updated_at", System.currentTimeMillis()))
                }
                db.insertWithOnConflict(DatabaseHelper.T_USER_EDITS, null, cv, SQLiteDatabase.CONFLICT_REPLACE)
                count++
            }
            """{"ok":true,"count":$count}"""
        } catch (ex: Exception) {
            """{"ok":false,"error":${JSONObject.quote(ex.message ?: "Error")}}"""
        }
    }
}
""",
    "app/src/main/java/com/quran/bangla/WebAppBridge.kt": """package com.quran.bangla

import android.webkit.JavascriptInterface
import com.quran.bangla.db.QuranRepository
import com.quran.bangla.util.AudioManager
import com.quran.bangla.util.BackupRestoreManager
import com.quran.bangla.util.SettingsManager
import org.json.JSONObject

class WebAppBridge(
    private val repo: QuranRepository,
    private val audio: AudioManager,
    private val settings: SettingsManager,
    private val backup: BackupRestoreManager
) {
    private val idRegex = Regex("^[0-9]{1,3}(:[0-9]{1,3}){1,2}$")

    @JavascriptInterface fun getAllSurahs(): String = repo.getAllSurahsJson()
    @JavascriptInterface fun getSurahAyahs(n: Int): String = if (n in 1..114) repo.getSurahAyahsJson(n) else "[]"
    @JavascriptInterface fun saveWordEdit(id: String, pron: String, mean: String): Boolean = idRegex.matches(id) && repo.saveWordEdit(id, pron, mean)
    @JavascriptInterface fun saveAyahEdit(id: String, trans: String, note: String): Boolean = idRegex.matches(id) && repo.saveAyahEdit(id, trans, note)
    @JavascriptInterface fun resetEdit(id: String): Boolean = idRegex.matches(id) && repo.resetEdit(id)
    @JavascriptInterface fun toggleBookmark(id: String): Boolean = idRegex.matches(id) && repo.toggleBookmark(id)
    @JavascriptInterface fun search(q: String): String = if (q.isNotBlank() && q.length <= 80) repo.search(q) else "[]"
    @JavascriptInterface fun playWordAudio(path: String, ar: String) { if (!path.contains("..")) audio.playWordAudio(path, ar) }
    @JavascriptInterface fun exportBackupJson(): String = backup.exportJson()
    @JavascriptInterface fun importBackupJson(raw: String): String = backup.importJson(raw)

    @JavascriptInterface fun getSettings(): String = JSONObject().apply {
        put("greetingEnabled", settings.greetingEnabled)
        put("ttsVoiceName", settings.ttsVoiceName)
        put("uiLanguage", settings.uiLanguage)
        put("darkMode", settings.darkMode)
        put("voices", audio.getVoicesJson())
    }.toString()

    @JavascriptInterface fun updateSettings(json: String) {
        val o = JSONObject(json)
        if (o.has("greetingEnabled")) settings.greetingEnabled = o.getBoolean("greetingEnabled")
        if (o.has("ttsVoiceName")) settings.ttsVoiceName = o.getString("ttsVoiceName")
        if (o.has("uiLanguage")) settings.uiLanguage = o.getString("uiLanguage")
        if (o.has("darkMode")) settings.darkMode = o.getBoolean("darkMode")
    }
}
""",
    "app/src/main/java/com/quran/bangla/MainActivity.kt": """package com.quran.bangla

import android.annotation.SuppressLint
import android.os.Bundle
import android.webkit.WebResourceRequest
import android.webkit.WebResourceResponse
import android.webkit.WebView
import androidx.appcompat.app.AppCompatActivity
import androidx.core.splashscreen.SplashScreen.Companion.installSplashScreen
import androidx.webkit.WebViewAssetLoader
import androidx.webkit.WebViewClientCompat
import com.quran.bangla.db.QuranDatabase
import com.quran.bangla.db.QuranRepository
import com.quran.bangla.util.AudioManager
import com.quran.bangla.util.BackupRestoreManager
import com.quran.bangla.util.SettingsManager

class MainActivity : AppCompatActivity() {
    private lateinit var webView: WebView
    private lateinit var audioManager: AudioManager

    @SuppressLint("SetJavaScriptEnabled")
    override fun onCreate(savedInstanceState: Bundle?) {
        installSplashScreen()
        super.onCreate(savedInstanceState)

        val settings = SettingsManager(this)
        audioManager = AudioManager(this, settings)
        val qdb = QuranDatabase(this).apply { ensureSeeded() }
        val repo = QuranRepository(qdb)
        val backup = BackupRestoreManager(qdb)

        webView = WebView(this)
        setContentView(webView)

        val assetLoader = WebViewAssetLoader.Builder()
            .addPathHandler("/assets/", WebViewAssetLoader.AssetsPathHandler(this))
            .build()

        webView.settings.apply {
            javaScriptEnabled = true
            domStorageEnabled = true
            allowFileAccess = false
        }

        webView.webViewClient = object : WebViewClientCompat() {
            override fun shouldInterceptRequest(view: WebView, request: WebResourceRequest): WebResourceResponse? {
                return assetLoader.shouldInterceptRequest(request.url)
            }
        }

        webView.addJavascriptInterface(WebAppBridge(repo, audioManager, settings, backup), "AndroidBridge")
        webView.loadUrl("https://appassets.androidplatform.net/assets/www/index.html")
    }

    override fun onResume() {
        super.onResume()
        webView.postDelayed({ audioManager.speakGreetingIfEnabled() }, 500)
    }

    override fun onDestroy() {
        audioManager.shutdown()
        super.onDestroy()
    }
}
"""
}

for path, content in kotlin_files.items():
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
print("All Kotlin files created successfully!")
