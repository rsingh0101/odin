package com.example.odin.ui

import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color

private val Dark = darkColorScheme(
    primary = Color(0xFFDBA743), onPrimary = Color(0xFF1A1306),
    background = Color(0xFF111218), surface = Color(0xFF191B23),
    surfaceVariant = Color(0xFF20232D), onBackground = Color(0xFFE9E5D9), onSurface = Color(0xFFE9E5D9),
)
private val Light = lightColorScheme(
    primary = Color(0xFF9C5A14), onPrimary = Color(0xFFFFF8EA),
    background = Color(0xFFF2EEE4), surface = Color(0xFFFAF7EF),
    surfaceVariant = Color(0xFFEBE5D4), onBackground = Color(0xFF1D1C22), onSurface = Color(0xFF1D1C22),
)

@Composable
fun OdinTheme(content: @Composable () -> Unit) {
    MaterialTheme(colorScheme = if (isSystemInDarkTheme()) Dark else Light, content = content)
}