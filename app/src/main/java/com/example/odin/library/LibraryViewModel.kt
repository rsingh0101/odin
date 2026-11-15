package com.example.odin.library

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.example.odin.core.database.ConceptWithProgress
import com.example.odin.core.database.CurriculumRepository
import com.example.odin.core.database.StackEntity
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.flatMapLatest
import kotlinx.coroutines.flow.flowOf
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.launch
import javax.inject.Inject

@OptIn(ExperimentalCoroutinesApi::class)
@HiltViewModel
class LibraryViewModel @Inject constructor(
    private val curriculumRepository: CurriculumRepository
) : ViewModel() {

    private val _searchQuery = MutableStateFlow("")
    val searchQuery: StateFlow<String> = _searchQuery.asStateFlow()

    private val _selectedStackId = MutableStateFlow<String?>(null)
    val selectedStackId: StateFlow<String?> = _selectedStackId.asStateFlow()

    private val _selectedTier = MutableStateFlow<Int?>(null) // 1, 2, 3 or null for all
    val selectedTier: StateFlow<Int?> = _selectedTier.asStateFlow()

    private val _selectedConceptId = MutableStateFlow<String?>(null)
    val selectedConceptId: StateFlow<String?> = _selectedConceptId.asStateFlow()

    init {
        viewModelScope.launch {
            curriculumRepository.seedCurriculumIfNeeded()
        }
    }

    val stacks: StateFlow<List<StackEntity>> = curriculumRepository.getAllStacks()
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), emptyList())

    val conceptCounts: StateFlow<Map<String, Int>> = curriculumRepository.getConceptCounts()
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), emptyMap())

    val searchResults: StateFlow<List<ConceptWithProgress>> = _searchQuery
        .flatMapLatest { query ->
            if (query.isBlank()) flowOf(emptyList())
            else curriculumRepository.searchConcepts(query)
        }
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), emptyList())

    val conceptsForSelectedStack: StateFlow<List<ConceptWithProgress>> = _selectedStackId
        .flatMapLatest { stackId ->
            if (stackId == null) flowOf(emptyList())
            else curriculumRepository.getConceptsWithProgressByStack(stackId)
        }
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), emptyList())

    val selectedConceptWithProgress: StateFlow<ConceptWithProgress?> = _selectedConceptId
        .flatMapLatest { conceptId ->
            if (conceptId == null) flowOf(null)
            else curriculumRepository.getConceptWithProgress(conceptId)
        }
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), null)

    fun onSearchQueryChanged(query: String) {
        _searchQuery.value = query
    }

    fun onStackSelected(stackId: String?) {
        _selectedStackId.value = stackId
        _selectedTier.value = null
        _selectedConceptId.value = null
    }

    fun onTierSelected(tier: Int?) {
        _selectedTier.value = tier
    }

    fun onConceptSelected(conceptId: String?) {
        _selectedConceptId.value = conceptId
        if (conceptId != null) {
            viewModelScope.launch {
                curriculumRepository.recordAccess(conceptId)
            }
        }
    }

    fun toggleKnown(conceptId: String, known: Boolean) {
        viewModelScope.launch {
            curriculumRepository.toggleKnown(conceptId, known)
        }
    }
}
