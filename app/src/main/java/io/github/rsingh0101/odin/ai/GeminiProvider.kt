package io.github.rsingh0101.odin.core.ai

import io.github.rsingh0101.odin.core.datastore.SettingsStore
import io.github.rsingh0101.odin.core.model.AiException
import io.github.rsingh0101.odin.core.model.AiRequest
import io.github.rsingh0101.odin.core.model.Role
import kotlinx.coroutines.flow.Flow
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import org.json.JSONArray
import org.json.JSONObject

class GeminiProvider(private val http: OkHttpClient, private val settings: SettingsStore) : AiProvider {
    override val id = "gemini"
    override val displayName = "Google Gemini (API key)"
    override suspend fun isConfigured() = settings.current().geminiKey.isNotBlank()

    private fun buildBody(request: AiRequest, schema: JSONObject? = null): JSONObject {
        val genConfig = JSONObject()
            .put("temperature", request.temperature.toDouble())
            .put("maxOutputTokens", request.maxTokens)
        if (schema != null) {
            genConfig.put("responseMimeType", "application/json")
            genConfig.put("responseSchema", schema)
        }

        return JSONObject()
            .put("systemInstruction", JSONObject().put("parts", JSONArray().put(JSONObject().put("text", request.system))))
            .put("contents", JSONArray().also { arr ->
                request.messages.filter { it.text.isNotBlank() }.forEach { m ->
                    arr.put(JSONObject()
                        .put("role", if (m.role == Role.USER) "user" else "model")
                        .put("parts", JSONArray().put(JSONObject().put("text", m.text))))
                }
            })
            .put("generationConfig", genConfig)
    }

    override fun stream(request: AiRequest): Flow<String> {
        return kotlinx.coroutines.flow.flow {
            val s = settings.current()
            val model = s.geminiModel
            val req = Request.Builder()
                .url("https://generativelanguage.googleapis.com/v1beta/models/$model:streamGenerateContent?alt=sse")
                .header("x-goog-api-key", s.geminiKey)
                .post(buildBody(request).toString().toRequestBody("application/json".toMediaType()))
                .build()
            http.streamSse(req) { j ->
                val parts = j.optJSONArray("candidates")?.optJSONObject(0)
                    ?.optJSONObject("content")?.optJSONArray("parts")
                if (parts == null) null else buildString {
                    for (i in 0 until parts.length()) append(parts.getJSONObject(i).optString("text"))
                }
            }.collect { emit(it) }
        }
    }

    override suspend fun generateStructured(request: AiRequest, schema: JSONObject): String {
        val s = settings.current()
        val model = s.geminiModel
        val req = Request.Builder()
            .url("https://generativelanguage.googleapis.com/v1beta/models/$model:generateContent")
            .header("x-goog-api-key", s.geminiKey)
            .post(buildBody(request, schema).toString().toRequestBody("application/json".toMediaType()))
            .build()

        return kotlinx.coroutines.withContext(kotlinx.coroutines.Dispatchers.IO) {
            http.newCall(req).execute().use { resp ->
                if (!resp.isSuccessful) {
                    throw AiException("HTTP ${resp.code}: ${resp.body?.string()?.take(300)}", resp.code)
                }
                val j = JSONObject(resp.body!!.string())
                val parts = j.optJSONArray("candidates")?.optJSONObject(0)
                    ?.optJSONObject("content")?.optJSONArray("parts")
                buildString {
                    if (parts != null) {
                        for (i in 0 until parts.length()) append(parts.getJSONObject(i).optString("text"))
                    }
                }
            }
        }
    }
}