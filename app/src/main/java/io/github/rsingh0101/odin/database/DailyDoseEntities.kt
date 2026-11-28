package io.github.rsingh0101.odin.core.database

import androidx.room.Entity
import androidx.room.Index
import androidx.room.PrimaryKey

@Entity(tableName = "daily_dose_state")
data class DailyDoseStateEntity(
    @PrimaryKey val id: Int = 1,
    val currentLessonId: String,
    val lastSelectionDate: String,
    val cycleId: Int,
    val updatedAt: Long
)

@Entity(
    tableName = "daily_dose_queue",
    indices = [
        Index("cycleId"),
        Index("lessonId"),
        Index("shown")
    ]
)
data class DailyDoseQueueEntity(
    @PrimaryKey(autoGenerate = true) val id: Long = 0,
    val cycleId: Int,
    val lessonId: String,
    val handbookId: String,
    val chapterId: String,
    val position: Int,
    val shown: Boolean = false,
    val shownTimestamp: Long? = null
)
