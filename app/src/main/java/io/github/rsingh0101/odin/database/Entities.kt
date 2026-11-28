package io.github.rsingh0101.odin.core.database

import androidx.room.*

@Entity(tableName = "stacks")
data class StackEntity(
    @PrimaryKey val id: String,
    val title: String,
    val version: String
)

@Entity(
    tableName = "concepts",
    foreignKeys = [ForeignKey(entity = StackEntity::class, parentColumns = ["id"], childColumns = ["stackId"], onDelete = ForeignKey.CASCADE)],
    indices = [Index("stackId")]
)
data class ConceptEntity(
    @PrimaryKey val id: String,
    val stackId: String,
    val title: String,
    val tier: Int, // 1 core / 2 useful / 3 advanced
    val plain: String,
    val why: String,
    val how: List<String>,
    val tryCmd: String?,
    val gotchas: List<String>,
    val related: List<String>,
    val checkQ: String,
    val checkA: String,
    val volatile: Boolean
)

@Entity(tableName = "concepts_fts")
@Fts4(contentEntity = ConceptEntity::class)
data class ConceptFtsEntity(
    @PrimaryKey @ColumnInfo(name = "rowid") val rowid: Int,
    val title: String,
    val plain: String,
    val why: String,
    val how: String,
    val gotchas: String
)

@Entity(
    tableName = "concept_progress",
    foreignKeys = [ForeignKey(entity = ConceptEntity::class, parentColumns = ["id"], childColumns = ["conceptId"], onDelete = ForeignKey.CASCADE)]
)
data class ConceptProgressEntity(
    @PrimaryKey val conceptId: String,
    val known: Boolean = false,
    val reviewLater: Boolean = false,
    val lastViewed: Long = 0L
)

@Entity(tableName = "update_items")
data class UpdateItemEntity(
    @PrimaryKey(autoGenerate = true) val id: Int = 0,
    val relatedConceptId: String?,
    val stackId: String,
    val title: String,
    val summary: String,
    val sourceUrl: String,
    val quote: String,
    val status: String = "new", // new, accepted, dismissed
    val fetchedAt: Long
)

@Entity(tableName = "draft_concepts")
data class DraftConceptEntity(
    @PrimaryKey(autoGenerate = true) val id: Int = 0,
    val stackId: String,
    val title: String,
    val plain: String,
    val isReviewed: Boolean = false
)

@Entity(tableName = "sources")
data class SourceEntity(
    @PrimaryKey val url: String,
    val stackId: String,
    val eTag: String? = null,
    val lastModified: String? = null
)

data class ConceptWithProgress(
    @Embedded val concept: ConceptEntity,
    @Relation(parentColumn = "id", entityColumn = "conceptId")
    val progress: ConceptProgressEntity?
)