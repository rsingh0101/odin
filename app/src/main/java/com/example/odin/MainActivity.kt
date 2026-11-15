package com.example.odin

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.lifecycle.lifecycleScope
import com.example.odin.core.database.CurriculumRepository
import com.example.odin.ui.OdinNav
import com.example.odin.ui.OdinTheme
import dagger.hilt.android.AndroidEntryPoint
import kotlinx.coroutines.launch
import javax.inject.Inject

@AndroidEntryPoint
class MainActivity : ComponentActivity() {
    @Inject
    lateinit var curriculumRepository: CurriculumRepository

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        lifecycleScope.launch {
            curriculumRepository.seedCurriculumIfNeeded()
        }
        setContent { OdinTheme { OdinNav() } }
    }
}