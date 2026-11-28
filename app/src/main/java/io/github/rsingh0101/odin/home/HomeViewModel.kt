package io.github.rsingh0101.odin.home

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import io.github.rsingh0101.odin.core.database.DailyDoseRepository
import io.github.rsingh0101.odin.model.DailyDoseLesson
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import javax.inject.Inject

data class HomeUiState(
    val isLoading: Boolean = true,
    val dailyLesson: DailyDoseLesson? = null,
    val noContentAvailable: Boolean = false
)

@HiltViewModel
class HomeViewModel @Inject constructor(
    private val dailyDoseRepository: DailyDoseRepository
) : ViewModel() {

    private val _uiState = MutableStateFlow(HomeUiState())
    val uiState: StateFlow<HomeUiState> = _uiState.asStateFlow()

    init {
        loadDailyLesson()
    }

    fun loadDailyLesson() {
        viewModelScope.launch {
            _uiState.update { it.copy(isLoading = true) }
            val lesson = try {
                dailyDoseRepository.getTodayDailyDose()
            } catch (_: Exception) {
                null
            }
            _uiState.update {
                it.copy(
                    isLoading = false,
                    dailyLesson = lesson,
                    noContentAvailable = (lesson == null)
                )
            }
        }
    }

    fun onExploreAnotherLesson() {
        viewModelScope.launch {
            _uiState.update { it.copy(isLoading = true) }
            val lesson = try {
                dailyDoseRepository.exploreNextLesson()
            } catch (_: Exception) {
                null
            }
            _uiState.update {
                it.copy(
                    isLoading = false,
                    dailyLesson = lesson ?: it.dailyLesson,
                    noContentAvailable = (lesson == null && it.dailyLesson == null)
                )
            }
        }
    }
}
