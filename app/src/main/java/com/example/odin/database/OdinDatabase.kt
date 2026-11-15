package com.example.odin.core.database

import androidx.room.Database
import androidx.room.RoomDatabase
import androidx.room.TypeConverters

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
        MessageEntity::class
    ],
    version = 2,
    exportSchema = false
)
@TypeConverters(Converters::class)
abstract class OdinDatabase : RoomDatabase() {
    abstract fun curriculumDao(): CurriculumDao
    abstract fun progressDao(): ProgressDao
    abstract fun updatesDao(): UpdatesDao
    abstract fun sourcesDao(): SourcesDao
    abstract fun chatDao(): ChatDao
}