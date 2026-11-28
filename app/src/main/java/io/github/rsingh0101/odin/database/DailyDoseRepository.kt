package io.github.rsingh0101.odin.core.database

import io.github.rsingh0101.odin.model.DailyDoseLesson
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale
import java.util.Random
import java.util.TimeZone
import javax.inject.Inject
import javax.inject.Singleton

@Singleton
class DailyDoseRepository @Inject constructor(
    private val handbookRepository: HandbookRepository,
    private val dailyDoseDao: DailyDoseDao
) {
    suspend fun getTodayDailyDose(todayDateString: String = getTodayDateString()): DailyDoseLesson? = withContext(Dispatchers.IO) {
        handbookRepository.seedHandbookIfNeeded()

        val state = dailyDoseDao.getDailyDoseState()
        if (state != null && state.lastSelectionDate == todayDateString) {
            val candidate = dailyDoseDao.getRawLessonCandidateByBlockId(state.currentLessonId)
            if (candidate != null && isValidCandidate(candidate)) {
                return@withContext buildDailyDoseLesson(candidate)
            }
        }

        return@withContext selectNextLessonAndPersist(todayDateString)
    }

    suspend fun exploreNextLesson(todayDateString: String = getTodayDateString()): DailyDoseLesson? = withContext(Dispatchers.IO) {
        handbookRepository.seedHandbookIfNeeded()
        return@withContext selectNextLessonAndPersist(todayDateString)
    }

    private suspend fun selectNextLessonAndPersist(todayDateString: String): DailyDoseLesson? {
        val rawCandidates = dailyDoseDao.getAllRawLessonCandidates()
        val validCandidates = rawCandidates.filter { isValidCandidate(it) }
        if (validCandidates.isEmpty()) return null

        var cycleAttempts = 0
        while (cycleAttempts < 3) {
            cycleAttempts++
            var cycleId = dailyDoseDao.getLatestCycleId() ?: 1
            var unshown = dailyDoseDao.getUnshownQueue(cycleId)
            val existingQueueItems = dailyDoseDao.getQueueForCycle(cycleId)

            // Check if existing queue is missing any newly added handbooks/sections
            if (existingQueueItems.isNotEmpty()) {
                val existingIds = existingQueueItems.map { it.lessonId }.toSet()
                val newCandidates = validCandidates.filter { it.blockId !in existingIds }
                if (newCandidates.isNotEmpty()) {
                    val maxPos = existingQueueItems.maxOfOrNull { it.position } ?: -1
                    val newQueueItems = newCandidates.mapIndexed { idx, candidate ->
                        DailyDoseQueueEntity(
                            cycleId = cycleId,
                            lessonId = candidate.blockId,
                            handbookId = candidate.handbookId,
                            chapterId = candidate.chapterId,
                            position = maxPos + 1 + idx,
                            shown = false
                        )
                    }
                    dailyDoseDao.insertQueue(newQueueItems)
                    unshown = dailyDoseDao.getUnshownQueue(cycleId)
                }
            }

            // If unshown queue is empty, start a new shuffled cycle
            if (unshown.isEmpty()) {
                if (existingQueueItems.isNotEmpty()) {
                    cycleId += 1
                }
                val shuffled = smartShuffleCandidates(validCandidates)
                val queueItems = shuffled.mapIndexed { index, candidate ->
                    DailyDoseQueueEntity(
                        cycleId = cycleId,
                        lessonId = candidate.blockId,
                        handbookId = candidate.handbookId,
                        chapterId = candidate.chapterId,
                        position = index,
                        shown = false
                    )
                }
                dailyDoseDao.insertQueue(queueItems)
                unshown = dailyDoseDao.getUnshownQueue(cycleId)
            }

            if (unshown.isEmpty()) return null

            for (selectedQueueItem in unshown) {
                val now = System.currentTimeMillis()
                dailyDoseDao.markQueueItemShown(selectedQueueItem.id, now)

                val candidate = dailyDoseDao.getRawLessonCandidateByBlockId(selectedQueueItem.lessonId)
                if (candidate != null && isValidCandidate(candidate)) {
                    val lesson = buildDailyDoseLesson(candidate)
                    dailyDoseDao.upsertDailyDoseState(
                        DailyDoseStateEntity(
                            id = 1,
                            currentLessonId = lesson.id,
                            lastSelectionDate = todayDateString,
                            cycleId = cycleId,
                            updatedAt = now
                        )
                    )
                    return lesson
                }
            }
        }

        return null
    }

    suspend fun buildDailyDoseLesson(candidate: RawLessonCandidate): DailyDoseLesson {
        val title = if (!candidate.blockTitle.isNullOrBlank()) {
            candidate.blockTitle
        } else {
            candidate.sectionTitle
        }

        val explanation = candidate.blockContent.trim()
        val takeaway = extractTakeaway(candidate)

        var snippet: String? = null
        var lang: String? = null

        if (candidate.blockType == "code_example" || !candidate.codeLanguage.isNullOrBlank()) {
            snippet = candidate.blockContent
            lang = candidate.codeLanguage ?: "bash"
        } else {
            val codeBlock = dailyDoseDao.getCodeBlockForSection(candidate.sectionId)
            if (codeBlock != null) {
                snippet = codeBlock.content
                lang = codeBlock.codeLanguage ?: "bash"
            }
        }

        val partTitle = when {
            candidate.partTitle.isBlank() -> "Part ${candidate.partNumber}"
            candidate.partTitle.startsWith("Part") -> candidate.partTitle
            else -> "Part ${candidate.partNumber}: ${candidate.partTitle}"
        }

        val chapterTitle = when {
            candidate.chapterTitle.isBlank() -> candidate.chapterNumber.ifBlank { "Chapter" }
            candidate.chapterTitle.startsWith("Chapter") || candidate.chapterTitle.startsWith("Vol") || candidate.chapterTitle.startsWith("Phase") -> candidate.chapterTitle
            candidate.chapterNumber.isBlank() -> candidate.chapterTitle
            else -> "${candidate.chapterNumber}: ${candidate.chapterTitle}"
        }

        val sectionTitle = when {
            candidate.sectionTitle.isBlank() -> candidate.sectionNumber.ifBlank { "Section" }
            candidate.sectionTitle.startsWith("Section") -> candidate.sectionTitle
            candidate.sectionNumber.isBlank() -> candidate.sectionTitle
            else -> "Section ${candidate.sectionNumber}: ${candidate.sectionTitle}"
        }

        return DailyDoseLesson(
            id = candidate.blockId,
            handbookId = candidate.handbookId,
            handbookTitle = candidate.handbookTitle,
            stackId = candidate.stackId,
            partId = candidate.partId,
            partTitle = partTitle,
            chapterId = candidate.chapterId,
            chapterTitle = chapterTitle,
            sectionId = candidate.sectionId,
            sectionTitle = sectionTitle,
            blockId = candidate.blockId,
            blockType = candidate.blockType,
            title = title,
            explanation = explanation,
            takeaway = takeaway,
            codeSnippet = snippet,
            codeLanguage = lang
        )
    }

    fun isValidCandidate(candidate: RawLessonCandidate): Boolean {
        val content = candidate.blockContent.trim()
        if (content.length < 15) return false
        val lower = content.lowercase()
        if (lower.contains("todo") || lower.contains("tbd") || lower.contains("placeholder") || lower.contains("lorem ipsum")) return false
        if (candidate.sectionTitle.isBlank() || candidate.handbookTitle.isBlank()) return false
        return true
    }

    fun extractTakeaway(candidate: RawLessonCandidate): String {
        val content = candidate.blockContent.trim()
        if (content.isBlank()) return ""
        val sentences = content.split(Regex("(?<=[.!?])\\s+")).filter { it.isNotBlank() }
        return when {
            sentences.size >= 2 -> "${sentences[0]} ${sentences[1]}"
            sentences.isNotEmpty() -> sentences[0]
            else -> content
        }
    }

    fun smartShuffleCandidates(candidates: List<RawLessonCandidate>, random: Random = Random()): List<RawLessonCandidate> {
        if (candidates.size <= 1) return candidates
        val list = candidates.toMutableList()
        list.shuffle(random)

        for (i in 1 until list.size) {
            val prev = list[i - 1]
            val curr = list[i]
            if (curr.handbookId == prev.handbookId || curr.chapterId == prev.chapterId) {
                val swapIndex = (i + 1 until list.size).firstOrNull { j ->
                    list[j].handbookId != prev.handbookId && list[j].chapterId != prev.chapterId
                }
                if (swapIndex != null) {
                    val tmp = list[i]
                    list[i] = list[swapIndex]
                    list[swapIndex] = tmp
                }
            }
        }
        return list
    }

    fun getTodayDateString(timeZone: TimeZone = TimeZone.getDefault(), date: Date = Date()): String {
        val sdf = SimpleDateFormat("yyyy-MM-dd", Locale.US)
        sdf.timeZone = timeZone
        return sdf.format(date)
    }
}
