package io.github.rsingh0101.odin.network

import android.content.Context
import dagger.hilt.android.qualifiers.ApplicationContext
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import org.json.JSONArray
import org.json.JSONObject
import java.io.File
import java.net.HttpURLConnection
import java.net.URL
import java.security.MessageDigest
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
        const val APP_SUPPORTED_SCHEMA = 1
        private const val BASE_RAW_URL =
            "https://raw.githubusercontent.com/rsingh0101/odin/main/app/src/main/assets/handbook"
        private const val MANIFEST_URL = "$BASE_RAW_URL/manifest.json"
        private const val PREFS_NAME = "odin_knowledge_sync"
        private const val KEY_LAST_CYCLE = "last_synced_cycle"
        private const val KEY_LAST_SYNC_MS = "last_sync_epoch_ms"
        private const val KEY_MANIFEST_ETAG = "manifest_etag"
        private const val KEY_SHA256_PREFIX = "sha256_"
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

    fun getSavedEtag(): String? = prefs.getString(KEY_MANIFEST_ETAG, null)

    fun getStoredSha256(fileName: String): String? {
        val cachedSha = prefs.getString("$KEY_SHA256_PREFIX$fileName", null)
        if (!cachedSha.isNullOrBlank()) return cachedSha
        val file = File(cacheDir, fileName)
        if (file.exists() && file.length() > 0L) {
            val computed = calculateSha256(file.readText(Charsets.UTF_8))
            prefs.edit().putString("$KEY_SHA256_PREFIX$fileName", computed).apply()
            return computed
        }
        return null
    }

    /**
     * Returns the OTA-cached handbook JSON if available, or null to fall back to bundled assets.
     */
    fun getCachedHandbookJson(fileName: String): String? {
        val file = File(cacheDir, fileName)
        return if (file.exists() && file.length() > 0L) file.readText(Charsets.UTF_8) else null
    }

    data class HandbookManifestItem(
        val fileName: String,
        val sha256: String?
    )

    private data class HttpResponse(
        val statusCode: Int,
        val body: String?,
        val etag: String?
    )

    /**
     * Checks remote manifest.json and downloads updated handbook files into internal storage.
     * Pass [onHandbooksUpdated] to trigger HandbookRepository re-indexing into Room.
     */
    suspend fun checkAndSync(
        force: Boolean = false,
        onHandbooksUpdated: suspend (List<String>) -> Unit = {}
    ): KnowledgeUpdateResult = withContext(Dispatchers.IO) {
        try {
            val savedEtag = if (force) null else prefs.getString(KEY_MANIFEST_ETAG, null)
            val manifestResp = httpGet(MANIFEST_URL, savedEtag)

            if (manifestResp.statusCode == HttpURLConnection.HTTP_NOT_MODIFIED) {
                return@withContext KnowledgeUpdateResult.UpToDate(getLastSyncedCycle())
            }

            val manifestRaw = manifestResp.body
                ?: return@withContext KnowledgeUpdateResult.Failed("Empty response for manifest.")
            val manifest = JSONObject(manifestRaw)

            val remoteSchemaVersion = manifest.optInt("schema_version", manifest.optInt("schema", 1))
            if (remoteSchemaVersion > APP_SUPPORTED_SCHEMA) {
                return@withContext KnowledgeUpdateResult.Failed("Unsupported schema_version $remoteSchemaVersion (max supported $APP_SUPPORTED_SCHEMA)")
            }

            val remoteCycle = manifest.optString("cycle")
                .ifBlank { manifest.optString("version", "unknown") }

            val items = extractHandbookItems(manifest)
            if (items.isEmpty()) {
                return@withContext KnowledgeUpdateResult.Failed("Remote manifest listed no handbook files.")
            }

            val updatedFiles = mutableListOf<String>()
            var downloadAttempts = 0

            for (item in items) {
                val fileName = item.fileName
                val remoteSha = item.sha256
                val localFile = File(cacheDir, fileName)

                if (remoteSha != null && localFile.exists() && localFile.length() > 0L) {
                    val localSha = getStoredSha256(fileName)
                    if (localSha != null && localSha.equals(remoteSha, ignoreCase = true)) {
                        // File is up to date, skip downloading
                        continue
                    }
                }

                downloadAttempts++
                val payloadResp = httpGet("$BASE_RAW_URL/$fileName", etag = null)
                val remoteJson = payloadResp.body
                    ?: continue

                val downloadedSha = calculateSha256(remoteJson)
                if (remoteSha != null && !downloadedSha.equals(remoteSha, ignoreCase = true)) {
                    // SHA-256 mismatch - verify before writing atomically
                    continue
                }

                // Validate JSON structure before touching disk
                val parsed = JSONObject(remoteJson)
                if (!parsed.has("parts") && !parsed.has("concepts")) continue

                writeAtomically(localFile, remoteJson)
                prefs.edit().putString("$KEY_SHA256_PREFIX$fileName", downloadedSha).apply()
                updatedFiles.add(fileName)
            }

            if (downloadAttempts > 0 && updatedFiles.isEmpty()) {
                return@withContext KnowledgeUpdateResult.Failed("No valid handbook payloads downloaded.")
            }

            writeAtomically(File(cacheDir, "manifest.json"), manifestRaw)
            val editor = prefs.edit()
                .putString(KEY_LAST_CYCLE, remoteCycle)
                .putLong(KEY_LAST_SYNC_MS, System.currentTimeMillis())

            if (manifestResp.etag != null) {
                editor.putString(KEY_MANIFEST_ETAG, manifestResp.etag)
            }
            editor.apply()

            if (updatedFiles.isNotEmpty()) {
                onHandbooksUpdated(updatedFiles)
                KnowledgeUpdateResult.Updated(cycle = remoteCycle, updatedFiles = updatedFiles)
            } else {
                KnowledgeUpdateResult.UpToDate(cycle = remoteCycle)
            }
        } catch (e: Exception) {
            KnowledgeUpdateResult.Failed(e.message ?: "Network sync failed")
        }
    }

    private fun extractHandbookItems(manifest: JSONObject): List<HandbookManifestItem> {
        val list = mutableListOf<HandbookManifestItem>()
        val array: JSONArray = manifest.optJSONArray("handbooks")
            ?: manifest.optJSONArray("files")
            ?: return list

        for (i in 0 until array.length()) {
            val item = array.get(i)
            when (item) {
                is String -> {
                    if (item.endsWith(".json")) {
                        list.add(HandbookManifestItem(item.substringAfterLast("/"), null))
                    }
                }
                is JSONObject -> {
                    val name = item.optString("file").ifBlank { item.optString("filename") }
                    val sha = item.optString("sha256").ifBlank { null }
                    if (name.endsWith(".json")) {
                        list.add(HandbookManifestItem(name.substringAfterLast("/"), sha))
                    }
                }
            }
        }
        return list
    }

    private fun calculateSha256(text: String): String {
        val bytes = text.toByteArray(Charsets.UTF_8)
        val md = MessageDigest.getInstance("SHA-256")
        val digest = md.digest(bytes)
        return digest.joinToString("") { "%02x".format(it) }
    }

    private fun writeAtomically(target: File, content: String) {
        val tmp = File(target.parentFile, "${target.name}.tmp")
        tmp.writeText(content, Charsets.UTF_8)
        if (!tmp.renameTo(target)) {
            target.writeText(content, Charsets.UTF_8)
            tmp.delete()
        }
    }

    private fun httpGet(urlString: String, etag: String? = null): HttpResponse {
        val conn = (URL(urlString).openConnection() as HttpURLConnection).apply {
            requestMethod = "GET"
            connectTimeout = CONNECT_TIMEOUT_MS
            readTimeout = READ_TIMEOUT_MS
            setRequestProperty("Accept", "application/json")
            setRequestProperty("User-Agent", "Odin-Android/1.0")
            if (!etag.isNullOrBlank()) {
                setRequestProperty("If-None-Match", etag)
            }
        }
        try {
            val code = conn.responseCode
            if (code == HttpURLConnection.HTTP_NOT_MODIFIED) {
                return HttpResponse(code, null, etag)
            }
            if (code !in 200..299) {
                throw IllegalStateException("HTTP $code fetching $urlString")
            }
            val responseEtag = conn.getHeaderField("ETag") ?: conn.getHeaderField("etag")
            val body = conn.inputStream.bufferedReader(Charsets.UTF_8).use { it.readText() }
            return HttpResponse(code, body, responseEtag)
        } finally {
            conn.disconnect()
        }
    }
}
