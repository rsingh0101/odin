package com.example.odin.core.database

import androidx.room.*

@Entity(tableName = "handbooks")
data class HandbookEntity(
    @PrimaryKey val id: String,
    val stackId: String,
    val title: String,
    val subtitle: String?,
    val version: String,
    val description: String
)

@Entity(
    tableName = "handbook_parts",
    foreignKeys = [
        ForeignKey(
            entity = HandbookEntity::class,
            parentColumns = ["id"],
            childColumns = ["handbookId"],
            onDelete = ForeignKey.CASCADE
        )
    ],
    indices = [Index("handbookId")]
)
data class HandbookPartEntity(
    @PrimaryKey val id: String,
    val handbookId: String,
    val partNumber: Int,
    val title: String,
    val subtitle: String?,
    val orderingIndex: Int
)

@Entity(
    tableName = "handbook_chapters",
    foreignKeys = [
        ForeignKey(
            entity = HandbookPartEntity::class,
            parentColumns = ["id"],
            childColumns = ["partId"],
            onDelete = ForeignKey.CASCADE
        )
    ],
    indices = [Index("partId")]
)
data class HandbookChapterEntity(
    @PrimaryKey val id: String,
    val partId: String,
    val chapterNumber: String,
    val title: String,
    val orderingIndex: Int
)

@Entity(
    tableName = "handbook_sections",
    foreignKeys = [
        ForeignKey(
            entity = HandbookChapterEntity::class,
            parentColumns = ["id"],
            childColumns = ["chapterId"],
            onDelete = ForeignKey.CASCADE
        )
    ],
    indices = [Index("chapterId")]
)
data class HandbookSectionEntity(
    @PrimaryKey val id: String,
    val chapterId: String,
    val sectionNumber: String,
    val title: String,
    val sourceDocument: String,
    val sourcePage: Int,
    val orderingIndex: Int,
    val verificationNote: String? = null
)

@Entity(
    tableName = "handbook_blocks",
    foreignKeys = [
        ForeignKey(
            entity = HandbookSectionEntity::class,
            parentColumns = ["id"],
            childColumns = ["sectionId"],
            onDelete = ForeignKey.CASCADE
        )
    ],
    indices = [Index("sectionId")]
)
data class HandbookBlockEntity(
    @PrimaryKey val id: String,
    val sectionId: String,
    val blockType: String, // explanation, mechanism, architecture, diagram, comparison, code_example, trade_offs, failure_modes, troubleshooting, interview_question, production_checklist, cheat_sheet, hands_on_lab, verification_note
    val title: String?,
    val content: String,
    val codeLanguage: String? = null,
    val diagramData: String? = null,
    val metadataJson: String? = null,
    val orderingIndex: Int
)

@Entity(tableName = "handbook_fts")
@Fts4(contentEntity = HandbookSectionEntity::class)
data class HandbookFtsEntity(
    @PrimaryKey @ColumnInfo(name = "rowid") val rowid: Int,
    val title: String,
    val sectionNumber: String,
    val sourceDocument: String
)

@Entity(tableName = "handbook_block_fts")
@Fts4(contentEntity = HandbookBlockEntity::class)
data class HandbookBlockFtsEntity(
    @PrimaryKey @ColumnInfo(name = "rowid") val rowid: Int,
    val title: String,
    val content: String
)

@Entity(
    tableName = "handbook_section_progress",
    foreignKeys = [
        ForeignKey(
            entity = HandbookSectionEntity::class,
            parentColumns = ["id"],
            childColumns = ["sectionId"],
            onDelete = ForeignKey.CASCADE
        )
    ]
)
data class HandbookSectionProgressEntity(
    @PrimaryKey val sectionId: String,
    val completed: Boolean = false,
    val bookmarked: Boolean = false,
    val lastReadTimestamp: Long = 0L
)

@Entity(tableName = "handbook_lab_progress")
data class HandbookLabProgressEntity(
    @PrimaryKey val labId: String,
    val completed: Boolean = false,
    val completedStepsJson: String = "[]",
    val notes: String = "",
    val lastUpdated: Long = 0L
)

data class SectionWithBlocks(
    @Embedded val section: HandbookSectionEntity,
    @Relation(parentColumn = "id", entityColumn = "sectionId")
    val blocks: List<HandbookBlockEntity>,
    @Relation(parentColumn = "id", entityColumn = "sectionId")
    val progress: HandbookSectionProgressEntity?
)

data class ChapterWithSections(
    @Embedded val chapter: HandbookChapterEntity,
    @Relation(parentColumn = "id", entityColumn = "chapterId")
    val sections: List<HandbookSectionEntity>
)

data class PartWithChapters(
    @Embedded val part: HandbookPartEntity,
    @Relation(parentColumn = "id", entityColumn = "partId", entity = HandbookChapterEntity::class)
    val chapters: List<ChapterWithSections>
)

data class HandbookFull(
    @Embedded val handbook: HandbookEntity,
    @Relation(parentColumn = "id", entityColumn = "handbookId", entity = HandbookPartEntity::class)
    val parts: List<PartWithChapters>
)

data class SectionRowId(
    val rowid: Int,
    val id: String
)

data class BlockRowId(
    val rowid: Int,
    val id: String
)
