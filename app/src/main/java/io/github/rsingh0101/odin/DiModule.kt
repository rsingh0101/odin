package io.github.rsingh0101.odin

import android.content.Context
import io.github.rsingh0101.odin.core.ai.AiRouter
import io.github.rsingh0101.odin.core.ai.GeminiProvider
import io.github.rsingh0101.odin.core.ai.OpenAiCompatProvider
import io.github.rsingh0101.odin.core.datastore.SettingsStore
import io.github.rsingh0101.odin.tts.TtsEngine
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