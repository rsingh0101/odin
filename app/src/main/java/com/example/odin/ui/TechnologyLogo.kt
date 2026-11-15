package com.example.odin.ui

import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.MenuBook
import androidx.compose.material3.Icon
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import com.example.odin.R

fun getLogoDrawableRes(stackId: String): Int? {
    return when (stackId.lowercase()) {
        "aws" -> R.drawable.ic_tech_aws
        "terraform" -> R.drawable.ic_tech_terraform
        "python" -> R.drawable.ic_tech_python
        "java" -> R.drawable.ic_tech_java
        "rust" -> R.drawable.ic_tech_rust
        "linux" -> R.drawable.ic_tech_linux
        "kubernetes" -> R.drawable.ic_tech_kubernetes
        "go" -> R.drawable.ic_tech_go
        "git" -> R.drawable.ic_tech_git
        "gcp" -> R.drawable.ic_tech_gcp
        "cicd" -> R.drawable.ic_tech_cicd
        "networking" -> R.drawable.ic_tech_networking
        "security" -> R.drawable.ic_tech_security
        else -> null
    }
}

fun getTechnologyAccentColor(stackId: String): Color {
    return when (stackId.lowercase()) {
        "aws" -> Color(0xFFFF8F00)
        "terraform" -> Color(0xFF844FBA)
        "python" -> Color(0xFF0288D1)
        "java" -> Color(0xFFF89820)
        "rust" -> Color(0xFFCE412B)
        "linux" -> Color(0xFFE65100)
        "kubernetes" -> Color(0xFF3949AB)
        "go" -> Color(0xFF00ACC1)
        "git" -> Color(0xFFF4511E)
        "gcp" -> Color(0xFF1E88E5)
        "cicd" -> Color(0xFF00897B)
        "networking" -> Color(0xFF3F51B5)
        "security" -> Color(0xFFE53935)
        else -> Color(0xFF9C5A14)
    }
}

@Composable
fun TechnologyLogo(
    technologyId: String,
    contentDescription: String?,
    modifier: Modifier = Modifier,
    size: Dp = 40.dp
) {
    val resId = getLogoDrawableRes(technologyId)
    val accent = getTechnologyAccentColor(technologyId)

    Box(
        modifier = modifier
            .size(size)
            .clip(CircleShape)
            .background(accent.copy(alpha = 0.15f)),
        contentAlignment = Alignment.Center
    ) {
        if (resId != null) {
            Image(
                painter = painterResource(id = resId),
                contentDescription = contentDescription,
                modifier = Modifier.size(size * 0.7f),
                contentScale = ContentScale.Fit
            )
        } else {
            Icon(
                imageVector = Icons.Default.MenuBook,
                contentDescription = contentDescription,
                tint = accent,
                modifier = Modifier.size(size * 0.6f)
            )
        }
    }
}
