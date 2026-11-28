package io.github.rsingh0101.odin.core.model

enum class Role { USER, ASSISTANT }
data class AiMessage(val role: Role, val text: String)
data class AiRequest(
    val system: String,
    val messages: List<AiMessage>,
    val temperature: Float = 0.4f,
    val maxTokens: Int = 2048,
)

class AiException(message: String, val code: Int? = null) : Exception(message)