package io.github.rsingh0101.odin.core.ai

import io.github.rsingh0101.odin.core.datastore.SettingsStore
import io.github.rsingh0101.odin.core.model.AiRequest
import io.github.rsingh0101.odin.core.model.AiException
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.flow
import org.json.JSONObject

class AiRouter(private val settings: SettingsStore, val providers: List<AiProvider>) {
    private suspend fun pick(): AiProvider {
        val want = settings.current().provider
        providers.firstOrNull { it.id == want && it.isConfigured() }?.let { return it }
        providers.firstOrNull { it.isConfigured() }?.let { return it }
        throw AiException("No AI provider is configured. Open Settings and add a key.")
    }

    fun stream(request: AiRequest): Flow<String> = flow { pick().stream(request).collect { emit(it) } }
    suspend fun complete(request: AiRequest): String = pick().complete(request)
    suspend fun generateStructured(request: AiRequest, schema: JSONObject): String = pick().generateStructured(request, schema)
}