package com.example.odin.home

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.example.odin.core.database.CurriculumRepository
import com.example.odin.core.database.ConceptEntity
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import javax.inject.Inject

data class HomeUiState(
    val isLoading: Boolean = true,
    val dailyConcept: ConceptEntity? = null
)

@HiltViewModel
class HomeViewModel @Inject constructor(
    private val curriculumRepository: CurriculumRepository
) : ViewModel() {

    private val _uiState = MutableStateFlow(HomeUiState())
    val uiState: StateFlow<HomeUiState> = _uiState.asStateFlow()

    init {
        viewModelScope.launch {
            curriculumRepository.seedCurriculumIfNeeded()
            val linuxConcepts = curriculumRepository.getTopConceptsForQuery("linux fundamentals")
            _uiState.update {
                it.copy(
                    isLoading = false,
                    dailyConcept = linuxConcepts.firstOrNull()
                )
            }
        }
    }
}