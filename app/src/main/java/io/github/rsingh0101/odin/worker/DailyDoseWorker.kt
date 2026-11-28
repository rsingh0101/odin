package io.github.rsingh0101.odin.worker

import android.content.Context
import android.util.Log
import androidx.hilt.work.HiltWorker
import androidx.work.CoroutineWorker
import androidx.work.WorkerParameters
import io.github.rsingh0101.odin.core.database.SourcesDao
import io.github.rsingh0101.odin.core.database.UpdatesDao
import io.github.rsingh0101.odin.core.database.UpdateItemEntity
import dagger.assisted.Assisted
import dagger.assisted.AssistedInject
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import okhttp3.OkHttpClient
import okhttp3.Request
import org.json.JSONObject
import java.net.URI

@HiltWorker
class DailyDoseWorker @AssistedInject constructor(
    @Assisted appContext: Context,
    @Assisted workerParams: WorkerParameters,
    private val sourcesDao: SourcesDao,
    private val updatesDao: UpdatesDao,
    private val httpClient: OkHttpClient
) : CoroutineWorker(appContext, workerParams) {

    private val allowListedHosts = listOf(
        "kernel.org",
        "man7.org",
        "git-scm.com",
        "github.com",
        "python.org",
        "go.dev",
        "amazon.com",
        "aws.amazon.com",
        "google.com",
        "cloud.google.com",
        "kubernetes.io",
        "owasp.org",
        "cisa.gov",
        "krebsonsecurity.com",
        "lwn.net",
        "github.blog"
    )

    override suspend fun doWork(): Result = withContext(Dispatchers.IO) {
        try {
            val sources = sourcesDao.getAllSources()
            for (source in sources) {
                if (!isHostAllowed(source.url)) {
                    Log.w("DailyDoseWorker", "Skipping non-allowlisted source: ${source.url}")
                    continue
                }

                val reqBuilder = Request.Builder().url(source.url)
                source.eTag?.let { reqBuilder.addHeader("If-None-Match", it) }
                source.lastModified?.let { reqBuilder.addHeader("If-Modified-Since", it) }
                
                val req = reqBuilder.build()
                val response = try {
                    httpClient.newCall(req).execute()
                } catch (e: Exception) {
                    Log.e("DailyDoseWorker", "Failed fetching ${source.url}: ${e.message}")
                    continue // Tolerate network failures and continue
                }

                if (response.code == 304) {
                    continue // Not modified
                }

                if (response.isSuccessful) {
                    val body = response.body?.string() ?: continue
                    val newETag = response.header("ETag")
                    val newLastModified = response.header("Last-Modified")
                    
                    try {
                        val root = JSONObject(body)
                        val updatesArray = root.optJSONArray("updates") ?: continue
                        for (i in 0 until updatesArray.length()) {
                            val updateObj = updatesArray.getJSONObject(i)
                            val sourceUrl = updateObj.optString("sourceUrl", source.url)
                            val quote = updateObj.optString("quote", "")
                            val summary = updateObj.optString("summary", "")

                            // Mandatory Validation
                            if (!validateUpdate(sourceUrl, quote, summary)) {
                                Log.w("DailyDoseWorker", "Discarded update failing validation: $sourceUrl")
                                continue
                            }

                            val title = updateObj.optString("title", "").takeIf { it.isNotBlank() } ?: continue

                            val update = UpdateItemEntity(
                                relatedConceptId = updateObj.optString("relatedConceptId", null).takeIf { !it.isNullOrBlank() },
                                stackId = source.stackId,
                                title = title,
                                summary = summary,
                                sourceUrl = sourceUrl,
                                quote = quote,
                                fetchedAt = System.currentTimeMillis()
                            )
                            updatesDao.insertUpdate(update)
                        }
                        
                        sourcesDao.upsertSource(source.copy(eTag = newETag, lastModified = newLastModified))
                    } catch (e: Exception) {
                        Log.e("DailyDoseWorker", "Failed to parse update for ${source.url}: ${e.message}")
                    }
                }
            }
            Result.success()
        } catch (e: Exception) {
            Log.e("DailyDoseWorker", "Worker failed: ${e.message}")
            Result.retry()
        }
    }

    private fun isHostAllowed(url: String): Boolean {
        val host = try { URI(url).host } catch (e: Exception) { null } ?: return false
        return allowListedHosts.any { host.equals(it, ignoreCase = true) || host.endsWith(".$it", ignoreCase = true) }
    }

    private fun validateUpdate(sourceUrl: String, quote: String, summary: String): Boolean {
        if (!isHostAllowed(sourceUrl)) return false
        if (quote.isBlank()) return false
        if (summary.isBlank() || summary.split("\\s+".toRegex()).size > 40) return false
        return true
    }
}