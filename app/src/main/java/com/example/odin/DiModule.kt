package com.example.odin

import android.content.Context
import com.example.odin.core.ai.AiRouter
import com.example.odin.core.ai.GeminiProvider
import com.example.odin.core.ai.OpenAiCompatProvider
import com.example.odin.core.datastore.SettingsStore
import com.example.odin.core.tts.TtsEngine
import dagger.Module
import dagger.Provides
import dagger.hilt.InstallIn
import dagger.hilt.android.qualifiers.ApplicationContext
import dagger.hilt.components.SingletonComponent
import okhttp3.OkHttpClient
import java.util.concurrent.TimeUnit
import javax.inject.Singleton
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.launch

@Module
@InstallIn(SingletonComponent::class)
object DiModule {
    @Provides
    @Singleton
    fun provideHttpClient(): OkHttpClient {
        return OkHttpClient.Builder().readTimeout(90, TimeUnit.SECONDS).build()
    }

    @Provides
    @Singleton
    fun provideSettingsStore(@ApplicationContext ctx: Context): SettingsStore {
        return SettingsStore(ctx)
    }

    @Provides
    @Singleton
    fun provideAiRouter(settings: SettingsStore, http: OkHttpClient): AiRouter {
        val providers = listOf(
            GeminiProvider(http, settings),
            OpenAiCompatProvider(http, settings)
        )
        return AiRouter(settings, providers)
    }

    @Provides
    @Singleton
    fun provideTtsEngine(@ApplicationContext ctx: Context, settings: SettingsStore): TtsEngine {
        val tts = TtsEngine(ctx)
        val scope = CoroutineScope(SupervisorJob() + Dispatchers.Main)
        scope.launch { settings.flow.collect { tts.setRate(it.ttsRate) } }
        return tts
    }
}