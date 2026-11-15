package com.example.odin.core.database

import androidx.room.*
import kotlinx.coroutines.flow.Flow

@Dao
interface CurriculumDao {
    @Query("SELECT * FROM stacks ORDER BY id ASC")
    fun getAllStacks(): Flow<List<StackEntity>>

    @Query("SELECT * FROM stacks WHERE id = :id LIMIT 1")
    suspend fun getStackById(id: String): StackEntity?

    @Query("SELECT COUNT(*) FROM stacks")
    suspend fun getStackCount(): Int

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun insertStacks(stacks: List<StackEntity>)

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
    @Query("SELECT concepts.* FROM concepts JOIN concepts_fts ON concepts.id = concepts_fts.rowid WHERE concepts_fts MATCH :query ORDER BY concepts.tier ASC, concepts.title ASC")
    fun searchConceptsWithProgress(query: String): Flow<List<ConceptWithProgress>>

    @Transaction
    @Query("SELECT concepts.* FROM concepts JOIN concepts_fts ON concepts.id = concepts_fts.rowid WHERE concepts_fts MATCH :query LIMIT :limit")
    suspend fun searchConcepts(query: String, limit: Int = 5): List<ConceptEntity>

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun insertConcepts(concepts: List<ConceptEntity>)

    @Query("SELECT rowid FROM concepts WHERE id = :id")
    suspend fun getConceptRowId(id: String): Int?
}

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