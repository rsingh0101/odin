package com.example.odin.database

import android.content.Context
import androidx.room.Room
import androidx.test.core.app.ApplicationProvider
import androidx.test.ext.junit.runners.AndroidJUnit4
import com.example.odin.core.database.*
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.test.runTest
import org.junit.After
import org.junit.Assert.*
import org.junit.Before
import org.junit.Test
import org.junit.runner.RunWith

@RunWith(AndroidJUnit4::class)
class HandbookRepositoryTest {

    private lateinit var db: OdinDatabase
    private lateinit var handbookDao: HandbookDao
    private lateinit var progressDao: HandbookProgressDao
    private lateinit var repository: HandbookRepository

    @Before
    fun setup() {
        val context = ApplicationProvider.getApplicationContext<Context>()
        db = Room.inMemoryDatabaseBuilder(context, OdinDatabase::class.java)
            .allowMainThreadQueries()
            .build()

        handbookDao = db.handbookDao()
        progressDao = db.handbookProgressDao()
        repository = HandbookRepository(context, db, handbookDao, progressDao)
    }

    @After
    fun tearDown() {
        db.close()
    }

    @Test
    fun testHandbookEntitiesAndFtsSearch() = runTest {
        val handbook = HandbookEntity(
            id = "aws-handbook",
            stackId = "aws",
            title = "AWS Production Engineering Handbook",
            subtitle = "Reference Guide",
            version = "1.0",
            description = "Complete guide"
        )
        val part = HandbookPartEntity(
            id = "aws-part-1",
            handbookId = "aws-handbook",
            partNumber = 1,
            title = "Foundations",
            subtitle = "Core Infra",
            orderingIndex = 0
        )
        val chapter = HandbookChapterEntity(
            id = "aws-ch-1",
            partId = "aws-part-1",
            chapterNumber = "Vol 1 - Part 1",
            title = "AWS Foundations",
            orderingIndex = 0
        )
        val section = HandbookSectionEntity(
            id = "aws-sec-1.1",
            chapterId = "aws-ch-1",
            sectionNumber = "1.1",
            title = "Global Infrastructure Architecture",
            sourceDocument = "AWS Vol 1",
            sourcePage = 1,
            orderingIndex = 0
        )
        val block = HandbookBlockEntity(
            id = "aws-blk-1.1.1",
            sectionId = "aws-sec-1.1",
            blockType = "explanation",
            title = "Nitro Hypervisor Architecture",
            content = "Nitro Cards offload networking and storage from host CPU.",
            orderingIndex = 0
        )

        handbookDao.upsertHandbook(handbook)
        handbookDao.upsertParts(listOf(part))
        handbookDao.upsertChapters(listOf(chapter))
        handbookDao.upsertSections(listOf(section))
        handbookDao.upsertBlocks(listOf(block))

        val sectionRowIds = handbookDao.getAllSectionRowIds().associate { it.id to it.rowid }
        val secRowId = sectionRowIds["aws-sec-1.1"]
        assertNotNull("Section rowid should exist", secRowId)

        handbookDao.upsertHandbookFts(listOf(
            HandbookFtsEntity(
                rowid = secRowId!!,
                title = section.title,
                sectionNumber = section.sectionNumber,
                sourceDocument = section.sourceDocument
            )
        ))

        val blockRowIds = handbookDao.getAllBlockRowIds().associate { it.id to it.rowid }
        val blkRowId = blockRowIds["aws-blk-1.1.1"]
        assertNotNull("Block rowid should exist", blkRowId)

        handbookDao.upsertBlockFts(listOf(
            HandbookBlockFtsEntity(
                rowid = blkRowId!!,
                title = block.title!!,
                content = block.content
            )
        ))

        val searchSectionRes = repository.searchSections("Infrastructure").first()
        assertEquals(1, searchSectionRes.size)
        assertEquals("aws-sec-1.1", searchSectionRes[0].id)

        val searchBlockRes = repository.searchBlocks("Nitro").first()
        assertEquals(1, searchBlockRes.size)
        assertEquals("aws-blk-1.1.1", searchBlockRes[0].id)
    }

    @Test
    fun testSectionProgressAndBookmarking() = runTest {
        val handbook = HandbookEntity("aws-handbook", "aws", "AWS Handbook", null, "1.0", "Desc")
        val part = HandbookPartEntity("aws-part-1", "aws-handbook", 1, "Part 1", null, 0)
        val chapter = HandbookChapterEntity("aws-ch-1", "aws-part-1", "Ch 1", "Chapter 1", 0)
        val section = HandbookSectionEntity("aws-sec-1.1", "aws-ch-1", "1.1", "Global Infra", "AWS Vol 1", 1, 0)

        handbookDao.upsertHandbook(handbook)
        handbookDao.upsertParts(listOf(part))
        handbookDao.upsertChapters(listOf(chapter))
        handbookDao.upsertSections(listOf(section))

        val sectionId = "aws-sec-1.1"

        // Initially no progress
        var progress = repository.getSectionProgress(sectionId).first()
        assertNull(progress)

        // Mark read
        repository.markSectionRead(sectionId)
        progress = repository.getSectionProgress(sectionId).first()
        assertNotNull(progress)
        assertTrue(progress!!.lastReadTimestamp > 0)
        assertFalse(progress.completed)
        assertFalse(progress.bookmarked)

        // Toggle completed & bookmarked
        repository.toggleCompleted(sectionId, true)
        repository.toggleBookmarked(sectionId, true)

        progress = repository.getSectionProgress(sectionId).first()
        assertNotNull(progress)
        assertTrue(progress!!.completed)
        assertTrue(progress.bookmarked)

        val bookmarked = repository.getBookmarkedSections().first()
        assertEquals(1, bookmarked.size)
        assertEquals(sectionId, bookmarked[0].sectionId)
    }

    @Test
    fun testLabProgressTracking() = runTest {
        val labId = "lab-aws-iam-1"

        var labProgress = repository.getLabProgress(labId).first()
        assertNull(labProgress)

        repository.updateLabProgress(
            labId = labId,
            completed = true,
            stepsJson = "[\"step1\", \"step2\"]",
            notes = "Completed IAM role setup lab successfully."
        )

        labProgress = repository.getLabProgress(labId).first()
        assertNotNull(labProgress)
        assertTrue(labProgress!!.completed)
        assertEquals("Completed IAM role setup lab successfully.", labProgress.notes)
        assertTrue(labProgress.completedStepsJson.contains("step1"))
    }
}
