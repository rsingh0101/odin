package io.github.rsingh0101.odin.ui

import android.util.Log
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
import io.github.rsingh0101.odin.core.datastore.SettingsStore
import io.github.rsingh0101.odin.tts.TtsEngine
import io.github.rsingh0101.odin.home.HomeScreen
import io.github.rsingh0101.odin.library.LibraryScreen
import io.github.rsingh0101.odin.settings.SettingsScreen
import io.github.rsingh0101.odin.tutor.TutorScreen
import io.github.rsingh0101.odin.tutor.TutorViewModel
import dagger.hilt.android.EntryPointAccessors

private const val LIBRARY_ROUTE = "library?handbookId={handbookId}&sectionId={sectionId}"

private data class Tab(val id: String, val navRoute: String, val label: String, val icon: ImageVector)

private val TABS = listOf(
    Tab("library", "library", "Handbook", Icons.Filled.Insights),
    Tab("home", "home", "Daily Dose", Icons.Filled.Home),
    Tab("tutor", "tutor", "Tutor", Icons.Filled.Chat),
    Tab("settings", "settings", "Settings", Icons.Filled.Settings),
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
    val currentRoute = entry?.destination?.route
    val tts = getTtsEngine()

    Scaffold(
        modifier = Modifier.fillMaxSize(),
        bottomBar = {
            NavigationBar {
                TABS.forEach { t ->
                    val isSelected = currentRoute == t.navRoute ||
                            (t.id == "library" && currentRoute?.startsWith("library") == true) ||
                            (t.id == "tutor" && currentRoute?.startsWith("tutor") == true)

                    NavigationBarItem(
                        selected = isSelected,
                        onClick = {
                            try {
                                val startId = try { nav.graph.findStartDestination().id } catch (_: Exception) { nav.graph.startDestinationId }
                                nav.navigate(t.navRoute) {
                                    popUpTo(startId) { saveState = true }
                                    launchSingleTop = true
                                    restoreState = true
                                }
                            } catch (e: Exception) {
                                Log.e("OdinNav", "Navigation error for ${t.id}: ${e.message}", e)
                                try {
                                    nav.navigate(t.navRoute) {
                                        launchSingleTop = true
                                    }
                                } catch (e2: Exception) {
                                    Log.e("OdinNav", "Fallback navigation failed for ${t.id}: ${e2.message}", e2)
                                }
                            }
                        },
                        icon = { Icon(t.icon, contentDescription = null) },
                        label = { Text(t.label) },
                    )
                }
            }
        }
    ) { pad ->
        NavHost(nav, startDestination = LIBRARY_ROUTE, modifier = Modifier.padding(pad)) {
            composable(
                route = LIBRARY_ROUTE,
                arguments = listOf(
                    navArgument("handbookId") {
                        type = NavType.StringType
                        nullable = true
                    },
                    navArgument("sectionId") {
                        type = NavType.StringType
                        nullable = true
                    }
                )
            ) { backStackEntry ->
                val handbookId = backStackEntry.arguments?.getString("handbookId")
                val sectionId = backStackEntry.arguments?.getString("sectionId")
                LibraryScreen(
                    initialHandbookId = handbookId,
                    initialSectionId = sectionId
                )
            }
            composable("home") {
                HomeScreen(
                    tts = tts,
                    onNavigateToSection = { handbookId, sectionId ->
                        nav.navigate("library?handbookId=$handbookId&sectionId=$sectionId")
                    }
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
