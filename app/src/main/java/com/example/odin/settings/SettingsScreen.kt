package com.example.odin.settings

import androidx.compose.foundation.Image
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.FilterChip
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Slider
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.unit.dp
import com.example.odin.R
import com.example.odin.core.datastore.Settings
import com.example.odin.core.datastore.SettingsStore
import kotlinx.coroutines.launch

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun SettingsScreen(store: SettingsStore) {
    val saved by store.flow.collectAsState(initial = Settings())
    var d by remember(saved) { mutableStateOf(saved) }
    var note by remember { mutableStateOf("") }
    val scope = rememberCoroutineScope()
    Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Image(
                painter = painterResource(id = R.drawable.odin_viking_app_logo),
                contentDescription = "Odin Logo",
                contentScale = ContentScale.Crop,
                modifier = Modifier
                    .size(44.dp)
                    .clip(CircleShape)
            )
            Spacer(Modifier.width(12.dp))
            Column {
                Text(
                    text = "Odin Settings",
                    style = MaterialTheme.typography.headlineSmall,
                    fontWeight = FontWeight.Bold
                )
                Text(
                    text = "Configure AI Provider & App Preferences",
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant
                )
            }
        }
        Spacer(Modifier.height(4.dp))
        Text("AI provider", style = MaterialTheme.typography.titleMedium)
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            FilterChip(d.provider == "gemini", { d = d.copy(provider = "gemini") }, { Text("Gemini") })
            FilterChip(d.provider == "compat", { d = d.copy(provider = "compat") }, { Text("Custom endpoint") })
        }
        if (d.provider == "gemini") {
            OutlinedTextField(d.geminiKey, { d = d.copy(geminiKey = it) }, Modifier.fillMaxWidth(), label = { Text("Gemini API key") },
                visualTransformation = PasswordVisualTransformation(), singleLine = true)
            OutlinedTextField(d.geminiModel, { d = d.copy(geminiModel = it) }, Modifier.fillMaxWidth(), label = { Text("Model id") }, singleLine = true)
        } else {
            OutlinedTextField(d.compatBase, { d = d.copy(compatBase = it) }, Modifier.fillMaxWidth(), label = { Text("Base URL (ends before /chat/completions)") }, singleLine = true)
            OutlinedTextField(d.compatModel, { d = d.copy(compatModel = it) }, Modifier.fillMaxWidth(), label = { Text("Model") }, singleLine = true)
            OutlinedTextField(d.compatKey, { d = d.copy(compatKey = it) }, Modifier.fillMaxWidth(), label = { Text("API key (optional)") },
                visualTransformation = PasswordVisualTransformation(), singleLine = true)
        }
        Text("Read-aloud speed: ${"%.1f".format(d.ttsRate)}x", style = MaterialTheme.typography.titleMedium)
        Slider(d.ttsRate, { d = d.copy(ttsRate = it) }, valueRange = 0.5f..2f)
        Button(onClick = { scope.launch { store.save(d); note = "Saved" } }) { Text("Save") }
        if (note.isNotEmpty()) Text(note, style = MaterialTheme.typography.labelMedium)
        Text("Keys are stored on this device only. Create a key with a spend limit.", style = MaterialTheme.typography.bodySmall)
    }
}
