package com.example.odin.library

import android.widget.Toast
import androidx.compose.animation.AnimatedVisibility
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.*
import androidx.compose.material.icons.outlined.CheckCircle
import androidx.compose.material.icons.outlined.HelpOutline
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.platform.LocalClipboardManager
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.AnnotatedString
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.hilt.navigation.compose.hiltViewModel
import com.example.odin.core.database.ConceptWithProgress
import com.example.odin.core.database.StackEntity
import com.example.odin.ui.OdinSemanticColors

private data class TechnologyVisual(
    val icon: ImageVector,
    val accentColor: Color
)

private fun getTechnologyVisual(stackId: String): TechnologyVisual {
    return when (stackId.lowercase()) {
        "linux" -> TechnologyVisual(Icons.Default.Terminal, Color(0xFFE65100))
        "git" -> TechnologyVisual(Icons.Default.AccountTree, Color(0xFFF4511E))
        "python" -> TechnologyVisual(Icons.Default.Code, Color(0xFF0288D1))
        "go" -> TechnologyVisual(Icons.Default.Speed, Color(0xFF00ACC1))
        "aws" -> TechnologyVisual(Icons.Default.Cloud, Color(0xFFFF8F00))
        "gcp" -> TechnologyVisual(Icons.Default.CloudQueue, Color(0xFF1E88E5))
        "kubernetes" -> TechnologyVisual(Icons.Default.Hub, Color(0xFF3949AB))
        "security" -> TechnologyVisual(Icons.Default.Shield, Color(0xFFE53935))
        else -> TechnologyVisual(Icons.Default.MenuBook, Color(0xFF9C5A14))
    }
}

private fun getTierName(tier: Int): String {
    return when (tier) {
        1 -> "Core"
        2 -> "Useful"
        3 -> "Advanced"
        else -> "Tier $tier"
    }
}

@Composable
private fun getTierAccentColor(tier: Int): Color {
    return when (tier) {
        1 -> OdinSemanticColors.infoBlue
        2 -> OdinSemanticColors.successGreen
        3 -> OdinSemanticColors.accentViolet
        else -> MaterialTheme.colorScheme.primary
    }
}

@Composable
fun LibraryScreen(
    viewModel: LibraryViewModel = hiltViewModel(),
    onConceptClick: (String) -> Unit = {}
) {
    val searchQuery by viewModel.searchQuery.collectAsState()
    val searchResults by viewModel.searchResults.collectAsState()
    val stacks by viewModel.stacks.collectAsState()
    val conceptCounts by viewModel.conceptCounts.collectAsState()
    val selectedStackId by viewModel.selectedStackId.collectAsState()
    val selectedTier by viewModel.selectedTier.collectAsState()
    val conceptsForSelectedStack by viewModel.conceptsForSelectedStack.collectAsState()
    val selectedConceptWithProgress by viewModel.selectedConceptWithProgress.collectAsState()

    if (selectedConceptWithProgress != null) {
        LessonReaderScreen(
            item = selectedConceptWithProgress!!,
            onBack = { viewModel.onConceptSelected(null) },
            onToggleKnown = { id, known -> viewModel.toggleKnown(id, known) },
            onRelatedClick = { id -> viewModel.onConceptSelected(id); onConceptClick(id) }
        )
    } else if (selectedStackId != null) {
        StackDetailScreen(
            stack = stacks.firstOrNull { it.id == selectedStackId },
            concepts = conceptsForSelectedStack,
            selectedTier = selectedTier,
            onTierSelected = { viewModel.onTierSelected(it) },
            onBack = { viewModel.onStackSelected(null) },
            onConceptClick = { id -> viewModel.onConceptSelected(id); onConceptClick(id) },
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
                            ConceptResultCard(
                                item = item,
                                onClick = {
                                    viewModel.onConceptSelected(item.concept.id)
                                    onConceptClick(item.concept.id)
                                }
                            )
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
                            text = "Technologies",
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
                                        val count = conceptCounts[stack.id] ?: 0
                                        TechnologyCard(
                                            stack = stack,
                                            conceptCount = count,
                                            onClick = { viewModel.onStackSelected(stack.id) },
                                            modifier = Modifier.weight(1f)
                                        )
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

@Composable
private fun TechnologyCard(
    stack: StackEntity,
    conceptCount: Int,
    onClick: () -> Unit,
    modifier: Modifier = Modifier
) {
    val visual = getTechnologyVisual(stack.id)

    Card(
        modifier = modifier
            .clickable { onClick() },
        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant),
        shape = RoundedCornerShape(16.dp)
    ) {
        Column(Modifier.padding(16.dp)) {
            Row(
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.SpaceBetween,
                modifier = Modifier.fillMaxWidth()
            ) {
                Box(
                    modifier = Modifier
                        .size(40.dp)
                        .clip(CircleShape)
                        .background(visual.accentColor.copy(alpha = 0.15f)),
                    contentAlignment = Alignment.Center
                ) {
                    Icon(
                        visual.icon,
                        contentDescription = stack.title,
                        tint = visual.accentColor,
                        modifier = Modifier.size(22.dp)
                    )
                }

                if (conceptCount > 0) {
                    Surface(
                        color = MaterialTheme.colorScheme.surface,
                        shape = RoundedCornerShape(12.dp)
                    ) {
                        Text(
                            text = "$conceptCount",
                            style = MaterialTheme.typography.labelSmall,
                            fontWeight = FontWeight.Bold,
                            color = MaterialTheme.colorScheme.primary,
                            modifier = Modifier.padding(horizontal = 8.dp, vertical = 4.dp)
                        )
                    }
                }
            }

            Spacer(Modifier.height(12.dp))

            Text(
                text = stack.title,
                style = MaterialTheme.typography.titleMedium,
                fontWeight = FontWeight.Bold,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis
            )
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
    onConceptClick: (String) -> Unit,
    onToggleKnown: (String, Boolean) -> Unit
) {
    if (stack == null) return

    val tier1Count = concepts.count { it.concept.tier == 1 }
    val tier2Count = concepts.count { it.concept.tier == 2 }
    val tier3Count = concepts.count { it.concept.tier == 3 }
    val totalCount = concepts.size

    Column(Modifier.fillMaxSize()) {
        TopAppBar(
            title = {
                Text(
                    stack.title,
                    fontWeight = FontWeight.Bold
                )
            },
            navigationIcon = {
                IconButton(onClick = onBack) {
                    Icon(Icons.Default.ArrowBack, contentDescription = "Back")
                }
            }
        )

        ScrollableTabRow(
            selectedTabIndex = when (selectedTier) {
                1 -> 0
                2 -> 1
                3 -> 2
                else -> 3
            },
            edgePadding = 16.dp
        ) {
            Tab(
                selected = selectedTier == 1,
                onClick = { onTierSelected(1) },
                text = { Text("Core ($tier1Count)") }
            )
            Tab(
                selected = selectedTier == 2,
                onClick = { onTierSelected(2) },
                text = { Text("Useful ($tier2Count)") }
            )
            Tab(
                selected = selectedTier == 3,
                onClick = { onTierSelected(3) },
                text = { Text("Advanced ($tier3Count)") }
            )
            Tab(
                selected = selectedTier == null,
                onClick = { onTierSelected(null) },
                text = { Text("All ($totalCount)") }
            )
        }

        val displayConcepts = if (selectedTier == null) concepts else concepts.filter { it.concept.tier == selectedTier }

        LazyColumn(
            contentPadding = PaddingValues(16.dp),
            verticalArrangement = Arrangement.spacedBy(10.dp)
        ) {
            items(displayConcepts) { item ->
                ConceptCard(
                    item = item,
                    onClick = { onConceptClick(item.concept.id) },
                    onToggleKnown = onToggleKnown
                )
            }
        }
    }
}

@Composable
fun ConceptCard(
    item: ConceptWithProgress,
    onClick: () -> Unit,
    onToggleKnown: (String, Boolean) -> Unit
) {
    val known = item.progress?.known == true
    val tierColor = getTierAccentColor(item.concept.tier)

    Card(
        modifier = Modifier
            .fillMaxWidth()
            .clickable { onClick() },
        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant),
        shape = RoundedCornerShape(12.dp)
    ) {
        Row(
            modifier = Modifier
                .padding(horizontal = 16.dp, vertical = 14.dp)
                .fillMaxWidth(),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.SpaceBetween
        ) {
            Row(
                modifier = Modifier.weight(1f),
                verticalAlignment = Alignment.CenterVertically
            ) {
                Surface(
                    color = tierColor.copy(alpha = 0.15f),
                    shape = RoundedCornerShape(6.dp),
                    modifier = Modifier.padding(end = 12.dp)
                ) {
                    Text(
                        text = getTierName(item.concept.tier),
                        style = MaterialTheme.typography.labelSmall,
                        fontWeight = FontWeight.Bold,
                        color = tierColor,
                        modifier = Modifier.padding(horizontal = 8.dp, vertical = 4.dp)
                    )
                }

                Text(
                    text = item.concept.title,
                    style = MaterialTheme.typography.titleMedium,
                    fontWeight = FontWeight.SemiBold,
                    maxLines = 2,
                    overflow = TextOverflow.Ellipsis
                )
            }

            IconButton(
                onClick = { onToggleKnown(item.concept.id, !known) }
            ) {
                if (known) {
                    Icon(
                        Icons.Filled.CheckCircle,
                        contentDescription = "Known",
                        tint = MaterialTheme.colorScheme.primary
                    )
                } else {
                    Icon(
                        Icons.Outlined.CheckCircle,
                        contentDescription = "Mark Known",
                        tint = MaterialTheme.colorScheme.onSurfaceVariant
                    )
                }
            }
        }
    }
}

@Composable
private fun ConceptResultCard(
    item: ConceptWithProgress,
    onClick: () -> Unit
) {
    val tierColor = getTierAccentColor(item.concept.tier)

    Card(
        modifier = Modifier
            .fillMaxWidth()
            .clickable { onClick() },
        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant),
        shape = RoundedCornerShape(12.dp)
    ) {
        Row(
            modifier = Modifier
                .padding(16.dp)
                .fillMaxWidth(),
            horizontalArrangement = Arrangement.SpaceBetween,
            verticalAlignment = Alignment.CenterVertically
        ) {
            Column(Modifier.weight(1f)) {
                Text(
                    text = item.concept.title,
                    style = MaterialTheme.typography.titleMedium,
                    fontWeight = FontWeight.SemiBold
                )

                Spacer(Modifier.height(4.dp))

                Row(verticalAlignment = Alignment.CenterVertically) {
                    Surface(
                        color = MaterialTheme.colorScheme.surface,
                        shape = RoundedCornerShape(6.dp)
                    ) {
                        Text(
                            text = item.concept.stackId.uppercase(),
                            style = MaterialTheme.typography.labelSmall,
                            fontWeight = FontWeight.Bold,
                            color = MaterialTheme.colorScheme.primary,
                            modifier = Modifier.padding(horizontal = 6.dp, vertical = 2.dp)
                        )
                    }

                    Spacer(Modifier.width(6.dp))

                    Surface(
                        color = tierColor.copy(alpha = 0.15f),
                        shape = RoundedCornerShape(6.dp)
                    ) {
                        Text(
                            text = getTierName(item.concept.tier),
                            style = MaterialTheme.typography.labelSmall,
                            fontWeight = FontWeight.Bold,
                            color = tierColor,
                            modifier = Modifier.padding(horizontal = 6.dp, vertical = 2.dp)
                        )
                    }
                }
            }
        }
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun LessonReaderScreen(
    item: ConceptWithProgress,
    onBack: () -> Unit,
    onToggleKnown: (String, Boolean) -> Unit,
    onRelatedClick: (String) -> Unit
) {
    val known = item.progress?.known == true
    val context = LocalContext.current
    val clipboardManager = LocalClipboardManager.current
    val tierColor = getTierAccentColor(item.concept.tier)

    Column(Modifier.fillMaxSize()) {
        TopAppBar(
            title = {
                Text(
                    text = item.concept.stackId.uppercase(),
                    style = MaterialTheme.typography.titleMedium,
                    fontWeight = FontWeight.Bold
                )
            },
            navigationIcon = {
                IconButton(onClick = onBack) {
                    Icon(Icons.Default.ArrowBack, contentDescription = "Back")
                }
            },
            actions = {
                IconButton(onClick = { onToggleKnown(item.concept.id, !known) }) {
                    if (known) {
                        Icon(
                            Icons.Filled.CheckCircle,
                            contentDescription = "Known",
                            tint = MaterialTheme.colorScheme.primary
                        )
                    } else {
                        Icon(
                            Icons.Outlined.CheckCircle,
                            contentDescription = "Mark Known",
                            tint = MaterialTheme.colorScheme.onSurfaceVariant
                        )
                    }
                }
            }
        )

        LazyColumn(
            modifier = Modifier.fillMaxSize(),
            contentPadding = PaddingValues(16.dp),
            verticalArrangement = Arrangement.spacedBy(20.dp)
        ) {
            item {
                Column {
                    Row(
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.spacedBy(8.dp)
                    ) {
                        Surface(
                            color = MaterialTheme.colorScheme.primaryContainer,
                            shape = RoundedCornerShape(8.dp)
                        ) {
                            Text(
                                text = item.concept.stackId.uppercase(),
                                style = MaterialTheme.typography.labelMedium,
                                fontWeight = FontWeight.Bold,
                                color = MaterialTheme.colorScheme.onPrimaryContainer,
                                modifier = Modifier.padding(horizontal = 10.dp, vertical = 4.dp)
                            )
                        }

                        Surface(
                            color = tierColor.copy(alpha = 0.15f),
                            shape = RoundedCornerShape(8.dp)
                        ) {
                            Text(
                                text = "Tier ${item.concept.tier} • ${getTierName(item.concept.tier)}",
                                style = MaterialTheme.typography.labelMedium,
                                fontWeight = FontWeight.Bold,
                                color = tierColor,
                                modifier = Modifier.padding(horizontal = 10.dp, vertical = 4.dp)
                            )
                        }
                    }

                    Spacer(Modifier.height(12.dp))

                    Text(
                        text = item.concept.title,
                        style = MaterialTheme.typography.headlineSmall,
                        fontWeight = FontWeight.Bold,
                        color = MaterialTheme.colorScheme.onBackground
                    )
                }
            }

            // Section 1: Overview
            item {
                Card(
                    modifier = Modifier.fillMaxWidth(),
                    colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant),
                    shape = RoundedCornerShape(16.dp)
                ) {
                    Column(Modifier.padding(16.dp)) {
                        Row(
                            verticalAlignment = Alignment.CenterVertically,
                            modifier = Modifier.padding(bottom = 8.dp)
                        ) {
                            Icon(
                                Icons.Default.Info,
                                contentDescription = null,
                                tint = OdinSemanticColors.infoBlue,
                                modifier = Modifier.size(20.dp)
                            )
                            Spacer(Modifier.width(8.dp))
                            Text(
                                text = "Concept Overview",
                                style = MaterialTheme.typography.titleMedium,
                                fontWeight = FontWeight.Bold,
                                color = OdinSemanticColors.infoBlue
                            )
                        }
                        Text(
                            text = item.concept.plain,
                            style = MaterialTheme.typography.bodyLarge,
                            color = MaterialTheme.colorScheme.onSurface
                        )
                    }
                }
            }

            // Section 2: How it works & why
            item {
                Card(
                    modifier = Modifier.fillMaxWidth(),
                    colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant),
                    shape = RoundedCornerShape(16.dp)
                ) {
                    Column(Modifier.padding(16.dp)) {
                        Row(
                            verticalAlignment = Alignment.CenterVertically,
                            modifier = Modifier.padding(bottom = 8.dp)
                        ) {
                            Icon(
                                Icons.Default.Psychology,
                                contentDescription = null,
                                tint = OdinSemanticColors.infoBlue,
                                modifier = Modifier.size(20.dp)
                            )
                            Spacer(Modifier.width(8.dp))
                            Text(
                                text = "How It Works",
                                style = MaterialTheme.typography.titleMedium,
                                fontWeight = FontWeight.Bold,
                                color = OdinSemanticColors.infoBlue
                            )
                        }

                        Text(
                            text = item.concept.why,
                            style = MaterialTheme.typography.bodyMedium,
                            fontWeight = FontWeight.Medium,
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                            modifier = Modifier.padding(bottom = 12.dp)
                        )

                        if (item.concept.how.isNotEmpty()) {
                            Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                                item.concept.how.forEach { step ->
                                    Row(
                                        verticalAlignment = Alignment.Top,
                                        modifier = Modifier.fillMaxWidth()
                                    ) {
                                        Text(
                                            text = "• ",
                                            style = MaterialTheme.typography.bodyMedium,
                                            fontWeight = FontWeight.Bold,
                                            color = OdinSemanticColors.infoBlue
                                        )
                                        Text(
                                            text = step,
                                            style = MaterialTheme.typography.bodyMedium,
                                            color = MaterialTheme.colorScheme.onSurface
                                        )
                                    }
                                }
                            }
                        }
                    }
                }
            }

            // Section 3: Practical Example / Try Command (if non-empty)
            if (item.concept.tryCmd != null && item.concept.tryCmd.isNotBlank()) {
                item {
                    Card(
                        modifier = Modifier.fillMaxWidth(),
                        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant),
                        shape = RoundedCornerShape(16.dp)
                    ) {
                        Column(Modifier.padding(16.dp)) {
                            Row(
                                verticalAlignment = Alignment.CenterVertically,
                                horizontalArrangement = Arrangement.SpaceBetween,
                                modifier = Modifier.fillMaxWidth().padding(bottom = 8.dp)
                            ) {
                                Row(verticalAlignment = Alignment.CenterVertically) {
                                    Icon(
                                        Icons.Default.Terminal,
                                        contentDescription = null,
                                        tint = OdinSemanticColors.successGreen,
                                        modifier = Modifier.size(20.dp)
                                    )
                                    Spacer(Modifier.width(8.dp))
                                    Text(
                                        text = "Practical Example",
                                        style = MaterialTheme.typography.titleMedium,
                                        fontWeight = FontWeight.Bold,
                                        color = OdinSemanticColors.successGreen
                                    )
                                }

                                IconButton(
                                    onClick = {
                                        clipboardManager.setText(AnnotatedString(item.concept.tryCmd))
                                        Toast.makeText(context, "Command copied to clipboard", Toast.LENGTH_SHORT).show()
                                    },
                                    modifier = Modifier.size(32.dp)
                                ) {
                                    Icon(
                                        Icons.Default.ContentCopy,
                                        contentDescription = "Copy command",
                                        tint = OdinSemanticColors.successGreen,
                                        modifier = Modifier.size(18.dp)
                                    )
                                }
                            }

                            Surface(
                                color = MaterialTheme.colorScheme.surface,
                                shape = RoundedCornerShape(8.dp),
                                modifier = Modifier.fillMaxWidth()
                            ) {
                                Text(
                                    text = item.concept.tryCmd,
                                    modifier = Modifier.padding(12.dp),
                                    style = MaterialTheme.typography.bodySmall.copy(fontFamily = FontFamily.Monospace),
                                    color = MaterialTheme.colorScheme.onSurface
                                )
                            }
                        }
                    }
                }
            }

            // Section 4: Operational Cautions / Gotchas (if non-empty)
            if (item.concept.gotchas.isNotEmpty()) {
                item {
                    Card(
                        modifier = Modifier.fillMaxWidth(),
                        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant),
                        shape = RoundedCornerShape(16.dp)
                    ) {
                        Column(Modifier.padding(16.dp)) {
                            Row(
                                verticalAlignment = Alignment.CenterVertically,
                                modifier = Modifier.padding(bottom = 8.dp)
                            ) {
                                Icon(
                                    Icons.Default.Warning,
                                    contentDescription = null,
                                    tint = OdinSemanticColors.cautionAmber,
                                    modifier = Modifier.size(20.dp)
                                )
                                Spacer(Modifier.width(8.dp))
                                Text(
                                    text = "Important Cautions",
                                    style = MaterialTheme.typography.titleMedium,
                                    fontWeight = FontWeight.Bold,
                                    color = OdinSemanticColors.cautionAmber
                                )
                            }

                            Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                                item.concept.gotchas.forEach { gotcha ->
                                    Row(
                                        verticalAlignment = Alignment.Top,
                                        modifier = Modifier.fillMaxWidth()
                                    ) {
                                        Text(
                                            text = "• ",
                                            style = MaterialTheme.typography.bodyMedium,
                                            fontWeight = FontWeight.Bold,
                                            color = OdinSemanticColors.cautionAmber
                                        )
                                        Text(
                                            text = gotcha,
                                            style = MaterialTheme.typography.bodyMedium,
                                            color = MaterialTheme.colorScheme.onSurface
                                        )
                                    }
                                }
                            }
                        }
                    }
                }
            }

            // Section 5: Knowledge Check (if non-empty)
            if (item.concept.checkQ.isNotBlank()) {
                item {
                    var showAnswer by remember { mutableStateOf(false) }

                    Card(
                        modifier = Modifier.fillMaxWidth(),
                        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant),
                        shape = RoundedCornerShape(16.dp)
                    ) {
                        Column(Modifier.padding(16.dp)) {
                            Row(
                                verticalAlignment = Alignment.CenterVertically,
                                modifier = Modifier.padding(bottom = 8.dp)
                            ) {
                                Icon(
                                    Icons.Default.Quiz,
                                    contentDescription = null,
                                    tint = OdinSemanticColors.accentViolet,
                                    modifier = Modifier.size(20.dp)
                                )
                                Spacer(Modifier.width(8.dp))
                                Text(
                                    text = "Knowledge Check",
                                    style = MaterialTheme.typography.titleMedium,
                                    fontWeight = FontWeight.Bold,
                                    color = OdinSemanticColors.accentViolet
                                )
                            }

                            Text(
                                text = item.concept.checkQ,
                                style = MaterialTheme.typography.bodyLarge,
                                fontWeight = FontWeight.SemiBold,
                                color = MaterialTheme.colorScheme.onSurface
                            )

                            Spacer(Modifier.height(12.dp))

                            OutlinedButton(
                                onClick = { showAnswer = !showAnswer },
                                shape = RoundedCornerShape(8.dp)
                            ) {
                                Icon(
                                    if (showAnswer) Icons.Default.Check else Icons.Outlined.HelpOutline,
                                    contentDescription = null,
                                    modifier = Modifier.size(16.dp)
                                )
                                Spacer(Modifier.width(6.dp))
                                Text(if (showAnswer) "Hide Answer" else "Reveal Answer")
                            }

                            AnimatedVisibility(visible = showAnswer) {
                                Surface(
                                    color = MaterialTheme.colorScheme.surface,
                                    shape = RoundedCornerShape(8.dp),
                                    modifier = Modifier
                                        .padding(top = 12.dp)
                                        .fillMaxWidth()
                                ) {
                                    Text(
                                        text = item.concept.checkA,
                                        style = MaterialTheme.typography.bodyMedium,
                                        color = MaterialTheme.colorScheme.onSurface,
                                        modifier = Modifier.padding(12.dp)
                                    )
                                }
                            }
                        }
                    }
                }
            }

            // Section 6: Related Concepts (if non-empty)
            if (item.concept.related.isNotEmpty()) {
                item {
                    Column {
                        Row(
                            verticalAlignment = Alignment.CenterVertically,
                            modifier = Modifier.padding(bottom = 8.dp)
                        ) {
                            Icon(
                                Icons.Default.Explore,
                                contentDescription = null,
                                tint = MaterialTheme.colorScheme.primary,
                                modifier = Modifier.size(20.dp)
                            )
                            Spacer(Modifier.width(8.dp))
                            Text(
                                text = "Related Concepts",
                                style = MaterialTheme.typography.titleMedium,
                                fontWeight = FontWeight.Bold,
                                color = MaterialTheme.colorScheme.primary
                            )
                        }

                        Row(
                            horizontalArrangement = Arrangement.spacedBy(8.dp),
                            modifier = Modifier.fillMaxWidth()
                        ) {
                            item.concept.related.forEach { relatedId ->
                                SuggestionChip(
                                    onClick = { onRelatedClick(relatedId) },
                                    label = { Text(relatedId, style = MaterialTheme.typography.labelMedium) },
                                    shape = RoundedCornerShape(8.dp)
                                )
                            }
                        }
                    }
                }
            }

            // Footer
            item {
                Spacer(Modifier.height(8.dp))
                Divider(color = MaterialTheme.colorScheme.outlineVariant)
                Spacer(Modifier.height(8.dp))
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.SpaceBetween,
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    Text(
                        text = "Pack: ${item.concept.stackId.uppercase()}",
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant
                    )

                    if (item.concept.volatile) {
                        Surface(
                            color = OdinSemanticColors.cautionAmber.copy(alpha = 0.15f),
                            shape = RoundedCornerShape(4.dp)
                        ) {
                            Text(
                                text = "Dynamic",
                                style = MaterialTheme.typography.labelSmall,
                                color = OdinSemanticColors.cautionAmber,
                                modifier = Modifier.padding(horizontal = 6.dp, vertical = 2.dp)
                            )
                        }
                    }
                }
            }
        }
    }
}
