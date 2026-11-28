package io.github.rsingh0101.odin.tts

import android.content.Context
import android.speech.tts.TextToSpeech
import android.speech.tts.UtteranceProgressListener
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import java.util.Locale

data class TtsState(val speaking: Boolean = false, val index: Int = 0, val total: Int = 0)

/** Paragraph-level read-aloud. Swap this class for a neural/cloud voice or a Media3 service later. */
class TtsEngine(ctx: Context) : TextToSpeech.OnInitListener {
    private val tts = TextToSpeech(ctx.applicationContext, this)
    private var ready = false
    private var rate = 1.0f
    private var paragraphs: List<String> = emptyList()
    private var index = 0
    private val _state = MutableStateFlow(TtsState())
    val state: StateFlow<TtsState> = _state.asStateFlow()

    override fun onInit(status: Int) {
        ready = status == TextToSpeech.SUCCESS
        if (!ready) return
        tts.language = Locale.getDefault()
        tts.setSpeechRate(rate)
        tts.setOnUtteranceProgressListener(object : UtteranceProgressListener() {
            override fun onStart(utteranceId: String?) {}
            override fun onDone(utteranceId: String?) = advance()
            @Deprecated("Deprecated in Java")
            override fun onError(utteranceId: String?) = finish()
        })
    }

    fun play(text: String) {
        paragraphs = text.split(Regex("\n\\s*\n")).map { it.trim() }.filter { it.isNotEmpty() }
        index = 0
        speakCurrent()
    }

    fun pause() { tts.stop(); _state.value = _state.value.copy(speaking = false) }
    fun resume() = speakCurrent()
    fun stop() { tts.stop(); finish() }
    fun setRate(r: Float) { rate = r; if (ready) tts.setSpeechRate(r) }
    fun shutdown() { tts.stop(); tts.shutdown() }

    private fun speakCurrent() {
        if (!ready || index >= paragraphs.size) { finish(); return }
        tts.speak(paragraphs[index], TextToSpeech.QUEUE_FLUSH, null, "p$index")
        _state.value = TtsState(true, index, paragraphs.size)
    }

    private fun advance() { index++; if (index < paragraphs.size) speakCurrent() else finish() }
    private fun finish() { index = 0; _state.value = TtsState() }
}