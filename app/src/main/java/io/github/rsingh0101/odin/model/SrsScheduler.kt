package io.github.rsingh0101.odin.core.model

import kotlin.math.max
import kotlin.math.roundToInt

data class SrsState(
    val easeFactor: Float = 2.5f,
    val intervalDays: Int = 0,
    val repetitions: Int = 0
)

object SrsScheduler {
    fun calculateNextReview(currentState: SrsState, quality: Int): SrsState {
        require(quality in 0..5) { "Quality must be between 0 and 5" }

        var (easeFactor, intervalDays, repetitions) = currentState

        if (quality < 3) {
            repetitions = 0
            intervalDays = 1
        } else {
            repetitions += 1
            intervalDays = when (repetitions) {
                1 -> 1
                2 -> 6
                else -> (intervalDays * easeFactor).roundToInt()
            }
        }

        easeFactor += (0.1f - (5 - quality) * (0.08f + (5 - quality) * 0.02f))
        easeFactor = max(1.3f, easeFactor)

        return SrsState(easeFactor, intervalDays, repetitions)
    }
}