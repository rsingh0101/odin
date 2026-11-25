package com.example.odin.network

import android.content.Context
import dagger.hilt.android.qualifiers.ApplicationContext
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import org.json.JSONArray
import org.json.JSONObject
import java.io.File
import java.net.HttpURLConnection
import java.net.URL
import javax.inject.Inject
import javax.inject.Singleton

sealed interface KnowledgeUpdateResult {
    data class Updated(
        val cycle: String,
        val updatedFiles: List<String>
    ) : KnowledgeUpdateResult

    data class UpToDate(val cycle: String) : KnowledgeUpdateResult
    data class Failed(val reason: String) : KnowledgeUpdateResult
}

@Singleton
class KnowledgeUpdateManager @Inject constructor(
    @ApplicationContext private val context: Context
) {
    companion object {
        private const val BASE_RAW_URL =
            "https://raw.githubusercontent.com/rsingh0101/odin/main/app/src/main/assets/handbook"
        private const val MANIFEST_URL = "$BASE_RAW_URL/manifest.json"
        private const val PREFS_NAME = "odin_knowledge_sync"
        private const val KEY_LAST_CYCLE = "last_synced_cycle"
        private const val KEY_LAST_SYNC_MS = "last_sync_epoch_ms"
        private const val CONNECT_TIMEOUT_MS = 10_000
        private const val READ_TIMEOUT_MS = 15_000
    }

    private val prefs by lazy {
        context.getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE)
    }

    private val cacheDir: File by lazy {
        File(context.filesDir, "ota_handbooks").apply { mkdirs() }
    }

    fun getLastSyncedCycle(): String = prefs.getString(KEY_LAST_CYCLE, "bundled") ?: "bundled"

    fun getLastSyncTimestamp(): Long = prefs.getLong(KEY_LAST_SYNC_MS, 0L)

    /**
     * Returns the OTA-cached handbook JSON if available, or null to fall back to bundled assets.
     */
    fun getCachedHandbookJson(fileName: String): String? {
        val file = File(cacheDir, fileName)
        return if (file.exists() && file.length() > 0L) file.readText(Charsets.UTF_8) else null
    }

    /**
     * Checks remote manifest.json and downloads updated handbook files into internal storage.
     * Pass [onHandbooksUpdated] to trigger HandbookRepository re-indexing into Room.
     */
    suspend fun checkAndSync(
        force: Boolean = false,
        onHandbooksUpdated: suspend (List<String>) -> Unit = {}
    ): KnowledgeUpdateResult = withContext(Dispatchers.IO) {
        try {
            val manifestRaw = httpGet(MANIFEST_URL)
            val manifest = JSONObject(manifestRaw)

            val remoteCycle = manifest.optString("cycle")
                .ifBlank { manifest.optString("version", "unknown") }

            val localCycle = getLastSyncedCycle()
            if (!force && remoteCycle == localCycle && remoteCycle != "unknown") {
                return@withContext KnowledgeUpdateResult.UpToDate(remoteCycle)
            }

            val handbookFiles = extractFileNames(manifest)
            if (handbookFiles.isEmpty()) {
                return@withContext KnowledgeUpdateResult.Failed("Remote manifest listed no handbook files.")
            }

            val updatedFiles = mutableListOf<String>()
            for (fileName in handbookFiles) {
                val remoteJson = httpGet("$BASE_RAW_URL/$fileName")
                // Validate JSON structure before touching disk
                val parsed = JSONObject(remoteJson)
                if (!parsed.has("parts") && !parsed.has("concepts")) continue

                writeAtomically(File(cacheDir, fileName), remoteJson)
                updatedFiles.add(fileName)
            }

            if (updatedFiles.isEmpty()) {
                return@withContext KnowledgeUpdateResult.Failed("No valid handbook payloads downloaded.")
            }

            writeAtomically(File(cacheDir, "manifest.json"), manifestRaw)
            prefs.edit()
                .putString(KEY_LAST_CYCLE, remoteCycle)
                .putLong(KEY_LAST_SYNC_MS, System.currentTimeMillis())
                .apply()

            onHandbooksUpdated(updatedFiles)
            KnowledgeUpdateResult.Updated(cycle = remoteCycle, updatedFiles = updatedFiles)
        } catch (e: Exception) {
            KnowledgeUpdateResult.Failed(e.message ?: "Network sync failed")
        }
    }

    private fun extractFileNames(manifest: JSONObject): List<String> {
        val list = mutableListOf<String>()
        val array: JSONArray = manifest.optJSONArray("handbooks")
            ?: manifest.optJSONArray("files")
            ?: return list

        for (i in 0 until array.length()) {
            val item = array.get(i)
            val name = when (item) {
                is String -> item
                is JSONObject -> item.optString("file").ifBlank { item.optString("filename") }
                else -> ""
            }
            if (name.endsWith(".json")) {
                list.add(name.substringAfterLast("/"))
            }
        }
        return list
    }

    private fun writeAtomically(target: File, content: String) {
        val tmp = File(target.parentFile, "${target.name}.tmp")
        tmp.writeText(content, Charsets.UTF_8)
        if (!tmp.renameTo(target)) {
            target.writeText(content, Charsets.UTF_8)
            tmp.delete()
        }
    }

    private fun httpGet(urlString: String): String {
        val conn = (URL(urlString).openConnection() as HttpURLConnection).apply {
            requestMethod = "GET"
            connectTimeout = CONNECT_TIMEOUT_MS
            readTimeout = READ_TIMEOUT_MS
            setRequestProperty("Accept", "application/json")
            setRequestProperty("User-Agent", "Odin-Android/1.0")
        }
        try {
            val code = conn.responseCode
            if (code !in 200..299) {
                throw IllegalStateException("HTTP $code fetching $urlString")
            }
            return conn.inputStream.bufferedReader(Charsets.UTF_8).use { it.readText() }
        } finally {
            conn.disconnect()
        }
    }
}
