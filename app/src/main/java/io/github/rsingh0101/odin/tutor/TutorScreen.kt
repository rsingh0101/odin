package io.github.rsingh0101.odin.tutor

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.imePadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.foundation.text.selection.SelectionContainer
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Send
import androidx.compose.material.icons.filled.Stop
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.Button
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import io.github.rsingh0101.odin.core.ai.AiRouter
import io.github.rsingh0101.odin.core.ai.Prompts
import io.github.rsingh0101.odin.core.database.ChatDao
import io.github.rsingh0101.odin.core.database.CurriculumRepository
import io.github.rsingh0101.odin.core.database.UpdatesDao
import io.github.rsingh0101.odin.core.database.ConversationEntity
import io.github.rsingh0101.odin.core.database.MessageEntity
import io.github.rsingh0101.odin.core.database.DraftConceptEntity
import io.github.rsingh0101.odin.core.model.AiMessage
import io.github.rsingh0101.odin.core.model.AiRequest
import io.github.rsingh0101.odin.core.model.Role
import io.github.rsingh0101.odin.core.database.HandbookRepository
import dagger.hilt.android.lifecycle.HiltViewModel
import java.util.UUID
import javax.inject.Inject
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Job
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch

data class ChatUi(
    val conversationId: String = UUID.randomUUID().toString(),
    val messages: List<AiMessage> = emptyList(),
    val streaming: Boolean = false,
    val error: String? = null,
    val matchedConcepts: List<String> = emptyList(),
    val notInHandbook: Boolean = false,
    val canSaveDraft: Boolean = false,
    val lastUserQuery: String = ""
)

@HiltViewModel
class TutorViewModel @Inject constructor(
    private val router: AiRouter,
    private val chatDao: ChatDao,
    private val curriculumRepository: CurriculumRepository,
    private val handbookRepository: HandbookRepository,
    private val updatesDao: UpdatesDao
) : ViewModel() {
    private val _ui = MutableStateFlow(ChatUi())
    val ui: StateFlow<ChatUi> = _ui.asStateFlow()
    private var job: Job? = null
    private var hasSavedConversation = false

    fun stop() { job?.cancel() }

    fun send(text: String) {
        if (text.isBlank() || _ui.value.streaming) return

        val history = _ui.value.messages + AiMessage(Role.USER, text.trim())

        _ui.update { it.copy(
            messages = history + AiMessage(Role.ASSISTANT, ""),
            streaming = true,
            error = null,
            lastUserQuery = text
        ) }

        job = viewModelScope.launch {
            try {
                val topConcepts = curriculumRepository.getTopConceptsForQuery(text)
                val topSections = handbookRepository.searchSections(text).first().take(3)
                val topHandbookBlocks = handbookRepository.searchBlocks(text).first().take(4)

                val matchedTitles = mutableListOf<String>()
                topConcepts.forEach { matchedTitles.add(it.title) }
                topSections.forEach { matchedTitles.add("${it.sectionNumber} ${it.title}") }
                topHandbookBlocks.forEach { it.title?.let { t -> matchedTitles.add(t) } }

                val notInHandbook = topConcepts.isEmpty() && topSections.isEmpty() && topHandbookBlocks.isEmpty()
                val contextText = if (notInHandbook) {
                    "No relevant handbook sections or concepts found."
                } else {
                    buildString {
                        if (topConcepts.isNotEmpty()) {
                            append("Core Concepts:\n")
                            append(topConcepts.joinToString("\n\n") { "Concept: ${it.title}\nDetails: ${it.plain}" })
                        }
                        if (topSections.isNotEmpty()) {
                            if (isNotEmpty()) append("\n\n")
                            append("Matched Handbook Sections:\n")
                            append(topSections.joinToString("\n\n") { "Section ${it.sectionNumber} [${it.title}] (Source Document: ${it.sourceDocument}, Page ${it.sourcePage})" })
                        }
                        if (topHandbookBlocks.isNotEmpty()) {
                            if (isNotEmpty()) append("\n\n")
                            append("Matched Handbook Learning Content Blocks:\n")
                            val blockStrings = topHandbookBlocks.map { blk ->
                                val sec = handbookRepository.getSectionWithBlocksOnce(blk.sectionId)?.section
                                val refStr = if (sec != null) " (Source Document: ${sec.sourceDocument}, Section ${sec.sectionNumber}, Page ${sec.sourcePage})" else ""
                                "Block [${blk.blockType}] '${blk.title ?: ""}'$refStr:\n${blk.content}"
                            }
                            append(blockStrings.joinToString("\n\n"))
                        }
                    }
                }

                _ui.update { it.copy(
                    matchedConcepts = matchedTitles.distinct(),
                    notInHandbook = notInHandbook,
                    canSaveDraft = notInHandbook
                ) }

                if (!hasSavedConversation) {
                    chatDao.insertConversation(
                        ConversationEntity(
                            id = _ui.value.conversationId,
                            title = text.take(30),
                            startedAt = System.currentTimeMillis(),
                            contextDomain = null,
                            contextTopic = null
                        )
                    )
                    hasSavedConversation = true
                }

                chatDao.insertMessage(
                    MessageEntity(
                        id = UUID.randomUUID().toString(),
                        conversationId = _ui.value.conversationId,
                        role = "USER",
                        text = text.trim(),
                        timestamp = System.currentTimeMillis()
                    )
                )

                router.stream(AiRequest(Prompts.system(contextText), history)).collect { chunk ->
                    _ui.update { s ->
                        val m = s.messages.toMutableList()
                        m[m.lastIndex] = m.last().copy(text = m.last().text + chunk)
                        s.copy(messages = m)
                    }
                }

                chatDao.insertMessage(
                    MessageEntity(
                        id = UUID.randomUUID().toString(),
                        conversationId = _ui.value.conversationId,
                        role = "ASSISTANT",
                        text = _ui.value.messages.last().text,
                        timestamp = System.currentTimeMillis()
                    )
                )
            } catch (e: CancellationException) {
                throw e
            } catch (e: Exception) {
                _ui.update { it.copy(error = e.message ?: "Request failed") }
            } finally {
                _ui.update { it.copy(streaming = false) }
            }
        }
    }

    fun saveDraft() {
        val state = _ui.value
        if (state.canSaveDraft && state.lastUserQuery.isNotBlank()) {
            viewModelScope.launch {
                val draftText = state.messages.lastOrNull { it.role == Role.ASSISTANT }?.text ?: ""
                updatesDao.insertDraft(
                    DraftConceptEntity(
                        stackId = "unknown",
                        title = state.lastUserQuery.take(50),
                        plain = draftText
                    )
                )
                _ui.update { it.copy(canSaveDraft = false) }
            }
        }
    }
}

@Composable
fun TutorScreen(vm: TutorViewModel, initialContext: String? = null) {
    val ui by vm.ui.collectAsState()
    var input by remember { mutableStateOf("") }
    val listState = rememberLazyListState()

    LaunchedEffect(ui.messages.size, ui.messages.lastOrNull()?.text?.length) {
        if (ui.messages.isNotEmpty()) listState.scrollToItem(ui.messages.lastIndex)
    }
    
    // Automatically send initial context if provided
    LaunchedEffect(initialContext) {
        if (!initialContext.isNullOrBlank() && ui.messages.isEmpty()) {
            vm.send(initialContext)
        }
    }

    Column(Modifier.fillMaxSize().imePadding()) {
        if (ui.matchedConcepts.isNotEmpty()) {
            Surface(
                color = MaterialTheme.colorScheme.surfaceVariant,
                modifier = Modifier.fillMaxWidth().padding(8.dp),
                shape = MaterialTheme.shapes.small
            ) {
                Text(
                    text = "Referencing: ${ui.matchedConcepts.joinToString()}",
                    modifier = Modifier.padding(8.dp),
                    style = MaterialTheme.typography.labelMedium
                )
            }
        } else if (ui.notInHandbook && ui.messages.isNotEmpty()) {
            Surface(
                color = MaterialTheme.colorScheme.errorContainer,
                modifier = Modifier.fillMaxWidth().padding(8.dp),
                shape = MaterialTheme.shapes.small
            ) {
                Row(
                    modifier = Modifier.padding(8.dp),
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    Text(
                        text = "Not in handbook",
                        style = MaterialTheme.typography.labelMedium,
                        color = MaterialTheme.colorScheme.onErrorContainer,
                        modifier = Modifier.weight(1f)
                    )
                    if (ui.canSaveDraft && !ui.streaming) {
                        Button(onClick = { vm.saveDraft() }) {
                            Text("Save Draft")
                        }
                    }
                }
            }
        }

        LazyColumn(
            Modifier.weight(1f).fillMaxWidth(), state = listState,
            contentPadding = PaddingValues(16.dp), verticalArrangement = Arrangement.spacedBy(16.dp),
        ) {
            if (ui.messages.isEmpty()) item {
                Text(
                    "Ask anything about DevOps, cloud native, or programming. I'll search the handbook.",
                    color = MaterialTheme.colorScheme.onSurface.copy(alpha = .7f)
                )
            }
            items(ui.messages) { m ->
                val mine = m.role == Role.USER
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = if (mine) Arrangement.End else Arrangement.Start
                ) {
                    Surface(
                        color = if (mine) MaterialTheme.colorScheme.primaryContainer else MaterialTheme.colorScheme.surfaceVariant,
                        shape = MaterialTheme.shapes.medium,
                        modifier = Modifier.fillMaxWidth(if (mine) .85f else 0.95f),
                    ) {
                        SelectionContainer {
                            Text(m.text.ifEmpty { "..." }, Modifier.padding(12.dp))
                        }
                    }
                }
            }
            if (ui.streaming && ui.messages.lastOrNull()?.text?.isEmpty() == true) {
                item {
                    CircularProgressIndicator(modifier = Modifier.padding(16.dp))
                }
            }
        }

        ui.error?.let { Text(it, color = MaterialTheme.colorScheme.error, modifier = Modifier.padding(horizontal = 16.dp)) }

        Row(Modifier.fillMaxWidth().padding(12.dp), verticalAlignment = Alignment.CenterVertically) {
            OutlinedTextField(
                value = input, onValueChange = { input = it }, modifier = Modifier.weight(1f),
                placeholder = { Text("Ask a question...") }, maxLines = 4,
            )
            IconButton(onClick = { if (ui.streaming) vm.stop() else { vm.send(input); input = "" } }) {
                Icon(if (ui.streaming) Icons.Filled.Stop else Icons.Filled.Send, contentDescription = if (ui.streaming) "Stop" else "Send")
            }
        }
    }
}