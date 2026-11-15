package com.example.odin.library

import androidx.compose.animation.AnimatedVisibility
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.LazyRow
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.ArrowBack
import androidx.compose.material.icons.filled.Clear
import androidx.compose.material.icons.filled.MenuBook
import androidx.compose.material.icons.filled.Search
import androidx.compose.material.icons.filled.CheckCircle
import androidx.compose.material.icons.outlined.CheckCircle
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.hilt.navigation.compose.hiltViewModel
import com.example.odin.core.database.ConceptWithProgress
import com.example.odin.core.database.StackEntity
import com.example.odin.library.LibraryViewModel

@Composable
fun LibraryScreen(
    viewModel: LibraryViewModel = hiltViewModel(),
    onConceptClick: (String) -> Unit = {}
) {
    val searchQuery by viewModel.searchQuery.collectAsState()
    val searchResults by viewModel.searchResults.collectAsState()
    val stacks by viewModel.stacks.collectAsState()
    val selectedStackId by viewModel.selectedStackId.collectAsState()
    val selectedTier by viewModel.selectedTier.collectAsState()
    val conceptsForSelectedStack by viewModel.conceptsForSelectedStack.collectAsState()

    if (selectedStackId != null) {
        StackDetailScreen(
            stack = stacks.firstOrNull { it.id == selectedStackId },
            concepts = conceptsForSelectedStack,
            selectedTier = selectedTier,
            onTierSelected = { viewModel.onTierSelected(it) },
            onBack = { viewModel.onStackSelected(null) },
            onToggleKnown = { id, known -> viewModel.toggleKnown(id, known) }
        )
    } else {
        Column(Modifier.fillMaxSize()) {
            Surface(
                tonalElevation = 2.dp,
                modifier = Modifier.fillMaxWidth()
            ) {
                Column(Modifier.padding(16.dp)) {
                    Text(
                        text = "Handbook",
                        style = MaterialTheme.typography.headlineMedium,
                        fontWeight = FontWeight.Bold,
                        color = MaterialTheme.colorScheme.primary
                    )
                    Text(
                        text = "Offline technical knowledge base",
                        style = MaterialTheme.typography.bodyMedium,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                        modifier = Modifier.padding(bottom = 12.dp)
                    )

                    OutlinedTextField(
                        value = searchQuery,
                        onValueChange = { viewModel.onSearchQueryChanged(it) },
                        modifier = Modifier.fillMaxWidth(),
                        placeholder = { Text("Search concepts, keywords...") },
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
                            "Search Results (${searchResults.size})",
                            style = MaterialTheme.typography.titleMedium,
                            fontWeight = FontWeight.Bold,
                            modifier = Modifier.padding(bottom = 8.dp)
                        )
                    }
                    if (searchResults.isEmpty()) {
                        item {
                            Text(
                                "No topics found matching '$searchQuery'.",
                                style = MaterialTheme.typography.bodyMedium,
                                color = MaterialTheme.colorScheme.onSurfaceVariant,
                                modifier = Modifier.padding(vertical = 16.dp)
                            )
                        }
                    } else {
                        items(searchResults) { item ->
                            ConceptResultCard(item = item, onClick = { onConceptClick(item.concept.id) })
                        }
                    }
                }
            } else {
                LazyColumn(
                    modifier = Modifier.fillMaxSize(),
                    contentPadding = PaddingValues(bottom = 24.dp)
                ) {
                    item {
                        Text(
                            text = "Packs",
                            style = MaterialTheme.typography.titleLarge,
                            fontWeight = FontWeight.Bold,
                            modifier = Modifier.padding(start = 16.dp, end = 16.dp, top = 16.dp, bottom = 12.dp)
                        )
                    }

                    item {
                        Column(Modifier.padding(horizontal = 16.dp)) {
                            stacks.chunked(2).forEach { pair ->
                                Row(
                                    modifier = Modifier.fillMaxWidth().padding(bottom = 12.dp),
                                    horizontalArrangement = Arrangement.spacedBy(12.dp)
                                ) {
                                    pair.forEach { stack ->
                                        Card(
                                            modifier = Modifier
                                                .weight(1f)
                                                .clickable { viewModel.onStackSelected(stack.id) },
                                            colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant),
                                            shape = RoundedCornerShape(16.dp)
                                        ) {
                                            Column(Modifier.padding(16.dp)) {
                                                Row(verticalAlignment = Alignment.CenterVertically) {
                                                    Icon(
                                                        Icons.Default.MenuBook,
                                                        contentDescription = null,
                                                        tint = MaterialTheme.colorScheme.primary,
                                                        modifier = Modifier.size(24.dp)
                                                    )
                                                    Spacer(Modifier.width(8.dp))
                                                    Text(
                                                        stack.title,
                                                        style = MaterialTheme.typography.titleMedium,
                                                        fontWeight = FontWeight.Bold,
                                                        maxLines = 1,
                                                        overflow = TextOverflow.Ellipsis
                                                    )
                                                }
                                                Spacer(Modifier.height(8.dp))
                                                Text(
                                                    "Version ${stack.version}",
                                                    style = MaterialTheme.typography.bodySmall,
                                                    color = MaterialTheme.colorScheme.onSurfaceVariant
                                                )
                                            }
                                        }
                                    }
                                    if (pair.size == 1) {
                                        Spacer(Modifier.weight(1f))
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun StackDetailScreen(
    stack: StackEntity?,
    concepts: List<ConceptWithProgress>,
    selectedTier: Int?,
    onTierSelected: (Int?) -> Unit,
    onBack: () -> Unit,
    onToggleKnown: (String, Boolean) -> Unit
) {
    if (stack == null) return
    Column(Modifier.fillMaxSize()) {
        TopAppBar(
            title = { Text(stack.title) },
            navigationIcon = {
                IconButton(onClick = onBack) { Icon(Icons.Default.ArrowBack, contentDescription = "Back") }
            }
        )
        ScrollableTabRow(
            selectedTabIndex = selectedTier?.minus(1) ?: 3,
            edgePadding = 16.dp
        ) {
            Tab(selected = selectedTier == 1, onClick = { onTierSelected(1) }, text = { Text("Core") })
            Tab(selected = selectedTier == 2, onClick = { onTierSelected(2) }, text = { Text("Useful") })
            Tab(selected = selectedTier == 3, onClick = { onTierSelected(3) }, text = { Text("Advanced") })
            Tab(selected = selectedTier == null, onClick = { onTierSelected(null) }, text = { Text("All") })
        }
        val displayConcepts = if (selectedTier == null) concepts else concepts.filter { it.concept.tier == selectedTier }
        
        LazyColumn(contentPadding = PaddingValues(16.dp), verticalArrangement = Arrangement.spacedBy(16.dp)) {
            items(displayConcepts) { item ->
                ConceptCard(item = item, onToggleKnown = onToggleKnown)
            }
        }
    }
}

@Composable
fun ConceptCard(item: ConceptWithProgress, onToggleKnown: (String, Boolean) -> Unit) {
    var expanded by remember { mutableStateOf(false) }
    val known = item.progress?.known == true
    
    Card(
        modifier = Modifier.fillMaxWidth().clickable { expanded = !expanded },
        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant),
    ) {
        Column(Modifier.padding(16.dp)) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Column(Modifier.weight(1f)) {
                    Text(item.concept.title, style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.Bold)
                    if (!expanded) {
                        Text(item.concept.plain, maxLines = 2, overflow = TextOverflow.Ellipsis, style = MaterialTheme.typography.bodyMedium)
                    }
                }
                IconButton(onClick = { onToggleKnown(item.concept.id, !known) }) {
                    if (known) Icon(Icons.Filled.CheckCircle, "Known", tint = MaterialTheme.colorScheme.primary)
                    else Icon(Icons.Outlined.CheckCircle, "Mark Known")
                }
            }
            AnimatedVisibility(visible = expanded) {
                Column(Modifier.padding(top = 8.dp)) {
                    Text(item.concept.plain, style = MaterialTheme.typography.bodyMedium)
                    Spacer(Modifier.height(8.dp))
                    Text("Why?", fontWeight = FontWeight.Bold)
                    Text(item.concept.why, style = MaterialTheme.typography.bodyMedium)
                    Spacer(Modifier.height(8.dp))
                    Text("How?", fontWeight = FontWeight.Bold)
                    item.concept.how.forEach {
                        Text("â€¢ $it", style = MaterialTheme.typography.bodyMedium)
                    }
                    if (item.concept.tryCmd != null) {
                        Spacer(Modifier.height(8.dp))
                        Text("Try it:", fontWeight = FontWeight.Bold)
                        Surface(color = MaterialTheme.colorScheme.surface, shape = RoundedCornerShape(4.dp)) {
                            Text(item.concept.tryCmd, modifier = Modifier.padding(8.dp), style = MaterialTheme.typography.bodySmall)
                        }
                    }
                }
            }
        }
    }
}

@Composable
private fun ConceptResultCard(item: ConceptWithProgress, onClick: () -> Unit) {
    Card(
        modifier = Modifier.fillMaxWidth().clickable { onClick() },
        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant),
        shape = RoundedCornerShape(12.dp)
    ) {
        Row(
            modifier = Modifier.padding(16.dp).fillMaxWidth(),
            horizontalArrangement = Arrangement.SpaceBetween,
            verticalAlignment = Alignment.CenterVertically
        ) {
            Column(Modifier.weight(1f)) {
                Text(item.concept.title, style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.SemiBold)
                Text(
                    item.concept.plain,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant
                )
            }
        }
    }
}