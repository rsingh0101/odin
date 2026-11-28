package io.github.rsingh0101.odin.ui

import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.ReadOnlyComposable
import androidx.compose.ui.graphics.Color

object OdinSemanticColors {
    val infoBlueLight = Color(0xFF1565C0)
    val infoBlueDark = Color(0xFF64B5F6)

    val successGreenLight = Color(0xFF2E7D32)
    val successGreenDark = Color(0xFF81C784)

    val cautionAmberLight = Color(0xFFE65100)
    val cautionAmberDark = Color(0xFFFFB74D)

    val dangerRedLight = Color(0xFFC62828)
    val dangerRedDark = Color(0xFFE57373)

    val accentVioletLight = Color(0xFF7B1FA2)
    val accentVioletDark = Color(0xFFBA68C8)

    val infoBlue: Color
        @Composable
        @ReadOnlyComposable
        get() = if (isSystemInDarkTheme()) infoBlueDark else infoBlueLight

    val successGreen: Color
        @Composable
        @ReadOnlyComposable
        get() = if (isSystemInDarkTheme()) successGreenDark else successGreenLight

    val cautionAmber: Color
        @Composable
        @ReadOnlyComposable
        get() = if (isSystemInDarkTheme()) cautionAmberDark else cautionAmberLight

    val dangerRed: Color
        @Composable
        @ReadOnlyComposable
        get() = if (isSystemInDarkTheme()) dangerRedDark else dangerRedLight

    val accentViolet: Color
        @Composable
        @ReadOnlyComposable
        get() = if (isSystemInDarkTheme()) accentVioletDark else accentVioletLight
}

private val Dark = darkColorScheme(
    primary = Color(0xFFDBA743), onPrimary = Color(0xFF1A1306),
    primaryContainer = Color(0xFF322610), onPrimaryContainer = Color(0xFFFBE4B6),
    secondary = Color(0xFF81C784), onSecondary = Color(0xFF0C240E),
    background = Color(0xFF111218), surface = Color(0xFF191B23),
    surfaceVariant = Color(0xFF20232D), onBackground = Color(0xFFE9E5D9), onSurface = Color(0xFFE9E5D9),
    onSurfaceVariant = Color(0xFFBAC3D0)
)
private val Light = lightColorScheme(
    primary = Color(0xFF9C5A14), onPrimary = Color(0xFFFFF8EA),
    primaryContainer = Color(0xFFFDECD4), onPrimaryContainer = Color(0xFF4C2700),
    secondary = Color(0xFF2E7D32), onSecondary = Color(0xFFFFFFFF),
    background = Color(0xFFF2EEE4), surface = Color(0xFFFAF7EF),
    surfaceVariant = Color(0xFFEBE5D4), onBackground = Color(0xFF1D1C22), onSurface = Color(0xFF1D1C22),
    onSurfaceVariant = Color(0xFF555045)
)

@Composable
fun OdinTheme(content: @Composable () -> Unit) {
    MaterialTheme(colorScheme = if (isSystemInDarkTheme()) Dark else Light, content = content)
}
