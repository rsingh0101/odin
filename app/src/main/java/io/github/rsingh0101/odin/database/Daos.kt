package io.github.rsingh0101.odin.core.database

import androidx.room.*
import kotlinx.coroutines.flow.Flow

@Dao
interface CurriculumDao {
    @Query("SELECT * FROM stacks ORDER BY id ASC")
    fun getAllStacks(): Flow<List<StackEntity>>

    @Query("SELECT stackId, COUNT(*) as count FROM concepts GROUP BY stackId")
    fun getConceptCountsGrouped(): Flow<List<StackConceptCount>>

    @Query("SELECT * FROM stacks WHERE id = :id LIMIT 1")
    suspend fun getStackById(id: String): StackEntity?

    @Query("SELECT COUNT(*) FROM stacks")
    suspend fun getStackCount(): Int

    @Insert(onConflict = OnConflictStrategy.IGNORE)
    suspend fun insertStacks(stacks: List<StackEntity>): List<Long>

    @Update
    suspend fun updateStacks(stacks: List<StackEntity>)

    @Transaction
    suspend fun upsertStacks(stacks: List<StackEntity>) {
        val results = insertStacks(stacks)
        val toUpdate = mutableListOf<StackEntity>()
        for (i in results.indices) {
            if (results[i] == -1L) {
                toUpdate.add(stacks[i])
            }
        }
        if (toUpdate.isNotEmpty()) {
            updateStacks(toUpdate)
        }
    }

    @Query("SELECT * FROM concepts WHERE stackId = :stackId ORDER BY tier ASC, title ASC")
    fun getConceptsByStack(stackId: String): Flow<List<ConceptEntity>>

    @Query("SELECT COUNT(*) FROM concepts WHERE stackId = :stackId")
    suspend fun getConceptCountByStack(stackId: String): Int

    @Query("SELECT * FROM concepts WHERE id = :id LIMIT 1")
    suspend fun getConceptByIdOnce(id: String): ConceptEntity?

    @Transaction
    @Query("SELECT concepts.* FROM concepts WHERE stackId = :stackId ORDER BY tier ASC, title ASC")
    fun getConceptsWithProgressByStack(stackId: String): Flow<List<ConceptWithProgress>>

    @Transaction
    @Query("SELECT concepts.* FROM concepts WHERE id = :conceptId LIMIT 1")
    fun getConceptWithProgress(conceptId: String): Flow<ConceptWithProgress?>

    @Transaction
    @Query("SELECT concepts.* FROM concepts JOIN concepts_fts ON concepts.rowid = concepts_fts.rowid WHERE concepts_fts MATCH :query ORDER BY concepts.tier ASC, concepts.title ASC")
    fun searchConceptsWithProgress(query: String): Flow<List<ConceptWithProgress>>

    @Transaction
    @Query("SELECT concepts.* FROM concepts JOIN concepts_fts ON concepts.rowid = concepts_fts.rowid WHERE concepts_fts MATCH :query LIMIT :limit")
    suspend fun searchConcepts(query: String, limit: Int = 5): List<ConceptEntity>

    @Insert(onConflict = OnConflictStrategy.IGNORE)
    suspend fun insertConcepts(concepts: List<ConceptEntity>): List<Long>

    @Update
    suspend fun updateConcepts(concepts: List<ConceptEntity>)

    @Transaction
    suspend fun upsertConcepts(concepts: List<ConceptEntity>) {
        val results = insertConcepts(concepts)
        val toUpdate = mutableListOf<ConceptEntity>()
        for (i in results.indices) {
            if (results[i] == -1L) {
                toUpdate.add(concepts[i])
            }
        }
        if (toUpdate.isNotEmpty()) {
            updateConcepts(toUpdate)
        }
    }

    @Insert(onConflict = OnConflictStrategy.IGNORE)
    suspend fun insertFts(fts: List<ConceptFtsEntity>): List<Long>

    @Update
    suspend fun updateFts(fts: List<ConceptFtsEntity>)

    @Transaction
    suspend fun upsertFts(fts: List<ConceptFtsEntity>) {
        val results = insertFts(fts)
        val toUpdate = mutableListOf<ConceptFtsEntity>()
        for (i in results.indices) {
            if (results[i] == -1L) {
                toUpdate.add(fts[i])
            }
        }
        if (toUpdate.isNotEmpty()) {
            updateFts(toUpdate)
        }
    }

    @Query("SELECT rowid, id FROM concepts")
    suspend fun getAllConceptRowIds(): List<ConceptRowId>

    @Query("SELECT id FROM concepts")
    suspend fun getAllConceptIds(): List<String>

    @Query("SELECT rowid FROM concepts WHERE id = :id")
    suspend fun getConceptRowId(id: String): Int?
}

data class ConceptRowId(
    val rowid: Int,
    val id: String
)

data class StackConceptCount(
    val stackId: String,
    val count: Int
)

@Dao
interface ProgressDao {
    @Query("SELECT * FROM concept_progress WHERE conceptId = :conceptId")
    suspend fun getProgressOnce(conceptId: String): ConceptProgressEntity?

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun upsertProgress(progress: ConceptProgressEntity)

    @Insert(onConflict = OnConflictStrategy.IGNORE)
    suspend fun insertProgressIfMissing(progress: ConceptProgressEntity)
}

@Dao
interface UpdatesDao {
    @Query("SELECT * FROM update_items ORDER BY fetchedAt DESC")
    fun getAllUpdates(): Flow<List<UpdateItemEntity>>

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun insertUpdate(update: UpdateItemEntity)

    @Query("UPDATE update_items SET status = :status WHERE id = :id")
    suspend fun setUpdateStatus(id: Int, status: String)

    @Query("SELECT * FROM draft_concepts ORDER BY id DESC")
    fun getAllDrafts(): Flow<List<DraftConceptEntity>>

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun insertDraft(draft: DraftConceptEntity)

    @Query("UPDATE draft_concepts SET isReviewed = 1 WHERE id = :id")
    suspend fun markDraftReviewed(id: Int)
}

@Dao
interface SourcesDao {
    @Query("SELECT * FROM sources")
    suspend fun getAllSources(): List<SourceEntity>

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun upsertSource(source: SourceEntity)
}