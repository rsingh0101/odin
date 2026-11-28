package io.github.rsingh0101.odin.core.database

import android.content.Context
import android.util.Log
import androidx.room.withTransaction
import dagger.hilt.android.qualifiers.ApplicationContext
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.map
import kotlinx.coroutines.withContext
import org.json.JSONObject
import javax.inject.Inject
import javax.inject.Singleton

@Singleton
class CurriculumRepository @Inject constructor(
    @ApplicationContext private val context: Context,
    private val odinDatabase: OdinDatabase,
    private val curriculumDao: CurriculumDao,
    private val progressDao: ProgressDao,
    private val sourcesDao: SourcesDao
) {

    suspend fun seedCurriculumIfNeeded() = withContext(Dispatchers.IO) {
        try {
            val handbookDir = "handbook"
            val files = context.assets.list(handbookDir) ?: return@withContext

            val validConcepts = mutableListOf<ConceptEntity>()
            val validStacks = mutableListOf<StackEntity>()
            val allParsedConcepts = mutableListOf<ConceptEntity>()

            // Pre-seed all existing concept IDs in DB to allow cross-pack validation across all installed content
            val allIds = curriculumDao.getAllConceptIds().toMutableSet()

            for (fileName in files) {
                if (!fileName.endsWith(".json") || fileName == "manifest.json") continue

                try {
                    val jsonString = context.assets.open("$handbookDir/$fileName").bufferedReader().use { it.readText() }
                    val root = JSONObject(jsonString)

                    if (!root.has("pack") || !root.has("concepts")) continue

                    val stackId = root.getString("pack")
                    val title = root.getString("title")
                    val version = root.getString("version")

                    val existingStack = curriculumDao.getStackById(stackId)
                    val conceptCount = curriculumDao.getConceptCountByStack(stackId)
                    if (existingStack != null && existingStack.version == version && conceptCount > 0) {
                        continue // Already up to date and has concepts
                    }

                    validStacks.add(StackEntity(id = stackId, title = title, version = version))

                    val conceptsArray = root.getJSONArray("concepts")
                    for (i in 0 until conceptsArray.length()) {
                        val cObj = conceptsArray.getJSONObject(i)

                        try {
                            val cId = cObj.getString("id")
                            val cTitle = cObj.getString("title")
                            val tier = cObj.getInt("tier")
                            if (tier !in 1..3) throw IllegalArgumentException("Tier must be 1-3")

                            val plain = cObj.getString("plain")
                            if (plain.split("\\s+".toRegex()).size > 40) throw IllegalArgumentException("Plain text > 40 words")

                            val why = cObj.getString("why")

                            val howList = mutableListOf<String>()
                            val howArr = cObj.getJSONArray("how")
                            for (h in 0 until howArr.length()) howList.add(howArr.getString(h))

                            val tryCmd = cObj.optString("try", "").takeIf { it.isNotEmpty() }

                            val gotchasList = mutableListOf<String>()
                            val gotchasArr = cObj.optJSONArray("gotchas")
                            if (gotchasArr != null) {
                                for (g in 0 until gotchasArr.length()) gotchasList.add(gotchasArr.getString(g))
                            }

                            val relatedList = mutableListOf<String>()
                            val relatedArr = cObj.optJSONArray("related")
                            if (relatedArr != null) {
                                for (r in 0 until relatedArr.length()) relatedList.add(relatedArr.getString(r))
                            }

                            val checkObj = cObj.getJSONObject("check")
                            val checkQ = checkObj.getString("q")
                            val checkA = checkObj.getString("a")

                            val volatile = cObj.optBoolean("volatile", false)

                            if (!allIds.add(cId)) throw IllegalArgumentException("Duplicate ID: $cId")

                            val concept = ConceptEntity(
                                id = cId, stackId = stackId, title = cTitle, tier = tier, plain = plain,
                                why = why, how = howList, tryCmd = tryCmd, gotchas = gotchasList,
                                related = relatedList, checkQ = checkQ, checkA = checkA, volatile = volatile
                            )
                            allParsedConcepts.add(concept)
                        } catch (e: Exception) {
                            Log.e("CurriculumRepo", "Skipping bad concept in $fileName: ${e.message}")
                        }
                    }
                } catch (e: Exception) {
                    Log.e("CurriculumRepo", "Error loading pack $fileName: ${e.message}")
                }
            }

            // Cross-pack validation for `related`
            for (concept in allParsedConcepts) {
                val allRelatedValid = concept.related.all { it in allIds }
                if (!allRelatedValid) {
                    Log.e("CurriculumRepo", "Skipping concept ${concept.id} due to invalid related IDs.")
                    continue
                }

                validConcepts.add(concept)
            }

            if (validStacks.isNotEmpty() || validConcepts.isNotEmpty()) {
                odinDatabase.withTransaction {
                    if (validStacks.isNotEmpty()) {
                        curriculumDao.upsertStacks(validStacks)
                    }
                    if (validConcepts.isNotEmpty()) {
                        curriculumDao.upsertConcepts(validConcepts)
                    }

                    // Map concepts to FTS table using actual DB rowids
                    val conceptRowIds = curriculumDao.getAllConceptRowIds().associate { it.id to it.rowid }
                    val validFts = validConcepts.mapNotNull { concept ->
                        val ftsRowId = conceptRowIds[concept.id] ?: return@mapNotNull null
                        ConceptFtsEntity(
                            rowid = ftsRowId,
                            title = concept.title,
                            plain = concept.plain,
                            why = concept.why,
                            how = concept.how.joinToString(" "),
                            gotchas = concept.gotchas.joinToString(" ")
                        )
                    }

                    if (validFts.isNotEmpty()) {
                        curriculumDao.upsertFts(validFts)
                    }
                }
            }

            // Populate Manifest Sources
            try {
                val manifestJson = context.assets.open("handbook/manifest.json").bufferedReader().use { it.readText() }
                val mRoot = JSONObject(manifestJson)
                val stacksObj = mRoot.optJSONObject("stacks")
                if (stacksObj != null) {
                    val keys = stacksObj.keys()
                    while (keys.hasNext()) {
                        val stackId = keys.next()
                        val stackConfig = stacksObj.getJSONObject(stackId)
                        val releaseSources = stackConfig.optJSONArray("releaseSources")
                        if (releaseSources != null) {
                            for (i in 0 until releaseSources.length()) {
                                val sObj = releaseSources.getJSONObject(i)
                                val url = sObj.getString("url")
                                sourcesDao.upsertSource(SourceEntity(url = url, stackId = stackId))
                            }
                        }
                    }
                }
            } catch (e: Exception) {
                Log.e("CurriculumRepo", "Error parsing manifest: ${e.message}")
            }

        } catch (e: Exception) {
            e.printStackTrace()
        }
    }

    fun getAllStacks(): Flow<List<StackEntity>> = curriculumDao.getAllStacks()

    fun getConceptCounts(): Flow<Map<String, Int>> =
        curriculumDao.getConceptCountsGrouped().map { list -> list.associate { it.stackId to it.count } }

    fun getConceptsWithProgressByStack(stackId: String): Flow<List<ConceptWithProgress>> =
        curriculumDao.getConceptsWithProgressByStack(stackId)

    fun searchConcepts(query: String): Flow<List<ConceptWithProgress>> {
        val ftsQuery = buildFtsQuery(query)
        return if (ftsQuery.isBlank()) {
            kotlinx.coroutines.flow.flowOf(emptyList())
        } else {
            curriculumDao.searchConceptsWithProgress(ftsQuery)
        }
    }

    suspend fun getTopConceptsForQuery(query: String): List<ConceptEntity> {
        val ftsQuery = buildFtsQuery(query)
        if (ftsQuery.isBlank()) return emptyList()
        return curriculumDao.searchConcepts(ftsQuery, 5)
    }

    private fun buildFtsQuery(query: String): String {
        val sanitizedQuery = query.trim().replace(Regex("[^a-zA-Z0-9 ]"), "")
        if (sanitizedQuery.isBlank()) return ""
        val terms = sanitizedQuery.split("\\s+".toRegex()).filter { it.isNotBlank() }
        if (terms.isEmpty()) return ""
        return terms.joinToString(" ") { "$it*" }
    }

    fun getConceptWithProgress(conceptId: String): Flow<ConceptWithProgress?> =
        curriculumDao.getConceptWithProgress(conceptId)

    suspend fun recordAccess(conceptId: String) {
        val existing = progressDao.getProgressOnce(conceptId)
        if (existing == null) {
            progressDao.upsertProgress(ConceptProgressEntity(conceptId = conceptId, lastViewed = System.currentTimeMillis()))
        } else {
            progressDao.upsertProgress(existing.copy(lastViewed = System.currentTimeMillis()))
        }
    }

    suspend fun toggleKnown(conceptId: String, known: Boolean) {
        val existing = progressDao.getProgressOnce(conceptId)
        if (existing == null) {
            progressDao.upsertProgress(ConceptProgressEntity(conceptId = conceptId, known = known))
        } else {
            progressDao.upsertProgress(existing.copy(known = known))
        }
    }

    suspend fun toggleReviewLater(conceptId: String, reviewLater: Boolean) {
        val existing = progressDao.getProgressOnce(conceptId)
        if (existing == null) {
            progressDao.upsertProgress(ConceptProgressEntity(conceptId = conceptId, reviewLater = reviewLater))
        } else {
            progressDao.upsertProgress(existing.copy(reviewLater = reviewLater))
        }
    }
}
