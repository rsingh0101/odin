package io.github.rsingh0101.odin.core.database

import androidx.room.Database
import androidx.room.RoomDatabase
import androidx.room.TypeConverters
import androidx.room.migration.Migration
import androidx.sqlite.db.SupportSQLiteDatabase

@Database(
    entities = [
        StackEntity::class,
        ConceptEntity::class,
        ConceptFtsEntity::class,
        ConceptProgressEntity::class,
        UpdateItemEntity::class,
        DraftConceptEntity::class,
        SourceEntity::class,
        ConversationEntity::class,
        MessageEntity::class,
        HandbookEntity::class,
        HandbookPartEntity::class,
        HandbookChapterEntity::class,
        HandbookSectionEntity::class,
        HandbookBlockEntity::class,
        HandbookFtsEntity::class,
        HandbookBlockFtsEntity::class,
        HandbookSectionProgressEntity::class,
        HandbookLabProgressEntity::class,
        DailyDoseStateEntity::class,
        DailyDoseQueueEntity::class
    ],
    version = 5,
    exportSchema = false
)
@TypeConverters(Converters::class)
abstract class OdinDatabase : RoomDatabase() {
    abstract fun curriculumDao(): CurriculumDao
    abstract fun progressDao(): ProgressDao
    abstract fun updatesDao(): UpdatesDao
    abstract fun sourcesDao(): SourcesDao
    abstract fun chatDao(): ChatDao
    abstract fun handbookDao(): HandbookDao
    abstract fun handbookProgressDao(): HandbookProgressDao
    abstract fun dailyDoseDao(): DailyDoseDao

    companion object {
        val MIGRATION_3_4 = object : Migration(3, 4) {
            override fun migrate(db: SupportSQLiteDatabase) {
                db.execSQL(
                    """
                    CREATE TABLE IF NOT EXISTS `daily_dose_state` (
                        `id` INTEGER NOT NULL,
                        `currentLessonId` TEXT NOT NULL,
                        `lastSelectionDate` TEXT NOT NULL,
                        `cycleId` INTEGER NOT NULL,
                        `updatedAt` INTEGER NOT NULL,
                        PRIMARY KEY(`id`)
                    )
                    """.trimIndent()
                )
                db.execSQL(
                    """
                    CREATE TABLE IF NOT EXISTS `daily_dose_queue` (
                        `id` INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL,
                        `cycleId` INTEGER NOT NULL,
                        `lessonId` TEXT NOT NULL,
                        `handbookId` TEXT NOT NULL,
                        `chapterId` TEXT NOT NULL,
                        `position` INTEGER NOT NULL,
                        `shown` INTEGER NOT NULL DEFAULT 0,
                        `shownTimestamp` INTEGER
                    )
                    """.trimIndent()
                )
                db.execSQL("CREATE INDEX IF NOT EXISTS `index_daily_dose_queue_cycleId` ON `daily_dose_queue` (`cycleId`)")
                db.execSQL("CREATE INDEX IF NOT EXISTS `index_daily_dose_queue_lessonId` ON `daily_dose_queue` (`lessonId`)")
                db.execSQL("CREATE INDEX IF NOT EXISTS `index_daily_dose_queue_shown` ON `daily_dose_queue` (`shown`)")
            }
        }
        val MIGRATION_2_3 = object : Migration(2, 3) {
            override fun migrate(db: SupportSQLiteDatabase) {
                db.execSQL(
                    """
                    CREATE TABLE IF NOT EXISTS `handbooks` (
                        `id` TEXT NOT NULL,
                        `stackId` TEXT NOT NULL,
                        `title` TEXT NOT NULL,
                        `subtitle` TEXT,
                        `version` TEXT NOT NULL,
                        `description` TEXT NOT NULL,
                        PRIMARY KEY(`id`)
                    )
                    """.trimIndent()
                )
                db.execSQL(
                    """
                    CREATE TABLE IF NOT EXISTS `handbook_parts` (
                        `id` TEXT NOT NULL,
                        `handbookId` TEXT NOT NULL,
                        `partNumber` INTEGER NOT NULL,
                        `title` TEXT NOT NULL,
                        `subtitle` TEXT,
                        `orderingIndex` INTEGER NOT NULL,
                        PRIMARY KEY(`id`),
                        FOREIGN KEY(`handbookId`) REFERENCES `handbooks`(`id`) ON UPDATE NO ACTION ON DELETE CASCADE
                    )
                    """.trimIndent()
                )
                db.execSQL("CREATE INDEX IF NOT EXISTS `index_handbook_parts_handbookId` ON `handbook_parts` (`handbookId`)")

                db.execSQL(
                    """
                    CREATE TABLE IF NOT EXISTS `handbook_chapters` (
                        `id` TEXT NOT NULL,
                        `partId` TEXT NOT NULL,
                        `chapterNumber` TEXT NOT NULL,
                        `title` TEXT NOT NULL,
                        `orderingIndex` INTEGER NOT NULL,
                        PRIMARY KEY(`id`),
                        FOREIGN KEY(`partId`) REFERENCES `handbook_parts`(`id`) ON UPDATE NO ACTION ON DELETE CASCADE
                    )
                    """.trimIndent()
                )
                db.execSQL("CREATE INDEX IF NOT EXISTS `index_handbook_chapters_partId` ON `handbook_chapters` (`partId`)")

                db.execSQL(
                    """
                    CREATE TABLE IF NOT EXISTS `handbook_sections` (
                        `id` TEXT NOT NULL,
                        `chapterId` TEXT NOT NULL,
                        `sectionNumber` TEXT NOT NULL,
                        `title` TEXT NOT NULL,
                        `sourceDocument` TEXT NOT NULL,
                        `sourcePage` INTEGER NOT NULL,
                        `orderingIndex` INTEGER NOT NULL,
                        `verificationNote` TEXT,
                        PRIMARY KEY(`id`),
                        FOREIGN KEY(`chapterId`) REFERENCES `handbook_chapters`(`id`) ON UPDATE NO ACTION ON DELETE CASCADE
                    )
                    """.trimIndent()
                )
                db.execSQL("CREATE INDEX IF NOT EXISTS `index_handbook_sections_chapterId` ON `handbook_sections` (`chapterId`)")

                db.execSQL(
                    """
                    CREATE TABLE IF NOT EXISTS `handbook_blocks` (
                        `id` TEXT NOT NULL,
                        `sectionId` TEXT NOT NULL,
                        `blockType` TEXT NOT NULL,
                        `title` TEXT,
                        `content` TEXT NOT NULL,
                        `codeLanguage` TEXT,
                        `diagramData` TEXT,
                        `metadataJson` TEXT,
                        `orderingIndex` INTEGER NOT NULL,
                        PRIMARY KEY(`id`),
                        FOREIGN KEY(`sectionId`) REFERENCES `handbook_sections`(`id`) ON UPDATE NO ACTION ON DELETE CASCADE
                    )
                    """.trimIndent()
                )
                db.execSQL("CREATE INDEX IF NOT EXISTS `index_handbook_blocks_sectionId` ON `handbook_blocks` (`sectionId`)")

                db.execSQL(
                    """
                    CREATE VIRTUAL TABLE IF NOT EXISTS `handbook_fts` USING FTS4(
                        content=`handbook_sections`,
                        `title`,
                        `sectionNumber`,
                        `sourceDocument`
                    )
                    """.trimIndent()
                )

                db.execSQL(
                    """
                    CREATE VIRTUAL TABLE IF NOT EXISTS `handbook_block_fts` USING FTS4(
                        content=`handbook_blocks`,
                        `title`,
                        `content`
                    )
                    """.trimIndent()
                )

                db.execSQL(
                    """
                    CREATE TABLE IF NOT EXISTS `handbook_section_progress` (
                        `sectionId` TEXT NOT NULL,
                        `completed` INTEGER NOT NULL DEFAULT 0,
                        `bookmarked` INTEGER NOT NULL DEFAULT 0,
                        `lastReadTimestamp` INTEGER NOT NULL DEFAULT 0,
                        PRIMARY KEY(`sectionId`),
                        FOREIGN KEY(`sectionId`) REFERENCES `handbook_sections`(`id`) ON UPDATE NO ACTION ON DELETE CASCADE
                    )
                    """.trimIndent()
                )

                db.execSQL(
                    """
                    CREATE TABLE IF NOT EXISTS `handbook_lab_progress` (
                        `labId` TEXT NOT NULL,
                        `completed` INTEGER NOT NULL DEFAULT 0,
                        `completedStepsJson` TEXT NOT NULL DEFAULT '[]',
                        `notes` TEXT NOT NULL DEFAULT '',
                        `lastUpdated` INTEGER NOT NULL DEFAULT 0,
                        PRIMARY KEY(`labId`)
                    )
                    """.trimIndent()
                )
            }
        }
    }
}