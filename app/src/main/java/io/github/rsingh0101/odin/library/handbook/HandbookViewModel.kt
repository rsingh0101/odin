package io.github.rsingh0101.odin.library.handbook

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import io.github.rsingh0101.odin.core.database.*
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.flow.*
import kotlinx.coroutines.launch
import javax.inject.Inject

@OptIn(ExperimentalCoroutinesApi::class)
@HiltViewModel
class HandbookViewModel @Inject constructor(
    private val handbookRepository: HandbookRepository
) : ViewModel() {

    private val _selectedHandbookId = MutableStateFlow("aws-handbook")
    val selectedHandbookId: StateFlow<String> = _selectedHandbookId.asStateFlow()

    private val _searchQuery = MutableStateFlow("")
    val searchQuery: StateFlow<String> = _searchQuery.asStateFlow()

    private val _selectedSectionId = MutableStateFlow<String?>(null)
    val selectedSectionId: StateFlow<String?> = _selectedSectionId.asStateFlow()

    init {
        viewModelScope.launch {
            handbookRepository.seedHandbookIfNeeded()
        }
    }

    fun setHandbookId(handbookId: String) {
        if (_selectedHandbookId.value != handbookId) {
            _selectedHandbookId.value = handbookId
            _selectedSectionId.value = null
        }
    }

    val handbook: StateFlow<HandbookEntity?> = _selectedHandbookId
        .flatMapLatest { hbId ->
            flow { emit(handbookRepository.getHandbookById(hbId)) }
        }
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), null)

    val parts: StateFlow<List<PartWithChapters>> = _selectedHandbookId
        .flatMapLatest { hbId ->
            handbookRepository.getPartsForHandbook(hbId)
        }
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), emptyList())

    val selectedSectionWithBlocks: StateFlow<SectionWithBlocks?> = _selectedSectionId
        .flatMapLatest { secId ->
            if (secId == null) flowOf(null)
            else handbookRepository.getSectionWithBlocks(secId)
        }
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), null)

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

    val lastReadSection: StateFlow<HandbookSectionProgressEntity?> = handbookRepository.getLastReadSection()
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), null)

    val totalSectionCount: StateFlow<Int> = _selectedHandbookId
        .flatMapLatest { hbId -> handbookRepository.getSectionCountForHandbook(hbId) }
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), 0)

    val completedSectionCount: StateFlow<Int> = _selectedHandbookId
        .flatMapLatest { hbId -> handbookRepository.getCompletedSectionCountForHandbook(hbId) }
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), 0)

    val completedSectionIds: StateFlow<Set<String>> = handbookRepository.getCompletedSections()
        .map { list -> list.map { it.sectionId }.toSet() }
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), emptySet())

    fun onSearchQueryChanged(query: String) {
        _searchQuery.value = query
    }

    fun onSectionSelected(sectionId: String?) {
        _selectedSectionId.value = sectionId
        if (sectionId != null) {
            viewModelScope.launch {
                handbookRepository.markSectionRead(sectionId)
            }
        }
    }

    fun toggleCompleted(sectionId: String, completed: Boolean) {
        viewModelScope.launch {
            handbookRepository.toggleCompleted(sectionId, completed)
        }
    }

    fun toggleBookmarked(sectionId: String, bookmarked: Boolean) {
        viewModelScope.launch {
            handbookRepository.toggleBookmarked(sectionId, bookmarked)
        }
    }
}
