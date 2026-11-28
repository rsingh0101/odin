package io.github.rsingh0101.odin.core.database

import androidx.room.*
import kotlinx.coroutines.flow.Flow

@Dao
interface HandbookDao {
    @Query("SELECT * FROM handbooks ORDER BY id ASC")
    fun getAllHandbooks(): Flow<List<HandbookEntity>>

    @Query("SELECT * FROM handbooks WHERE stackId = :stackId LIMIT 1")
    fun getHandbookByStack(stackId: String): Flow<HandbookEntity?>

    @Query("SELECT * FROM handbooks WHERE id = :id LIMIT 1")
    suspend fun getHandbookById(id: String): HandbookEntity?

    @Query("SELECT COUNT(*) FROM handbooks WHERE id = :id")
    suspend fun getHandbookCount(id: String): Int

    @Query("DELETE FROM handbook_parts WHERE handbookId = :handbookId")
    suspend fun deletePartsForHandbook(handbookId: String)

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun upsertHandbook(handbook: HandbookEntity)

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun upsertParts(parts: List<HandbookPartEntity>)

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun upsertChapters(chapters: List<HandbookChapterEntity>)

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun upsertSections(sections: List<HandbookSectionEntity>)

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun upsertBlocks(blocks: List<HandbookBlockEntity>)

    @Insert(onConflict = OnConflictStrategy.IGNORE)
    suspend fun insertHandbookFts(fts: List<HandbookFtsEntity>): List<Long>

    @Update
    suspend fun updateHandbookFts(fts: List<HandbookFtsEntity>)

    @Transaction
    suspend fun upsertHandbookFts(fts: List<HandbookFtsEntity>) {
        val results = insertHandbookFts(fts)
        val toUpdate = mutableListOf<HandbookFtsEntity>()
        for (i in results.indices) {
            if (results[i] == -1L) {
                toUpdate.add(fts[i])
            }
        }
        if (toUpdate.isNotEmpty()) {
            updateHandbookFts(toUpdate)
        }
    }

    @Insert(onConflict = OnConflictStrategy.IGNORE)
    suspend fun insertBlockFts(fts: List<HandbookBlockFtsEntity>): List<Long>

    @Update
    suspend fun updateBlockFts(fts: List<HandbookBlockFtsEntity>)

    @Transaction
    suspend fun upsertBlockFts(fts: List<HandbookBlockFtsEntity>) {
        val results = insertBlockFts(fts)
        val toUpdate = mutableListOf<HandbookBlockFtsEntity>()
        for (i in results.indices) {
            if (results[i] == -1L) {
                toUpdate.add(fts[i])
            }
        }
        if (toUpdate.isNotEmpty()) {
            updateBlockFts(toUpdate)
        }
    }

    @Query("SELECT rowid, id FROM handbook_sections")
    suspend fun getAllSectionRowIds(): List<SectionRowId>

    @Query("SELECT rowid, id FROM handbook_blocks")
    suspend fun getAllBlockRowIds(): List<BlockRowId>

    @Transaction
    @Query("SELECT * FROM handbook_parts WHERE handbookId = :handbookId ORDER BY orderingIndex ASC")
    fun getPartsForHandbook(handbookId: String): Flow<List<PartWithChapters>>

    @Transaction
    @Query("SELECT * FROM handbook_chapters WHERE partId = :partId ORDER BY orderingIndex ASC")
    fun getChaptersForPart(partId: String): Flow<List<ChapterWithSections>>

    @Transaction
    @Query("SELECT * FROM handbook_sections WHERE chapterId = :chapterId ORDER BY orderingIndex ASC")
    fun getSectionsForChapter(chapterId: String): Flow<List<HandbookSectionEntity>>

    @Transaction
    @Query("SELECT * FROM handbook_sections WHERE id = :sectionId LIMIT 1")
    fun getSectionWithBlocks(sectionId: String): Flow<SectionWithBlocks?>

    @Transaction
    @Query("SELECT * FROM handbook_sections WHERE id = :sectionId LIMIT 1")
    suspend fun getSectionWithBlocksOnce(sectionId: String): SectionWithBlocks?

    @Query("SELECT * FROM handbook_blocks WHERE sectionId = :sectionId ORDER BY orderingIndex ASC")
    fun getBlocksForSection(sectionId: String): Flow<List<HandbookBlockEntity>>

    @Query("SELECT * FROM handbook_blocks WHERE blockType = :blockType ORDER BY orderingIndex ASC")
    fun getBlocksByType(blockType: String): Flow<List<HandbookBlockEntity>>

    @Transaction
    @Query("SELECT handbook_sections.* FROM handbook_sections JOIN handbook_fts ON handbook_sections.rowid = handbook_fts.rowid WHERE handbook_fts MATCH :query ORDER BY handbook_sections.orderingIndex ASC")
    fun searchSections(query: String): Flow<List<HandbookSectionEntity>>

    @Transaction
    @Query("SELECT handbook_blocks.* FROM handbook_blocks JOIN handbook_block_fts ON handbook_blocks.rowid = handbook_block_fts.rowid WHERE handbook_block_fts MATCH :query LIMIT 20")
    fun searchBlocks(query: String): Flow<List<HandbookBlockEntity>>

    @Query("SELECT * FROM handbook_sections ORDER BY orderingIndex ASC")
    suspend fun getAllSections(): List<HandbookSectionEntity>

    @Query("""
        SELECT COUNT(*) FROM handbook_sections 
        JOIN handbook_chapters ON handbook_sections.chapterId = handbook_chapters.id 
        JOIN handbook_parts ON handbook_chapters.partId = handbook_parts.id 
        WHERE handbook_parts.handbookId = :handbookId
    """)
    fun getSectionCountForHandbook(handbookId: String): Flow<Int>

    @Query("""
        SELECT COUNT(*) FROM handbook_sections 
        JOIN handbook_chapters ON handbook_sections.chapterId = handbook_chapters.id 
        JOIN handbook_parts ON handbook_chapters.partId = handbook_parts.id 
        WHERE handbook_parts.handbookId = :handbookId
    """)
    suspend fun getSectionCountForHandbookOnce(handbookId: String): Int

    @Query("""
        SELECT COUNT(*) FROM handbook_section_progress 
        JOIN handbook_sections ON handbook_section_progress.sectionId = handbook_sections.id 
        JOIN handbook_chapters ON handbook_sections.chapterId = handbook_chapters.id 
        JOIN handbook_parts ON handbook_chapters.partId = handbook_parts.id 
        WHERE handbook_parts.handbookId = :handbookId AND handbook_section_progress.completed = 1
    """)
    fun getCompletedSectionCountForHandbook(handbookId: String): Flow<Int>

    @Query("""
        SELECT handbook_parts.handbookId as handbookId, COUNT(handbook_sections.id) as count 
        FROM handbook_sections 
        JOIN handbook_chapters ON handbook_sections.chapterId = handbook_chapters.id 
        JOIN handbook_parts ON handbook_chapters.partId = handbook_parts.id 
        GROUP BY handbook_parts.handbookId
    """)
    fun getAllHandbookSectionCounts(): Flow<List<HandbookSectionCount>>

    @Query("""
        SELECT handbook_parts.handbookId as handbookId, COUNT(handbook_sections.id) as count 
        FROM handbook_section_progress 
        JOIN handbook_sections ON handbook_section_progress.sectionId = handbook_sections.id 
        JOIN handbook_chapters ON handbook_sections.chapterId = handbook_chapters.id 
        JOIN handbook_parts ON handbook_chapters.partId = handbook_parts.id 
        WHERE handbook_section_progress.completed = 1 
        GROUP BY handbook_parts.handbookId
    """)
    fun getAllHandbookCompletedSectionCounts(): Flow<List<HandbookSectionCount>>
}

data class HandbookSectionCount(
    val handbookId: String,
    val count: Int
)

@Dao
interface HandbookProgressDao {
    @Query("SELECT * FROM handbook_section_progress")
    suspend fun getAllProgress(): List<HandbookSectionProgressEntity>

    @Query("SELECT * FROM handbook_section_progress WHERE sectionId = :sectionId LIMIT 1")
    suspend fun getSectionProgressOnce(sectionId: String): HandbookSectionProgressEntity?

    @Query("SELECT * FROM handbook_section_progress WHERE sectionId = :sectionId LIMIT 1")
    fun getSectionProgress(sectionId: String): Flow<HandbookSectionProgressEntity?>

    @Query("SELECT * FROM handbook_section_progress WHERE bookmarked = 1")
    fun getBookmarkedSections(): Flow<List<HandbookSectionProgressEntity>>

    @Query("SELECT * FROM handbook_section_progress WHERE completed = 1")
    fun getCompletedSections(): Flow<List<HandbookSectionProgressEntity>>

    @Query("SELECT * FROM handbook_section_progress WHERE lastReadTimestamp > 0 ORDER BY lastReadTimestamp DESC LIMIT 1")
    fun getLastReadSection(): Flow<HandbookSectionProgressEntity?>

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun upsertSectionProgress(progress: HandbookSectionProgressEntity)

    @Query("SELECT * FROM handbook_lab_progress WHERE labId = :labId LIMIT 1")
    suspend fun getLabProgressOnce(labId: String): HandbookLabProgressEntity?

    @Query("SELECT * FROM handbook_lab_progress WHERE labId = :labId LIMIT 1")
    fun getLabProgress(labId: String): Flow<HandbookLabProgressEntity?>

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun upsertLabProgress(progress: HandbookLabProgressEntity)
}
