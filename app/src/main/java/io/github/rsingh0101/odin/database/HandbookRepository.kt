package io.github.rsingh0101.odin.core.database

import android.content.Context
import android.util.Log
import androidx.room.withTransaction
import io.github.rsingh0101.odin.network.KnowledgeUpdateManager
import dagger.hilt.android.qualifiers.ApplicationContext
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.flowOf
import kotlinx.coroutines.flow.map
import kotlinx.coroutines.withContext
import org.json.JSONObject
import javax.inject.Inject
import javax.inject.Singleton

@Singleton
class HandbookRepository @Inject constructor(
    @ApplicationContext private val context: Context,
    private val odinDatabase: OdinDatabase,
    private val handbookDao: HandbookDao,
    private val handbookProgressDao: HandbookProgressDao,
    private val knowledgeUpdateManager: KnowledgeUpdateManager = KnowledgeUpdateManager(context)
) {
    private fun loadHandbookJson(fileName: String): String? {
        val cached = knowledgeUpdateManager.getCachedHandbookJson(fileName)
        if (cached != null) return cached
        return try {
            val assetPath = "handbook/$fileName"
            context.assets.open(assetPath).bufferedReader().use { it.readText() }
        } catch (e: Exception) {
            null
        }
    }

    private suspend fun parseAndSeedHandbookJson(jsonString: String) {
        val root = JSONObject(jsonString)
        if (!root.has("id") || !root.has("parts")) return

        val hbId = root.getString("id")
        val stackId = root.getString("stackId")
        val title = root.getString("title")
        val subtitle = root.optString("subtitle", "")
        val version = root.getString("version")
        val description = root.getString("description")

        val handbook = HandbookEntity(
            id = hbId,
            stackId = stackId,
            title = title,
            subtitle = subtitle,
            version = version,
            description = description
        )

        val partsList = mutableListOf<HandbookPartEntity>()
        val chaptersList = mutableListOf<HandbookChapterEntity>()
        val sectionsList = mutableListOf<HandbookSectionEntity>()
        val blocksList = mutableListOf<HandbookBlockEntity>()

        val partsArr = root.getJSONArray("parts")
        for (p in 0 until partsArr.length()) {
            val pObj = partsArr.getJSONObject(p)
            val partId = pObj.getString("id")
            val partNum = pObj.optInt("partNumber", p + 1)
            val partTitle = pObj.getString("title")
            val partSubtitle = pObj.optString("subtitle", "")

            partsList.add(
                HandbookPartEntity(
                    id = partId,
                    handbookId = hbId,
                    partNumber = partNum,
                    title = partTitle,
                    subtitle = partSubtitle,
                    orderingIndex = p
                )
            )

            val chArr = pObj.getJSONArray("chapters")
            for (c in 0 until chArr.length()) {
                val cObj = chArr.getJSONObject(c)
                val chId = cObj.getString("id")
                val rawChNum = cObj.optString("chapterNumber", "")
                val chNum = if (rawChNum.isNotEmpty() && !rawChNum.startsWith("Chapter") && !rawChNum.startsWith("Phase") && !rawChNum.startsWith("Vol")) {
                    "Chapter $rawChNum"
                } else {
                    rawChNum
                }
                val chTitle = cObj.getString("title")

                chaptersList.add(
                    HandbookChapterEntity(
                        id = chId,
                        partId = partId,
                        chapterNumber = chNum,
                        title = chTitle,
                        orderingIndex = c
                    )
                )

                val secArr = cObj.getJSONArray("sections")
                for (s in 0 until secArr.length()) {
                    val sObj = secArr.getJSONObject(s)
                    val secId = sObj.getString("id")
                    val secNum = sObj.optString("sectionNumber", "")
                    val secTitle = sObj.getString("title")
                    val srcDoc = sObj.optString("sourceDocument", "Technical Handbook Reference")
                    val srcPage = sObj.optInt("sourcePage", 1)
                    val vNote = sObj.optString("verificationNote", "").takeIf { it.isNotEmpty() }

                    sectionsList.add(
                        HandbookSectionEntity(
                            id = secId,
                            chapterId = chId,
                            sectionNumber = secNum,
                            title = secTitle,
                            sourceDocument = srcDoc,
                            sourcePage = srcPage,
                            orderingIndex = s,
                            verificationNote = vNote
                        )
                    )

                    val blkArr = sObj.getJSONArray("blocks")
                    for (b in 0 until blkArr.length()) {
                        val bObj = blkArr.getJSONObject(b)
                        val blkId = bObj.getString("id")
                        val blkType = bObj.getString("blockType")
                        val blkTitle = bObj.optString("title", "").takeIf { it.isNotEmpty() }
                        val content = bObj.getString("content")
                        val lang = bObj.optString("codeLanguage", "").takeIf { it.isNotEmpty() }
                        val diagram = bObj.optString("diagramData", "").takeIf { it.isNotEmpty() }
                        val metaObj = bObj.optJSONObject("metadata") ?: JSONObject()
                        if (bObj.has("source_url") && !metaObj.has("source_url")) {
                            metaObj.put("source_url", bObj.getString("source_url"))
                        }
                        if (bObj.has("cycle_id") && !metaObj.has("cycle_id")) {
                            metaObj.put("cycle_id", bObj.getString("cycle_id"))
                        }
                        val meta = if (metaObj.length() > 0) metaObj.toString() else null

                        blocksList.add(
                            HandbookBlockEntity(
                                id = blkId,
                                sectionId = secId,
                                blockType = blkType,
                                title = blkTitle,
                                content = content,
                                codeLanguage = lang,
                                diagramData = diagram,
                                metadataJson = meta,
                                orderingIndex = b
                            )
                        )
                    }
                }
            }
        }

        val savedProgress = handbookProgressDao.getAllProgress()

        odinDatabase.withTransaction {
            handbookDao.deletePartsForHandbook(hbId)

            handbookDao.upsertHandbook(handbook)
            handbookDao.upsertParts(partsList)
            handbookDao.upsertChapters(chaptersList)
            handbookDao.upsertSections(sectionsList)
            handbookDao.upsertBlocks(blocksList)

            val validSectionIds = sectionsList.map { it.id }.toSet()
            val progressToRestore = savedProgress.filter { it.sectionId in validSectionIds }
            for (prog in progressToRestore) {
                handbookProgressDao.upsertSectionProgress(prog)
            }

            val sectionRowIds = handbookDao.getAllSectionRowIds().associate { it.id to it.rowid }
            val sectionFtsList = sectionsList.mapNotNull { sec ->
                val rowId = sectionRowIds[sec.id] ?: return@mapNotNull null
                HandbookFtsEntity(
                    rowid = rowId,
                    title = sec.title,
                    sectionNumber = sec.sectionNumber,
                    sourceDocument = sec.sourceDocument
                )
            }
            if (sectionFtsList.isNotEmpty()) {
                handbookDao.upsertHandbookFts(sectionFtsList)
            }

            val blockRowIds = handbookDao.getAllBlockRowIds().associate { it.id to it.rowid }
            val blockFtsList = blocksList.mapNotNull { blk ->
                val rowId = blockRowIds[blk.id] ?: return@mapNotNull null
                HandbookBlockFtsEntity(
                    rowid = rowId,
                    title = blk.title ?: "",
                    content = blk.content
                )
            }
            if (blockFtsList.isNotEmpty()) {
                handbookDao.upsertBlockFts(blockFtsList)
            }
        }
    }

    suspend fun seedHandbookIfNeeded() = withContext(Dispatchers.IO) {
        try {
            val handbookDir = "handbook"
            val files = context.assets.list(handbookDir) ?: return@withContext

            for (fileName in files) {
                if (!fileName.endsWith(".json") || fileName == "manifest.json") continue

                try {
                    val jsonString = loadHandbookJson(fileName) ?: continue
                    val root = JSONObject(jsonString)

                    if (!root.has("id") || !root.has("parts")) continue

                    val hbId = root.getString("id")
                    val version = root.getString("version")

                    val existing = handbookDao.getHandbookById(hbId)
                    val sectionCount = existing?.let { handbookDao.getSectionCountForHandbookOnce(it.id) } ?: 0
                    if (existing != null && existing.version == version && sectionCount > 0) {
                        continue
                    }

                    parseAndSeedHandbookJson(jsonString)
                } catch (e: Exception) {
                    Log.e("HandbookRepository", "Error seeding handbook $fileName: ${e.message}", e)
                }
            }
        } catch (e: Exception) {
            Log.e("HandbookRepository", "Error listing handbooks: ${e.message}", e)
        }
    }

    suspend fun reseedHandbookFromDisk(fileNames: List<String>) = withContext(Dispatchers.IO) {
        val targetFiles = fileNames.ifEmpty {
            context.assets.list("handbook")?.filter { it.endsWith(".json") && it != "manifest.json" } ?: emptyList()
        }
        for (fileName in targetFiles) {
            try {
                val jsonString = loadHandbookJson(fileName) ?: continue
                parseAndSeedHandbookJson(jsonString)
            } catch (e: Exception) {
                Log.e("HandbookRepository", "Error reseeding handbook $fileName: ${e.message}", e)
            }
        }
    }

    fun getAllHandbooks(): Flow<List<HandbookEntity>> = handbookDao.getAllHandbooks()

    fun getHandbookByStack(stackId: String): Flow<HandbookEntity?> = handbookDao.getHandbookByStack(stackId)

    suspend fun getHandbookById(id: String): HandbookEntity? = handbookDao.getHandbookById(id)

    fun getPartsForHandbook(handbookId: String): Flow<List<PartWithChapters>> = handbookDao.getPartsForHandbook(handbookId)

    fun getSectionWithBlocks(sectionId: String): Flow<SectionWithBlocks?> = handbookDao.getSectionWithBlocks(sectionId)

    suspend fun getSectionWithBlocksOnce(sectionId: String): SectionWithBlocks? = handbookDao.getSectionWithBlocksOnce(sectionId)

    fun getSectionCountForHandbook(handbookId: String): Flow<Int> = handbookDao.getSectionCountForHandbook(handbookId)

    fun getCompletedSectionCountForHandbook(handbookId: String): Flow<Int> = handbookDao.getCompletedSectionCountForHandbook(handbookId)

    fun getAllHandbookSectionCounts(): Flow<Map<String, Int>> =
        handbookDao.getAllHandbookSectionCounts().map { list -> list.associate { it.handbookId to it.count } }

    fun getAllHandbookCompletedSectionCounts(): Flow<Map<String, Int>> =
        handbookDao.getAllHandbookCompletedSectionCounts().map { list -> list.associate { it.handbookId to it.count } }

    fun searchSections(query: String): Flow<List<HandbookSectionEntity>> {
        val ftsQuery = buildFtsQuery(query)
        return if (ftsQuery.isBlank()) flowOf(emptyList()) else handbookDao.searchSections(ftsQuery)
    }

    fun searchBlocks(query: String): Flow<List<HandbookBlockEntity>> {
        val ftsQuery = buildFtsQuery(query)
        return if (ftsQuery.isBlank()) flowOf(emptyList()) else handbookDao.searchBlocks(ftsQuery)
    }

    private fun buildFtsQuery(query: String): String {
        val sanitizedQuery = query.trim().replace(Regex("[^a-zA-Z0-9 ]"), "")
        if (sanitizedQuery.isBlank()) return ""
        val terms = sanitizedQuery.split("\\s+".toRegex()).filter { it.isNotBlank() }
        if (terms.isEmpty()) return ""
        return terms.joinToString(" ") { "$it*" }
    }

    fun getSectionProgress(sectionId: String): Flow<HandbookSectionProgressEntity?> = handbookProgressDao.getSectionProgress(sectionId)

    fun getBookmarkedSections(): Flow<List<HandbookSectionProgressEntity>> = handbookProgressDao.getBookmarkedSections()

    fun getCompletedSections(): Flow<List<HandbookSectionProgressEntity>> = handbookProgressDao.getCompletedSections()

    fun getLastReadSection(): Flow<HandbookSectionProgressEntity?> = handbookProgressDao.getLastReadSection()

    suspend fun markSectionRead(sectionId: String) {
        val existing = handbookProgressDao.getSectionProgressOnce(sectionId)
        val now = System.currentTimeMillis()
        if (existing == null) {
            handbookProgressDao.upsertSectionProgress(HandbookSectionProgressEntity(sectionId = sectionId, lastReadTimestamp = now))
        } else {
            handbookProgressDao.upsertSectionProgress(existing.copy(lastReadTimestamp = now))
        }
    }

    suspend fun toggleCompleted(sectionId: String, completed: Boolean) {
        val existing = handbookProgressDao.getSectionProgressOnce(sectionId)
        val now = System.currentTimeMillis()
        if (existing == null) {
            handbookProgressDao.upsertSectionProgress(HandbookSectionProgressEntity(sectionId = sectionId, completed = completed, lastReadTimestamp = now))
        } else {
            handbookProgressDao.upsertSectionProgress(existing.copy(completed = completed, lastReadTimestamp = now))
        }
    }

    suspend fun toggleBookmarked(sectionId: String, bookmarked: Boolean) {
        val existing = handbookProgressDao.getSectionProgressOnce(sectionId)
        val now = System.currentTimeMillis()
        if (existing == null) {
            handbookProgressDao.upsertSectionProgress(HandbookSectionProgressEntity(sectionId = sectionId, bookmarked = bookmarked, lastReadTimestamp = now))
        } else {
            handbookProgressDao.upsertSectionProgress(existing.copy(bookmarked = bookmarked, lastReadTimestamp = now))
        }
    }

    fun getLabProgress(labId: String): Flow<HandbookLabProgressEntity?> = handbookProgressDao.getLabProgress(labId)

    suspend fun updateLabProgress(labId: String, completed: Boolean, stepsJson: String, notes: String) {
        val now = System.currentTimeMillis()
        handbookProgressDao.upsertLabProgress(
            HandbookLabProgressEntity(
                labId = labId,
                completed = completed,
                completedStepsJson = stepsJson,
                notes = notes,
                lastUpdated = now
            )
        )
    }

    suspend fun getAllSections(): List<HandbookSectionEntity> = handbookDao.getAllSections()
}
