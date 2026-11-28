package io.github.rsingh0101.odin.di

import android.content.Context
import androidx.room.Room
import io.github.rsingh0101.odin.core.database.CurriculumDao
import io.github.rsingh0101.odin.core.database.OdinDatabase
import io.github.rsingh0101.odin.core.database.ProgressDao
import io.github.rsingh0101.odin.core.database.UpdatesDao
import io.github.rsingh0101.odin.core.database.SourcesDao
import io.github.rsingh0101.odin.core.database.ChatDao
import io.github.rsingh0101.odin.core.database.DailyDoseDao
import io.github.rsingh0101.odin.core.database.HandbookDao
import io.github.rsingh0101.odin.core.database.HandbookProgressDao
import dagger.Module
import dagger.Provides
import dagger.hilt.InstallIn
import dagger.hilt.android.qualifiers.ApplicationContext
import dagger.hilt.components.SingletonComponent
import javax.inject.Singleton

@Module
@InstallIn(SingletonComponent::class)
object DatabaseModule {

    @Provides
    @Singleton
    fun provideOdinDatabase(
        @ApplicationContext context: Context
    ): OdinDatabase {
        return Room.databaseBuilder(
            context,
            OdinDatabase::class.java,
            "odin_database"
        )
            .addMigrations(OdinDatabase.MIGRATION_2_3, OdinDatabase.MIGRATION_3_4)
            .fallbackToDestructiveMigration()
            .build()
    }

    @Provides
    fun provideCurriculumDao(db: OdinDatabase): CurriculumDao = db.curriculumDao()

    @Provides
    fun provideProgressDao(db: OdinDatabase): ProgressDao = db.progressDao()

    @Provides
    fun provideUpdatesDao(db: OdinDatabase): UpdatesDao = db.updatesDao()

    @Provides
    fun provideSourcesDao(db: OdinDatabase): SourcesDao = db.sourcesDao()

    @Provides
    fun provideChatDao(db: OdinDatabase): ChatDao = db.chatDao()

    @Provides
    fun provideHandbookDao(db: OdinDatabase): HandbookDao = db.handbookDao()

    @Provides
    fun provideHandbookProgressDao(db: OdinDatabase): HandbookProgressDao = db.handbookProgressDao()

    @Provides
    fun provideDailyDoseDao(db: OdinDatabase): DailyDoseDao = db.dailyDoseDao()
}