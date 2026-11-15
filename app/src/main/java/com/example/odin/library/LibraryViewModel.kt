package com.example.odin.library

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.example.odin.core.database.CurriculumRepository
import com.example.odin.core.database.StackEntity
import com.example.odin.core.database.ConceptWithProgress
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

    init {
        viewModelScope.launch {
            curriculumRepository.seedCurriculumIfNeeded()
        }
    }

    val stacks: StateFlow<List<StackEntity>> = curriculumRepository.getAllStacks()
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), emptyList())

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

    fun onSearchQueryChanged(query: String) {
        _searchQuery.value = query
    }

    fun onStackSelected(stackId: String?) {
        _selectedStackId.value = stackId
    }

    fun onTierSelected(tier: Int?) {
        _selectedTier.value = tier
    }
    
    fun toggleKnown(conceptId: String, known: Boolean) {
        viewModelScope.launch {
            curriculumRepository.toggleKnown(conceptId, known)
        }
    }
}