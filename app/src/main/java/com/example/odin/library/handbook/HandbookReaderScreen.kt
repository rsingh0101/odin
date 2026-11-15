package com.example.odin.library.handbook

import androidx.compose.animation.AnimatedVisibility
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.hilt.navigation.compose.hiltViewModel
import com.example.odin.core.database.ChapterWithSections
import com.example.odin.core.database.HandbookSectionEntity
import com.example.odin.core.database.PartWithChapters
import com.example.odin.core.database.SectionWithBlocks
import com.example.odin.ui.OdinSemanticColors
import com.example.odin.ui.TechnologyLogo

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

    if (selectedSectionWithBlocks != null) {
        SectionDetailView(
            sectionWithBlocks = selectedSectionWithBlocks!!,
            onBack = { viewModel.onSectionSelected(null) },
            onToggleCompleted = { completed ->
                viewModel.toggleCompleted(selectedSectionWithBlocks!!.section.id, completed)
            },
            onToggleBookmarked = { bookmarked ->
                viewModel.toggleBookmarked(selectedSectionWithBlocks!!.section.id, bookmarked)
            }
        )
    } else {
        Column(Modifier.fillMaxSize()) {
            Surface(
                tonalElevation = 2.dp,
                modifier = Modifier.fillMaxWidth()
            ) {
                Column(Modifier.padding(16.dp)) {
                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        IconButton(onClick = onBackToLibrary) {
                            Icon(Icons.Default.ArrowBack, contentDescription = "Back")
                        }
                        if (handbook != null) {
                            TechnologyLogo(
                                technologyId = handbook!!.stackId,
                                contentDescription = handbook!!.title,
                                size = 36.dp
                            )
                            Spacer(Modifier.width(10.dp))
                        }
                        Column(Modifier.weight(1f)) {
                            Text(
                                text = handbook?.title ?: "Technical Handbook",
                                style = MaterialTheme.typography.titleLarge,
                                fontWeight = FontWeight.Bold,
                                color = MaterialTheme.colorScheme.primary
                            )
                            Text(
                                text = handbook?.subtitle ?: "Source-faithful offline reference",
                                style = MaterialTheme.typography.bodySmall,
                                color = MaterialTheme.colorScheme.onSurfaceVariant
                            )
                        }
                    }

                    if (totalSectionCount > 0) {
                        val progressFloat = completedSectionCount.toFloat() / totalSectionCount.toFloat()
                        Spacer(Modifier.height(8.dp))
                        Row(
                            verticalAlignment = Alignment.CenterVertically,
                            horizontalArrangement = Arrangement.SpaceBetween,
                            modifier = Modifier.fillMaxWidth()
                        ) {
                            Text(
                                text = "Progress: $completedSectionCount / $totalSectionCount sections completed",
                                style = MaterialTheme.typography.labelMedium,
                                color = MaterialTheme.colorScheme.onSurfaceVariant
                            )
                            Text(
                                text = "${(progressFloat * 100).toInt()}%",
                                style = MaterialTheme.typography.labelMedium,
                                fontWeight = FontWeight.Bold,
                                color = MaterialTheme.colorScheme.primary
                            )
                        }
                        Spacer(Modifier.height(4.dp))
                        LinearProgressIndicator(
                            progress = progressFloat,
                            modifier = Modifier.fillMaxWidth(),
                            color = MaterialTheme.colorScheme.primary,
                            trackColor = MaterialTheme.colorScheme.surfaceVariant,
                        )
                    }

                    Spacer(Modifier.height(12.dp))

                    OutlinedTextField(
                        value = searchQuery,
                        onValueChange = { viewModel.onSearchQueryChanged(it) },
                        modifier = Modifier.fillMaxWidth(),
                        placeholder = { Text("Search handbook concepts, commands, topics...") },
                        leadingIcon = { Icon(Icons.Default.Search, contentDescription = "Search") },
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

            if (searchQuery.isNotBlank()) {
                LazyColumn(
                    modifier = Modifier.fillMaxSize(),
                    contentPadding = PaddingValues(16.dp),
                    verticalArrangement = Arrangement.spacedBy(8.dp)
                ) {
                    item {
                        Text(
                            text = "Search Results for \"$searchQuery\"",
                            style = MaterialTheme.typography.titleMedium,
                            fontWeight = FontWeight.Bold,
                            color = MaterialTheme.colorScheme.primary
                        )
                    }

                    if (searchSectionResults.isEmpty() && searchBlockResults.isEmpty()) {
                        item {
                            Text(
                                text = "No matching sections or content blocks found.",
                                style = MaterialTheme.typography.bodyMedium,
                                color = MaterialTheme.colorScheme.onSurfaceVariant
                            )
                        }
                    } else {
                        items(searchSectionResults) { sec ->
                            SectionSearchResultCard(
                                section = sec,
                                onClick = { viewModel.onSectionSelected(sec.id) }
                            )
                        }

                        items(searchBlockResults) { blk ->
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
                                        fontWeight = FontWeight.Bold
                                    )
                                    Text(
                                        text = blk.content,
                                        style = MaterialTheme.typography.bodySmall,
                                        maxLines = 3,
                                        color = MaterialTheme.colorScheme.onSurfaceVariant
                                    )
                                }
                            }
                        }
                    }
                }
            } else {
                LazyColumn(
                    modifier = Modifier.fillMaxSize(),
                    contentPadding = PaddingValues(16.dp),
                    verticalArrangement = Arrangement.spacedBy(12.dp)
                ) {
                    if (lastReadSection != null) {
                        item {
                            Surface(
                                shape = RoundedCornerShape(12.dp),
                                color = MaterialTheme.colorScheme.primaryContainer.copy(alpha = 0.5f),
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .clickable { viewModel.onSectionSelected(lastReadSection!!.sectionId) }
                            ) {
                                Row(
                                    modifier = Modifier.padding(12.dp),
                                    verticalAlignment = Alignment.CenterVertically
                                ) {
                                    Icon(
                                        imageVector = Icons.Default.PlayArrow,
                                        contentDescription = null,
                                        tint = MaterialTheme.colorScheme.primary
                                    )
                                    Spacer(Modifier.width(8.dp))
                                    Column {
                                        Text(
                                            text = "Resume Reading",
                                            style = MaterialTheme.typography.labelSmall,
                                            fontWeight = FontWeight.Bold,
                                            color = MaterialTheme.colorScheme.primary
                                        )
                                        Text(
                                            text = "Tap to jump back to section ${lastReadSection!!.sectionId}",
                                            style = MaterialTheme.typography.bodySmall,
                                            color = MaterialTheme.colorScheme.onSurface
                                        )
                                    }
                                }
                            }
                        }
                    }

                    items(parts) { partWithChapters ->
                        PartExpandableCard(
                            partWithChapters = partWithChapters,
                            onSectionClick = { secId -> viewModel.onSectionSelected(secId) }
                        )
                    }
                }
            }
        }
    }
}

@Composable
private fun SectionDetailView(
    sectionWithBlocks: SectionWithBlocks,
    onBack: () -> Unit,
    onToggleCompleted: (Boolean) -> Unit,
    onToggleBookmarked: (Boolean) -> Unit
) {
    Column(Modifier.fillMaxSize()) {
        Surface(
            tonalElevation = 2.dp,
            modifier = Modifier.fillMaxWidth()
        ) {
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(8.dp),
                verticalAlignment = Alignment.CenterVertically
            ) {
                IconButton(onClick = onBack) {
                    Icon(Icons.Default.ArrowBack, contentDescription = "Back")
                }
                Text(
                    text = "Section ${sectionWithBlocks.section.sectionNumber}: ${sectionWithBlocks.section.title}",
                    style = MaterialTheme.typography.titleMedium,
                    fontWeight = FontWeight.Bold,
                    maxLines = 1,
                    color = MaterialTheme.colorScheme.onSurface
                )
            }
        }

        LazyColumn(
            modifier = Modifier.fillMaxSize(),
            contentPadding = PaddingValues(16.dp),
            verticalArrangement = Arrangement.spacedBy(14.dp)
        ) {
            item {
                SectionHeaderCard(
                    section = sectionWithBlocks.section,
                    progress = sectionWithBlocks.progress,
                    onToggleCompleted = onToggleCompleted,
                    onToggleBookmarked = onToggleBookmarked
                )
            }

            items(sectionWithBlocks.blocks.sortedBy { it.orderingIndex }) { block ->
                BlockRenderer(block = block)
            }
        }
    }
}

@Composable
private fun PartExpandableCard(
    partWithChapters: PartWithChapters,
    onSectionClick: (String) -> Unit
) {
    var expanded by remember { mutableStateOf(true) }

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
                        style = MaterialTheme.typography.titleLarge,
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
                    contentDescription = null,
                    tint = MaterialTheme.colorScheme.primary
                )
            }

            AnimatedVisibility(visible = expanded) {
                Column(
                    modifier = Modifier.padding(top = 12.dp),
                    verticalArrangement = Arrangement.spacedBy(10.dp)
                ) {
                    partWithChapters.chapters.sortedBy { it.chapter.orderingIndex }.forEach { ch ->
                        ChapterItem(
                            chapterWithSections = ch,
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
    onSectionClick: (String) -> Unit
) {
    Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {
        Text(
            text = "${chapterWithSections.chapter.chapterNumber}: ${chapterWithSections.chapter.title}",
            style = MaterialTheme.typography.titleMedium,
            fontWeight = FontWeight.Bold,
            color = MaterialTheme.colorScheme.onSurface
        )

        chapterWithSections.sections.sortedBy { it.orderingIndex }.forEach { sec ->
            SectionRowItem(
                section = sec,
                onClick = { onSectionClick(sec.id) }
            )
        }
    }
}

@Composable
private fun SectionRowItem(
    section: HandbookSectionEntity,
    onClick: () -> Unit
) {
    Surface(
        shape = RoundedCornerShape(10.dp),
        color = MaterialTheme.colorScheme.surfaceVariant,
        modifier = Modifier
            .fillMaxWidth()
            .clickable { onClick() }
    ) {
        Row(
            modifier = Modifier.padding(12.dp),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.SpaceBetween
        ) {
            Column(Modifier.weight(1f)) {
                Text(
                    text = "${section.sectionNumber} ${section.title}",
                    style = MaterialTheme.typography.bodyMedium,
                    fontWeight = FontWeight.SemiBold,
                    color = MaterialTheme.colorScheme.onSurface
                )
                Text(
                    text = "${section.sourceDocument} • Page ${section.sourcePage}",
                    style = MaterialTheme.typography.labelSmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant
                )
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
    onClick: () -> Unit
) {
    Card(
        modifier = Modifier
            .fillMaxWidth()
            .clickable { onClick() },
        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface)
    ) {
        Column(Modifier.padding(12.dp)) {
            Text(
                text = "${section.sectionNumber} ${section.title}",
                style = MaterialTheme.typography.titleSmall,
                fontWeight = FontWeight.Bold,
                color = MaterialTheme.colorScheme.primary
            )
            Text(
                text = "Source: ${section.sourceDocument} (Page ${section.sourcePage})",
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant
            )
        }
    }
}
