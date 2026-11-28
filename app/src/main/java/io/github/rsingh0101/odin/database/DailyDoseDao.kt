package io.github.rsingh0101.odin.core.database

import androidx.room.*

data class RawLessonCandidate(
    val blockId: String,
    val blockType: String,
    val blockTitle: String?,
    val blockContent: String,
    val codeLanguage: String?,
    val sectionId: String,
    val sectionNumber: String,
    val sectionTitle: String,
    val chapterId: String,
    val chapterNumber: String,
    val chapterTitle: String,
    val partId: String,
    val partNumber: Int,
    val partTitle: String,
    val handbookId: String,
    val stackId: String,
    val handbookTitle: String
)

@Dao
interface DailyDoseDao {

    @Query("""
        SELECT 
            b.id AS blockId,
            b.blockType AS blockType,
            b.title AS blockTitle,
            b.content AS blockContent,
            b.codeLanguage AS codeLanguage,
            s.id AS sectionId,
            COALESCE(s.sectionNumber, '') AS sectionNumber,
            COALESCE(s.title, '') AS sectionTitle,
            c.id AS chapterId,
            COALESCE(c.chapterNumber, '') AS chapterNumber,
            COALESCE(c.title, '') AS chapterTitle,
            p.id AS partId,
            COALESCE(p.partNumber, 1) AS partNumber,
            COALESCE(p.title, '') AS partTitle,
            h.id AS handbookId,
            COALESCE(h.stackId, '') AS stackId,
            COALESCE(h.title, '') AS handbookTitle
        FROM handbook_blocks b
        JOIN handbook_sections s ON b.sectionId = s.id
        JOIN handbook_chapters c ON s.chapterId = c.id
        JOIN handbook_parts p ON c.partId = p.id
        JOIN handbooks h ON p.handbookId = h.id
        WHERE b.blockType IN ('explanation', 'mechanism', 'code_example', 'architecture', 'comparison', 'troubleshooting', 'production_checklist')
        ORDER BY p.orderingIndex ASC, c.orderingIndex ASC, s.orderingIndex ASC, b.orderingIndex ASC
    """)
    suspend fun getAllRawLessonCandidates(): List<RawLessonCandidate>

    @Query("""
        SELECT 
            b.id AS blockId,
            b.blockType AS blockType,
            b.title AS blockTitle,
            b.content AS blockContent,
            b.codeLanguage AS codeLanguage,
            s.id AS sectionId,
            COALESCE(s.sectionNumber, '') AS sectionNumber,
            COALESCE(s.title, '') AS sectionTitle,
            c.id AS chapterId,
            COALESCE(c.chapterNumber, '') AS chapterNumber,
            COALESCE(c.title, '') AS chapterTitle,
            p.id AS partId,
            COALESCE(p.partNumber, 1) AS partNumber,
            COALESCE(p.title, '') AS partTitle,
            h.id AS handbookId,
            COALESCE(h.stackId, '') AS stackId,
            COALESCE(h.title, '') AS handbookTitle
        FROM handbook_blocks b
        JOIN handbook_sections s ON b.sectionId = s.id
        JOIN handbook_chapters c ON s.chapterId = c.id
        JOIN handbook_parts p ON c.partId = p.id
        JOIN handbooks h ON p.handbookId = h.id
        WHERE b.id = :blockId
        LIMIT 1
    """)
    suspend fun getRawLessonCandidateByBlockId(blockId: String): RawLessonCandidate?

    @Query("""
        SELECT * FROM handbook_blocks 
        WHERE sectionId = :sectionId AND (blockType = 'code_example' OR codeLanguage IS NOT NULL) 
        ORDER BY orderingIndex ASC LIMIT 1
    """)
    suspend fun getCodeBlockForSection(sectionId: String): HandbookBlockEntity?

    @Query("SELECT * FROM daily_dose_state WHERE id = 1 LIMIT 1")
    suspend fun getDailyDoseState(): DailyDoseStateEntity?

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun upsertDailyDoseState(state: DailyDoseStateEntity)

    @Query("SELECT * FROM daily_dose_queue WHERE cycleId = :cycleId AND shown = 0 ORDER BY position ASC")
    suspend fun getUnshownQueue(cycleId: Int): List<DailyDoseQueueEntity>

    @Query("SELECT * FROM daily_dose_queue WHERE cycleId = :cycleId ORDER BY position ASC")
    suspend fun getQueueForCycle(cycleId: Int): List<DailyDoseQueueEntity>

    @Query("SELECT MAX(cycleId) FROM daily_dose_queue")
    suspend fun getLatestCycleId(): Int?

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun insertQueue(items: List<DailyDoseQueueEntity>)

    @Query("UPDATE daily_dose_queue SET shown = 1, shownTimestamp = :timestamp WHERE id = :id")
    suspend fun markQueueItemShown(id: Long, timestamp: Long)

    @Query("UPDATE daily_dose_queue SET shown = 1, shownTimestamp = :timestamp WHERE cycleId = :cycleId AND lessonId = :lessonId")
    suspend fun markQueueItemShownByLessonId(cycleId: Int, lessonId: String, timestamp: Long)

    @Query("DELETE FROM daily_dose_queue WHERE cycleId = :cycleId")
    suspend fun clearQueueForCycle(cycleId: Int)

    @Query("DELETE FROM daily_dose_queue")
    suspend fun clearAllQueue()
}
