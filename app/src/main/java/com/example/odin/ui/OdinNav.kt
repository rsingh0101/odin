package com.example.odin.ui

import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Chat
import androidx.compose.material.icons.filled.Home
import androidx.compose.material.icons.filled.Insights
import androidx.compose.material.icons.filled.Settings
import androidx.compose.material3.Icon
import androidx.compose.material3.NavigationBar
import androidx.compose.material3.NavigationBarItem
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.platform.LocalContext
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.navigation.NavGraph.Companion.findStartDestination
import androidx.navigation.NavType
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.currentBackStackEntryAsState
import androidx.navigation.compose.rememberNavController
import androidx.navigation.navArgument
import com.example.odin.core.datastore.SettingsStore
import com.example.odin.core.tts.TtsEngine
import com.example.odin.home.HomeScreen
import com.example.odin.library.LibraryScreen
import com.example.odin.settings.SettingsScreen
import com.example.odin.tutor.TutorScreen
import com.example.odin.tutor.TutorViewModel
import dagger.hilt.android.EntryPointAccessors

private data class Tab(val route: String, val label: String, val icon: ImageVector)

private val TABS = listOf(
    Tab("library", "Handbook", Icons.Filled.Insights),
    Tab("home", "Daily Dose", Icons.Filled.Home),
    Tab("tutor", "Tutor", Icons.Filled.Chat),
    Tab("settings", "Settings", Icons.Filled.Settings),
)

@Composable
private fun getTtsEngine(): TtsEngine {
    val ctx = LocalContext.current
    val factory = EntryPointAccessors.fromApplication(ctx, AppEntryPoint::class.java)
    return factory.ttsEngine()
}

@Composable
private fun getSettingsStore(): SettingsStore {
    val ctx = LocalContext.current
    val factory = EntryPointAccessors.fromApplication(ctx, AppEntryPoint::class.java)
    return factory.settingsStore()
}

@dagger.hilt.EntryPoint
@dagger.hilt.InstallIn(dagger.hilt.components.SingletonComponent::class)
interface AppEntryPoint {
    fun ttsEngine(): TtsEngine
    fun settingsStore(): SettingsStore
}

@Composable
fun OdinNav() {
    val nav = rememberNavController()
    val entry by nav.currentBackStackEntryAsState()
    val route = entry?.destination?.route
    val tts = getTtsEngine()

    Scaffold(
        modifier = Modifier.fillMaxSize(),
        bottomBar = {
            NavigationBar {
                TABS.forEach { t ->
                    NavigationBarItem(
                        selected = route == t.route,
                        onClick = {
                            nav.navigate(t.route) {
                                popUpTo(nav.graph.findStartDestination().id) { saveState = true }
                                launchSingleTop = true
                                restoreState = true
                            }
                        },
                        icon = { Icon(t.icon, contentDescription = null) },
                        label = { Text(t.label) },
                    )
                }
            }
        }
    ) { pad ->
        NavHost(nav, startDestination = "library", modifier = Modifier.padding(pad)) {
            composable("library") {
                LibraryScreen()
            }
            composable("home") {
                HomeScreen(
                    tts = tts
                )
            }
            composable(
                route = "tutor?context={context}",
                arguments = listOf(navArgument("context") { 
                    type = NavType.StringType
                    nullable = true
                })
            ) { backStackEntry ->
                val vm: TutorViewModel = hiltViewModel()
                val rawContext = backStackEntry.arguments?.getString("context")
                val contextArg = rawContext?.let { android.net.Uri.decode(it) }
                TutorScreen(vm, contextArg)
            }
            composable("settings") {
                val settings = getSettingsStore()
                SettingsScreen(settings)
            }
        }
    }
}