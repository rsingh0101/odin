package io.github.rsingh0101.odin.core.ai

import io.github.rsingh0101.odin.core.datastore.SettingsStore
import io.github.rsingh0101.odin.core.model.AiException
import io.github.rsingh0101.odin.core.model.AiRequest
import io.github.rsingh0101.odin.core.model.Role
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.flow
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import org.json.JSONArray
import org.json.JSONObject

class OpenAiCompatProvider(private val http: OkHttpClient, private val settings: SettingsStore) : AiProvider {
    override val id = "compat"
    override val displayName = "OpenAI-compatible endpoint"
    override suspend fun isConfigured(): Boolean {
        val s = settings.current()
        return s.compatBase.isNotBlank() && s.compatModel.isNotBlank()
    }

    private suspend fun buildBody(request: AiRequest, stream: Boolean, schema: JSONObject? = null): JSONObject {
        val s = settings.current()
        val msgs = JSONArray().put(JSONObject().put("role", "system").put("content", request.system))
        request.messages.filter { it.text.isNotBlank() }.forEach {
            msgs.put(JSONObject().put("role", if (it.role == Role.USER) "user" else "assistant").put("content", it.text))
        }
        val body = JSONObject().put("model", s.compatModel).put("stream", stream)
            .put("temperature", request.temperature.toDouble()).put("max_tokens", request.maxTokens)
            .put("messages", msgs)

        if (schema != null) {
            body.put("response_format", JSONObject()
                .put("type", "json_schema")
                .put("json_schema", JSONObject()
                    .put("name", "structured_output")
                    .put("schema", schema)
                    .put("strict", true)
                ))
        }
        return body
    }

    override fun stream(request: AiRequest): Flow<String> = flow {
        val s = settings.current()
        val b = Request.Builder()
            .url(s.compatBase.trimEnd('/') + "/chat/completions")
            .post(buildBody(request, stream = true).toString().toRequestBody("application/json".toMediaType()))
        if (s.compatKey.isNotBlank()) b.header("Authorization", "Bearer ${s.compatKey}")
        http.streamSse(b.build()) { j ->
            j.optJSONArray("choices")?.optJSONObject(0)?.optJSONObject("delta")?.optString("content")
        }.collect { emit(it) }
    }

    override suspend fun generateStructured(request: AiRequest, schema: JSONObject): String {
        val s = settings.current()
        val b = Request.Builder()
            .url(s.compatBase.trimEnd('/') + "/chat/completions")
            .post(buildBody(request, stream = false, schema).toString().toRequestBody("application/json".toMediaType()))
        if (s.compatKey.isNotBlank()) b.header("Authorization", "Bearer ${s.compatKey}")

        return kotlinx.coroutines.withContext(kotlinx.coroutines.Dispatchers.IO) {
            http.newCall(b.build()).execute().use { resp ->
                if (!resp.isSuccessful) {
                    throw AiException("HTTP ${resp.code}: ${resp.body?.string()?.take(300)}", resp.code)
                }
                val j = JSONObject(resp.body!!.string())
                j.optJSONArray("choices")?.optJSONObject(0)?.optJSONObject("message")?.optString("content") ?: ""
            }
        }
    }
}