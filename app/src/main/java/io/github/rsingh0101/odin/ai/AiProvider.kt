package io.github.rsingh0101.odin.core.ai

import io.github.rsingh0101.odin.core.model.AiRequest
import io.github.rsingh0101.odin.core.model.AiException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.flow
import kotlinx.coroutines.flow.flowOn
import okhttp3.OkHttpClient
import okhttp3.Request
import org.json.JSONObject

interface AiProvider {
    val id: String
    val displayName: String
    suspend fun isConfigured(): Boolean
    fun stream(request: AiRequest): Flow<String>
    suspend fun complete(request: AiRequest): String {
        val sb = StringBuilder()
        stream(request).collect { sb.append(it) }
        return sb.toString()
    }
    suspend fun generateStructured(request: AiRequest, schema: JSONObject): String
}

internal fun OkHttpClient.streamSse(req: Request, extract: (JSONObject) -> String?): Flow<String> = flow {
    newCall(req).execute().use { resp ->
        if (!resp.isSuccessful) {
            throw AiException("HTTP ${resp.code}: ${resp.body?.string()?.take(300)}", resp.code)
        }
        val src = resp.body!!.source()
        while (true) {
            val line = src.readUtf8Line() ?: break
            if (!line.startsWith("data:")) continue
            val data = line.removePrefix("data:").trim()
            if (data.isEmpty() || data == "[DONE]") continue
            val text = extract(JSONObject(data))
            if (!text.isNullOrEmpty()) emit(text)
        }
    }
}.flowOn(Dispatchers.IO)