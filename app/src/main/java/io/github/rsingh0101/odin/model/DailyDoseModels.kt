package io.github.rsingh0101.odin.model

data class DailyDoseLesson(
    val id: String,
    val handbookId: String,
    val handbookTitle: String,
    val stackId: String,
    val partId: String,
    val partTitle: String,
    val chapterId: String,
    val chapterTitle: String,
    val sectionId: String,
    val sectionTitle: String,
    val blockId: String,
    val blockType: String,
    val title: String,
    val explanation: String,
    val takeaway: String,
    val codeSnippet: String? = null,
    val codeLanguage: String? = null
)
