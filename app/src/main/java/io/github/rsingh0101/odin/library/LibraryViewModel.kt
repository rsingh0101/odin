package io.github.rsingh0101.odin.library

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import io.github.rsingh0101.odin.core.database.HandbookBlockEntity
import io.github.rsingh0101.odin.core.database.HandbookEntity
import io.github.rsingh0101.odin.core.database.HandbookRepository
import io.github.rsingh0101.odin.core.database.HandbookSectionEntity
import io.github.rsingh0101.odin.core.database.CurriculumRepository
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
    private val handbookRepository: HandbookRepository,
    private val curriculumRepository: CurriculumRepository
) : ViewModel() {

    private val _searchQuery = MutableStateFlow("")
    val searchQuery: StateFlow<String> = _searchQuery.asStateFlow()

    private val _selectedHandbookId = MutableStateFlow<String?>(null)
    val selectedHandbookId: StateFlow<String?> = _selectedHandbookId.asStateFlow()

    init {
        viewModelScope.launch {
            handbookRepository.seedHandbookIfNeeded()
            curriculumRepository.seedCurriculumIfNeeded()
        }
    }

    val handbooks: StateFlow<List<HandbookEntity>> = handbookRepository.getAllHandbooks()
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), emptyList())

    val sectionCounts: StateFlow<Map<String, Int>> = handbookRepository.getAllHandbookSectionCounts()
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), emptyMap())

    val completedCounts: StateFlow<Map<String, Int>> = handbookRepository.getAllHandbookCompletedSectionCounts()
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), emptyMap())

    val searchSectionResults: StateFlow<List<HandbookSectionEntity>> = _searchQuery
        .flatMapLatest { query ->
            if (query.isBlank()) flowOf(emptyList())
            else handbookRepository.searchSections(query)
        }
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), emptyList())

    val searchBlockResults: StateFlow<List<HandbookBlockEntity>> = _searchQuery
        .flatMapLatest { query ->
            if (query.isBlank()) flowOf(emptyList())
            else handbookRepository.searchBlocks(query)
        }
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), emptyList())

    fun onSearchQueryChanged(query: String) {
        _searchQuery.value = query
    }

    fun onHandbookSelected(handbookId: String?) {
        _selectedHandbookId.value = handbookId
    }
}
