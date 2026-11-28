package io.github.rsingh0101.odin.network

import android.content.Context
import androidx.test.core.app.ApplicationProvider
import androidx.test.ext.junit.runners.AndroidJUnit4
import kotlinx.coroutines.test.runTest
import org.json.JSONObject
import org.junit.Assert.*
import org.junit.Before
import org.junit.Test
import org.junit.runner.RunWith
import java.io.File
import java.security.MessageDigest

@RunWith(AndroidJUnit4::class)
class KnowledgeUpdateManagerTest {

    private lateinit var context: Context
    private lateinit var manager: KnowledgeUpdateManager

    @Before
    fun setup() {
        context = ApplicationProvider.getApplicationContext()
        manager = KnowledgeUpdateManager(context)

        val prefs = context.getSharedPreferences("odin_knowledge_sync", Context.MODE_PRIVATE)
        prefs.edit().clear().commit()
        val cacheDir = File(context.filesDir, "ota_handbooks")
        cacheDir.deleteRecursively()
    }

    private fun sha256(text: String): String {
        val digest = MessageDigest.getInstance("SHA-256").digest(text.toByteArray(Charsets.UTF_8))
        return digest.joinToString("") { "%02x".format(it) }
    }

    @Test
    fun testAppSupportedSchemaConstant() {
        assertEquals(1, KnowledgeUpdateManager.APP_SUPPORTED_SCHEMA)
    }

    @Test
    fun testSchemaVersionChecking() {
        val jsonHigherSchema = """
            {
              "schema_version": 2,
              "cycle": "2026-12",
              "handbooks": []
            }
        """.trimIndent()

        val parsed = JSONObject(jsonHigherSchema)
        val schemaVer = parsed.optInt("schema_version", 1)
        assertTrue(schemaVer > KnowledgeUpdateManager.APP_SUPPORTED_SCHEMA)
    }

    @Test
    fun testStoredSha256ComputationAndCache() {
        val content = """{"id": "test", "parts": []}"""
        val expectedSha = sha256(content)

        val cacheDir = File(context.filesDir, "ota_handbooks").apply { mkdirs() }
        val file = File(cacheDir, "aws_handbook.json")
        file.writeText(content)

        val storedSha = manager.getStoredSha256("aws_handbook.json")
        assertEquals(expectedSha, storedSha)
    }

    @Test
    fun testGetCachedHandbookJsonReturnsNullWhenMissing() {
        assertNull(manager.getCachedHandbookJson("missing_handbook.json"))
    }

    @Test
    fun testGetCachedHandbookJsonReturnsContentWhenPresent() {
        val content = """{"id": "aws", "parts": []}"""
        val cacheDir = File(context.filesDir, "ota_handbooks").apply { mkdirs() }
        val file = File(cacheDir, "aws_handbook.json")
        file.writeText(content)

        assertEquals(content, manager.getCachedHandbookJson("aws_handbook.json"))
    }

    @Test
    fun testCheckAndSyncHandlesNetworkResultGracefully() = runTest {
        val result = manager.checkAndSync(force = true)
        assertNotNull(result)
    }
}
