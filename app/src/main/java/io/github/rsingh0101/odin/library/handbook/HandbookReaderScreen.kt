package io.github.rsingh0101.odin.library.handbook

import androidx.compose.animation.AnimatedVisibility
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.lazy.itemsIndexed
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.hilt.navigation.compose.hiltViewModel
import io.github.rsingh0101.odin.core.database.ChapterWithSections
import io.github.rsingh0101.odin.core.database.HandbookSectionEntity
import io.github.rsingh0101.odin.core.database.PartWithChapters
import io.github.rsingh0101.odin.core.database.SectionWithBlocks
import io.github.rsingh0101.odin.ui.OdinSemanticColors
import io.github.rsingh0101.odin.ui.TechnologyLogo

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun HandbookReaderScreen(
    handbookId: String = "aws-handbook",
    initialSectionId: String? = null,
    viewModel: HandbookViewModel = hiltViewModel(),
    onBackToLibrary: () -> Unit = {}
) {
    LaunchedEffect(handbookId, initialSectionId) {
        viewModel.setHandbookId(handbookId)
        if (!initialSectionId.isNullOrBlank()) {
            viewModel.onSectionSelected(initialSectionId)
        }
    }

    val handbook by viewModel.handbook.collectAsState()
    val searchQuery by viewModel.searchQuery.collectAsState()
    val parts by viewModel.parts.collectAsState()
    val selectedSectionWithBlocks by viewModel.selectedSectionWithBlocks.collectAsState()
    val searchSectionResults by viewModel.searchSectionResults.collectAsState()
    val searchBlockResults by viewModel.searchBlockResults.collectAsState()
    val lastReadSection by viewModel.lastReadSection.collectAsState()
    val totalSectionCount by viewModel.totalSectionCount.collectAsState()
    val completedSectionCount by viewModel.completedSectionCount.collectAsState()
    val completedSectionIds by viewModel.completedSectionIds.collectAsState()

    var isSearchExpanded by remember { mutableStateOf(false) }

    val orderedSections = remember(parts) {
        parts.sortedBy { it.part.orderingIndex }
            .flatMap { part ->
                part.chapters.sortedBy { it.chapter.orderingIndex }
                    .flatMap { ch -> ch.sections.sortedBy { it.orderingIndex } }
            }
    }

    if (selectedSectionWithBlocks != null) {
        val currentIdx = orderedSections.indexOfFirst { it.id == selectedSectionWithBlocks!!.section.id }
        val prevSection = orderedSections.getOrNull(currentIdx - 1)
        val nextSection = orderedSections.getOrNull(currentIdx + 1)

        SectionDetailView(
            sectionWithBlocks = selectedSectionWithBlocks!!,
            prevSection = prevSection,
            nextSection = nextSection,
            onBack = { viewModel.onSectionSelected(null) },
            onNavigateSection = { viewModel.onSectionSelected(it) },
            onToggleCompleted = { completed ->
                viewModel.toggleCompleted(selectedSectionWithBlocks!!.section.id, completed)
            },
            onToggleBookmarked = { bookmarked ->
                viewModel.toggleBookmarked(selectedSectionWithBlocks!!.section.id, bookmarked)
            }
        )
    } else {
        Scaffold(
            topBar = {
                Column {
                    TopAppBar(
                        navigationIcon = {
                            IconButton(onClick = onBackToLibrary) {
                                Icon(Icons.Default.ArrowBack, contentDescription = "Back")
                            }
                        },
                        title = {
                            Row(verticalAlignment = Alignment.CenterVertically) {
                                if (handbook != null) {
                                    TechnologyLogo(
                                        technologyId = handbook!!.stackId,
                                        contentDescription = handbook!!.title,
                                        size = 30.dp
                                    )
                                    Spacer(Modifier.width(10.dp))
                                }
                                Column {
                                    Text(
                                        text = handbook?.title ?: "Technical Handbook",
                                        style = MaterialTheme.typography.titleMedium,
                                        fontWeight = FontWeight.Bold,
                                        maxLines = 1,
                                        overflow = TextOverflow.Ellipsis
                                    )
                                    Text(
                                        text = handbook?.subtitle ?: "Offline engineering reference",
                                        style = MaterialTheme.typography.labelSmall,
                                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                                        maxLines = 1,
                                        overflow = TextOverflow.Ellipsis
                                    )
                                }
                            }
                        },
                        actions = {
                            IconButton(onClick = {
                                isSearchExpanded = !isSearchExpanded
                                if (!isSearchExpanded) viewModel.onSearchQueryChanged("")
                            }) {
                                Icon(
                                    imageVector = if (isSearchExpanded) Icons.Default.Close else Icons.Default.Search,
                                    contentDescription = "Toggle Search"
                                )
                            }
                        }
                    )

                    if (totalSectionCount > 0) {
                        val progressFloat = (completedSectionCount.toFloat() / totalSectionCount.toFloat()).coerceIn(0f, 1f)
                        Column(Modifier.padding(horizontal = 16.dp, vertical = 4.dp)) {
                            Row(
                                modifier = Modifier.fillMaxWidth(),
                                horizontalArrangement = Arrangement.SpaceBetween
                            ) {
                                Text(
                                    text = "$completedSectionCount of $totalSectionCount sections",
                                    style = MaterialTheme.typography.labelSmall,
                                    color = MaterialTheme.colorScheme.onSurfaceVariant
                                )
                                Text(
                                    text = "${(progressFloat * 100).toInt()}%",
                                    style = MaterialTheme.typography.labelSmall,
                                    fontWeight = FontWeight.Bold,
                                    color = MaterialTheme.colorScheme.primary
                                )
                            }
                            Spacer(Modifier.height(4.dp))
                            LinearProgressIndicator(
                                progress = progressFloat,
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .height(4.dp),
                                color = MaterialTheme.colorScheme.primary,
                                trackColor = MaterialTheme.colorScheme.surfaceVariant
                            )
                        }
                    }

                    AnimatedVisibility(visible = isSearchExpanded) {
                        OutlinedTextField(
                            value = searchQuery,
                            onValueChange = { viewModel.onSearchQueryChanged(it) },
                            modifier = Modifier
                                .fillMaxWidth()
                                .padding(horizontal = 16.dp, vertical = 8.dp),
                            placeholder = { Text("Search concepts, commands, releases...") },
                            leadingIcon = { Icon(Icons.Default.Search, contentDescription = null) },
                            trailingIcon = {
                                if (searchQuery.isNotEmpty()) {
                                    IconButton(onClick = { viewModel.onSearchQueryChanged("") }) {
                                        Icon(Icons.Default.Clear, contentDescription = "Clear")
                                    }
                                }
                            },
                            singleLine = true,
                            shape = RoundedCornerShape(12.dp)
                        )
                    }
                }
            }
        ) { innerPadding ->
            if (searchQuery.isNotBlank()) {
                LazyColumn(
                    modifier = Modifier
                        .fillMaxSize()
                        .padding(innerPadding),
                    contentPadding = PaddingValues(16.dp),
                    verticalArrangement = Arrangement.spacedBy(10.dp)
                ) {
                    item {
                        Text(
                            text = "Results for \"$searchQuery\"",
                            style = MaterialTheme.typography.titleSmall,
                            fontWeight = FontWeight.Bold,
                            color = MaterialTheme.colorScheme.primary
                        )
                    }

                    if (searchSectionResults.isEmpty() && searchBlockResults.isEmpty()) {
                        item {
                            Text(
                                text = "No matching sections or blocks found.",
                                style = MaterialTheme.typography.bodyMedium,
                                color = MaterialTheme.colorScheme.onSurfaceVariant
                            )
                        }
                    } else {
                        items(searchSectionResults, key = { "sec-${it.id}" }) { sec ->
                            SectionSearchResultCard(
                                section = sec,
                                isCompleted = completedSectionIds.contains(sec.id),
                                onClick = { viewModel.onSectionSelected(sec.id) }
                            )
                        }
                        items(searchBlockResults, key = { "blk-${it.id}" }) { blk ->
                            Card(
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .clickable { viewModel.onSectionSelected(blk.sectionId) },
                                colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant)
                            ) {
                                Column(Modifier.padding(12.dp)) {
                                    Text(
                                        text = blk.title ?: "Content Match",
                                        style = MaterialTheme.typography.titleSmall,
                                        fontWeight = FontWeight.Bold,
                                        maxLines = 1,
                                        overflow = TextOverflow.Ellipsis
                                    )
                                    Spacer(Modifier.height(2.dp))
                                    Text(
                                        text = blk.content,
                                        style = MaterialTheme.typography.bodySmall,
                                        maxLines = 3,
                                        overflow = TextOverflow.Ellipsis,
                                        color = MaterialTheme.colorScheme.onSurfaceVariant
                                    )
                                }
                            }
                        }
                    }
                }
            } else {
                val lastReadTitle = remember(lastReadSection, orderedSections) {
                    orderedSections.find { it.id == lastReadSection?.sectionId }?.let {
                        "${it.sectionNumber} ${it.title}"
                    }
                }

                LazyColumn(
                    modifier = Modifier
                        .fillMaxSize()
                        .padding(innerPadding),
                    contentPadding = PaddingValues(16.dp),
                    verticalArrangement = Arrangement.spacedBy(12.dp)
                ) {
                    if (lastReadSection != null && lastReadTitle != null) {
                        item(key = "resume-banner") {
                            Surface(
                                shape = RoundedCornerShape(12.dp),
                                color = MaterialTheme.colorScheme.primaryContainer.copy(alpha = 0.6f),
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .clickable { viewModel.onSectionSelected(lastReadSection!!.sectionId) }
                            ) {
                                Row(
                                    modifier = Modifier.padding(14.dp),
                                    verticalAlignment = Alignment.CenterVertically
                                ) {
                                    Icon(
                                        imageVector = Icons.Default.PlayArrow,
                                        contentDescription = null,
                                        tint = MaterialTheme.colorScheme.primary
                                    )
                                    Spacer(Modifier.width(10.dp))
                                    Column(Modifier.weight(1f)) {
                                        Text(
                                            text = "RESUME READING",
                                            style = MaterialTheme.typography.labelSmall,
                                            fontWeight = FontWeight.Bold,
                                            color = MaterialTheme.colorScheme.primary
                                        )
                                        Text(
                                            text = lastReadTitle,
                                            style = MaterialTheme.typography.bodyMedium,
                                            fontWeight = FontWeight.Medium,
                                            maxLines = 1,
                                            overflow = TextOverflow.Ellipsis
                                        )
                                    }
                                    Icon(
                                        imageVector = Icons.Default.ChevronRight,
                                        contentDescription = null,
                                        tint = MaterialTheme.colorScheme.primary
                                    )
                                }
                            }
                        }
                    }

                    itemsIndexed(parts, key = { _, p -> p.part.id }) { index, partWithChapters ->
                        PartExpandableCard(
                            partWithChapters = partWithChapters,
                            completedSectionIds = completedSectionIds,
                            initiallyExpanded = index == 0,
                            onSectionClick = { secId -> viewModel.onSectionSelected(secId) }
                        )
                    }
                }
            }
        }
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun SectionDetailView(
    sectionWithBlocks: SectionWithBlocks,
    prevSection: HandbookSectionEntity?,
    nextSection: HandbookSectionEntity?,
    onBack: () -> Unit,
    onNavigateSection: (String) -> Unit,
    onToggleCompleted: (Boolean) -> Unit,
    onToggleBookmarked: (Boolean) -> Unit
) {
    Scaffold(
        topBar = {
            TopAppBar(
                navigationIcon = {
                    IconButton(onClick = onBack) {
                        Icon(Icons.Default.ArrowBack, contentDescription = "Back")
                    }
                },
                title = {
                    Text(
                        text = "${sectionWithBlocks.section.sectionNumber} ${sectionWithBlocks.section.title}",
                        style = MaterialTheme.typography.titleMedium,
                        fontWeight = FontWeight.Bold,
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis
                    )
                }
            )
        }
    ) { innerPadding ->
        LazyColumn(
            modifier = Modifier
                .fillMaxSize()
                .padding(innerPadding),
            contentPadding = PaddingValues(16.dp),
            verticalArrangement = Arrangement.spacedBy(14.dp)
        ) {
            item(key = "section-header") {
                SectionHeaderCard(
                    section = sectionWithBlocks.section,
                    progress = sectionWithBlocks.progress,
                    onToggleCompleted = onToggleCompleted,
                    onToggleBookmarked = onToggleBookmarked
                )
            }

            items(
                items = sectionWithBlocks.blocks.sortedBy { it.orderingIndex },
                key = { it.id }
            ) { block ->
                BlockRenderer(block = block)
            }

            item(key = "section-footer-nav") {
                Spacer(Modifier.height(8.dp))
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.spacedBy(10.dp)
                ) {
                    if (prevSection != null) {
                        OutlinedButton(
                            onClick = { onNavigateSection(prevSection.id) },
                            modifier = Modifier.weight(1f),
                            shape = RoundedCornerShape(10.dp)
                        ) {
                            Icon(Icons.Default.ArrowBack, contentDescription = null, modifier = Modifier.size(16.dp))
                            Spacer(Modifier.width(6.dp))
                            Text("Previous", maxLines = 1, overflow = TextOverflow.Ellipsis)
                        }
                    }
                    if (nextSection != null) {
                        Button(
                            onClick = { onNavigateSection(nextSection.id) },
                            modifier = Modifier.weight(1f),
                            shape = RoundedCornerShape(10.dp)
                        ) {
                            Text("Next Section", maxLines = 1, overflow = TextOverflow.Ellipsis)
                            Spacer(Modifier.width(6.dp))
                            Icon(Icons.Default.ArrowForward, contentDescription = null, modifier = Modifier.size(16.dp))
                        }
                    }
                }
                Spacer(Modifier.height(16.dp))
            }
        }
    }
}

@Composable
private fun PartExpandableCard(
    partWithChapters: PartWithChapters,
    completedSectionIds: Set<String>,
    initiallyExpanded: Boolean,
    onSectionClick: (String) -> Unit
) {
    var expanded by remember(partWithChapters.part.id) { mutableStateOf(initiallyExpanded) }

    Card(
        modifier = Modifier.fillMaxWidth(),
        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface),
        shape = RoundedCornerShape(16.dp)
    ) {
        Column(Modifier.padding(16.dp)) {
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .clickable { expanded = !expanded },
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically
            ) {
                Column(Modifier.weight(1f)) {
                    Surface(
                        shape = RoundedCornerShape(6.dp),
                        color = MaterialTheme.colorScheme.primaryContainer
                    ) {
                        Text(
                            text = "PART ${partWithChapters.part.partNumber}",
                            style = MaterialTheme.typography.labelSmall,
                            fontWeight = FontWeight.Bold,
                            color = MaterialTheme.colorScheme.onPrimaryContainer,
                            modifier = Modifier.padding(horizontal = 6.dp, vertical = 2.dp)
                        )
                    }
                    Spacer(Modifier.height(4.dp))
                    Text(
                        text = partWithChapters.part.title,
                        style = MaterialTheme.typography.titleMedium,
                        fontWeight = FontWeight.Bold,
                        color = MaterialTheme.colorScheme.primary
                    )
                    if (!partWithChapters.part.subtitle.isNullOrBlank()) {
                        Text(
                            text = partWithChapters.part.subtitle,
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant
                        )
                    }
                }

                Icon(
                    imageVector = if (expanded) Icons.Default.ExpandLess else Icons.Default.ExpandMore,
                    contentDescription = if (expanded) "Collapse" else "Expand",
                    tint = MaterialTheme.colorScheme.primary
                )
            }

            AnimatedVisibility(visible = expanded) {
                Column(
                    modifier = Modifier.padding(top = 12.dp),
                    verticalArrangement = Arrangement.spacedBy(12.dp)
                ) {
                    partWithChapters.chapters.sortedBy { it.chapter.orderingIndex }.forEach { ch ->
                        ChapterItem(
                            chapterWithSections = ch,
                            completedSectionIds = completedSectionIds,
                            onSectionClick = onSectionClick
                        )
                    }
                }
            }
        }
    }
}

@Composable
private fun ChapterItem(
    chapterWithSections: ChapterWithSections,
    completedSectionIds: Set<String>,
    onSectionClick: (String) -> Unit
) {
    Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {
        Text(
            text = "${chapterWithSections.chapter.chapterNumber}: ${chapterWithSections.chapter.title}",
            style = MaterialTheme.typography.titleSmall,
            fontWeight = FontWeight.Bold,
            color = MaterialTheme.colorScheme.onSurface
        )

        chapterWithSections.sections.sortedBy { it.orderingIndex }.forEach { sec ->
            SectionRowItem(
                section = sec,
                isCompleted = completedSectionIds.contains(sec.id),
                onClick = { onSectionClick(sec.id) }
            )
        }
    }
}

@Composable
private fun SectionRowItem(
    section: HandbookSectionEntity,
    isCompleted: Boolean = false,
    onClick: () -> Unit
) {
    Surface(
        shape = RoundedCornerShape(10.dp),
        color = MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.65f),
        modifier = Modifier
            .fillMaxWidth()
            .clickable { onClick() }
    ) {
        Row(
            modifier = Modifier.padding(horizontal = 12.dp, vertical = 10.dp),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.SpaceBetween
        ) {
            Row(
                modifier = Modifier.weight(1f),
                verticalAlignment = Alignment.CenterVertically
            ) {
                if (isCompleted) {
                    Icon(
                        imageVector = Icons.Default.CheckCircle,
                        contentDescription = "Completed",
                        tint = OdinSemanticColors.successGreen,
                        modifier = Modifier
                            .padding(end = 8.dp)
                            .size(18.dp)
                    )
                }
                Column(Modifier.weight(1f)) {
                    Text(
                        text = "${section.sectionNumber} ${section.title}",
                        style = MaterialTheme.typography.bodyMedium,
                        fontWeight = FontWeight.SemiBold,
                        color = MaterialTheme.colorScheme.onSurface,
                        maxLines = 2,
                        overflow = TextOverflow.Ellipsis
                    )
                    val sourceLabel = formatSourceLabel(section.sourceDocument)
                    if (sourceLabel != null) {
                        Spacer(Modifier.height(2.dp))
                        Text(
                            text = sourceLabel,
                            style = MaterialTheme.typography.labelSmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                            maxLines = 1,
                            overflow = TextOverflow.Ellipsis
                        )
                    }
                }
            }

            Icon(
                imageVector = Icons.Default.ChevronRight,
                contentDescription = null,
                tint = MaterialTheme.colorScheme.onSurfaceVariant,
                modifier = Modifier.size(20.dp)
            )
        }
    }
}

@Composable
private fun SectionSearchResultCard(
    section: HandbookSectionEntity,
    isCompleted: Boolean = false,
    onClick: () -> Unit
) {
    Card(
        modifier = Modifier
            .fillMaxWidth()
            .clickable { onClick() },
        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface)
    ) {
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .padding(12.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            if (isCompleted) {
                Icon(
                    imageVector = Icons.Default.CheckCircle,
                    contentDescription = "Completed",
                    tint = OdinSemanticColors.successGreen,
                    modifier = Modifier
                        .padding(end = 8.dp)
                        .size(18.dp)
                )
            }
            Column(Modifier.weight(1f)) {
                Text(
                    text = "${section.sectionNumber} ${section.title}",
                    style = MaterialTheme.typography.titleSmall,
                    fontWeight = FontWeight.Bold,
                    color = MaterialTheme.colorScheme.primary
                )
                val sourceLabel = formatSourceLabel(section.sourceDocument)
                if (sourceLabel != null) {
                    Text(
                        text = sourceLabel,
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant
                    )
                }
            }
        }
    }
}

private fun formatSourceLabel(sourceDocument: String?): String? {
    val clean = sourceDocument?.trim().orEmpty()
    if (clean.isEmpty()) return null
    return clean.removeSuffix(".pdf").replace("-", " ")
}