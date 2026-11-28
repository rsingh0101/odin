package io.github.rsingh0101.odin.core.datastore

import android.content.Context
import android.security.keystore.KeyGenParameterSpec
import android.security.keystore.KeyProperties
import android.util.Base64
import androidx.datastore.preferences.core.edit
import androidx.datastore.preferences.core.floatPreferencesKey
import androidx.datastore.preferences.core.stringPreferencesKey
import androidx.datastore.preferences.preferencesDataStore
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.flow.map
import java.security.KeyStore
import javax.crypto.Cipher
import javax.crypto.KeyGenerator
import javax.crypto.SecretKey
import javax.crypto.spec.GCMParameterSpec

private val Context.ds by preferencesDataStore("odin_settings")

object KeyStoreHelper {
    private const val ALIAS = "OdinKeyAlias"
    private const val ANDROID_KEYSTORE = "AndroidKeyStore"
    private const val TRANSFORMATION = "AES/GCM/NoPadding"

    private fun getSecretKey(): SecretKey {
        val keyStore = KeyStore.getInstance(ANDROID_KEYSTORE).apply { load(null) }
        if (!keyStore.containsAlias(ALIAS)) {
            val keyGenerator = KeyGenerator.getInstance(KeyProperties.KEY_ALGORITHM_AES, ANDROID_KEYSTORE)
            keyGenerator.init(
                KeyGenParameterSpec.Builder(
                    ALIAS,
                    KeyProperties.PURPOSE_ENCRYPT or KeyProperties.PURPOSE_DECRYPT
                )
                    .setBlockModes(KeyProperties.BLOCK_MODE_GCM)
                    .setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_NONE)
                    .build()
            )
            return keyGenerator.generateKey()
        }
        return (keyStore.getEntry(ALIAS, null) as KeyStore.SecretKeyEntry).secretKey
    }

    fun encrypt(plainText: String): String {
        if (plainText.isBlank()) return ""
        val cipher = Cipher.getInstance(TRANSFORMATION)
        cipher.init(Cipher.ENCRYPT_MODE, getSecretKey())
        val iv = cipher.iv
        val encryptedBytes = cipher.doFinal(plainText.toByteArray(Charsets.UTF_8))
        val combined = ByteArray(iv.size + encryptedBytes.size)
        System.arraycopy(iv, 0, combined, 0, iv.size)
        System.arraycopy(encryptedBytes, 0, combined, iv.size, encryptedBytes.size)
        return Base64.encodeToString(combined, Base64.NO_WRAP)
    }

    fun decrypt(encryptedText: String): String {
        if (encryptedText.isBlank()) return ""
        return try {
            val combined = Base64.decode(encryptedText, Base64.NO_WRAP)
            val iv = combined.copyOfRange(0, 12)
            val encryptedBytes = combined.copyOfRange(12, combined.size)
            val cipher = Cipher.getInstance(TRANSFORMATION)
            val spec = GCMParameterSpec(128, iv)
            cipher.init(Cipher.DECRYPT_MODE, getSecretKey(), spec)
            String(cipher.doFinal(encryptedBytes), Charsets.UTF_8)
        } catch (_: Exception) {
            ""
        }
    }
}

data class Settings(
    val provider: String = "gemini",
    val geminiKey: String = "",
    val geminiModel: String = "gemini-2.5-flash",
    val compatBase: String = "",
    val compatModel: String = "",
    val compatKey: String = "",
    val ttsRate: Float = 1.0f,
)

class SettingsStore(private val ctx: Context) {
    private val kProvider = stringPreferencesKey("provider")
    private val kGKeyEncrypted = stringPreferencesKey("gemini_key_enc")
    private val kGModel = stringPreferencesKey("gemini_model")
    private val kCBase = stringPreferencesKey("compat_base")
    private val kCModel = stringPreferencesKey("compat_model")
    private val kCKeyEncrypted = stringPreferencesKey("compat_key_enc")
    private val kRate = floatPreferencesKey("tts_rate")

    val flow: Flow<Settings> = ctx.ds.data.map { p ->
        val d = Settings()
        val encGKey = p[kGKeyEncrypted] ?: ""
        val encCKey = p[kCKeyEncrypted] ?: ""
        Settings(
            provider = p[kProvider] ?: d.provider,
            geminiKey = KeyStoreHelper.decrypt(encGKey),
            geminiModel = p[kGModel] ?: d.geminiModel,
            compatBase = p[kCBase] ?: d.compatBase,
            compatModel = p[kCModel] ?: d.compatModel,
            compatKey = KeyStoreHelper.decrypt(encCKey),
            ttsRate = p[kRate] ?: d.ttsRate,
        )
    }

    suspend fun current(): Settings = flow.first()

    suspend fun save(s: Settings) {
        ctx.ds.edit { p ->
            p[kProvider] = s.provider
            p[kGKeyEncrypted] = KeyStoreHelper.encrypt(s.geminiKey.trim())
            p[kGModel] = s.geminiModel.trim()
            p[kCBase] = s.compatBase.trim()
            p[kCModel] = s.compatModel.trim()
            p[kCKeyEncrypted] = KeyStoreHelper.encrypt(s.compatKey.trim())
            p[kRate] = s.ttsRate
        }
    }
}