package io.github.rsingh0101.odin.database

import android.content.Context
import androidx.room.Room
import androidx.test.core.app.ApplicationProvider
import androidx.test.ext.junit.runners.AndroidJUnit4
import io.github.rsingh0101.odin.core.database.DailyDoseDao
import io.github.rsingh0101.odin.core.database.DailyDoseRepository
import io.github.rsingh0101.odin.core.database.HandbookBlockEntity
import io.github.rsingh0101.odin.core.database.HandbookChapterEntity
import io.github.rsingh0101.odin.core.database.HandbookDao
import io.github.rsingh0101.odin.core.database.HandbookEntity
import io.github.rsingh0101.odin.core.database.HandbookPartEntity
import io.github.rsingh0101.odin.core.database.HandbookProgressDao
import io.github.rsingh0101.odin.core.database.HandbookRepository
import io.github.rsingh0101.odin.core.database.HandbookSectionEntity
import io.github.rsingh0101.odin.core.database.OdinDatabase
import io.github.rsingh0101.odin.core.database.RawLessonCandidate
import kotlinx.coroutines.test.runTest
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotEquals
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Test
import org.junit.runner.RunWith

@RunWith(AndroidJUnit4::class)
class DailyDoseRepositoryTest {

    private lateinit var db: OdinDatabase
    private lateinit var handbookDao: HandbookDao
    private lateinit var progressDao: HandbookProgressDao
    private lateinit var dailyDoseDao: DailyDoseDao
    private lateinit var handbookRepository: HandbookRepository
    private lateinit var repository: DailyDoseRepository

    @Before
    fun setup() {
        val context = ApplicationProvider.getApplicationContext<Context>()
        db = Room.inMemoryDatabaseBuilder(context, OdinDatabase::class.java)
            .allowMainThreadQueries()
            .build()

        handbookDao = db.handbookDao()
        progressDao = db.handbookProgressDao()
        dailyDoseDao = db.dailyDoseDao()
        handbookRepository = HandbookRepository(context, db, handbookDao, progressDao)
        repository = DailyDoseRepository(handbookRepository, dailyDoseDao)
    }

    @After
    fun tearDown() {
        db.close()
    }

    private suspend fun seedMockData() {
        val hb1 = HandbookEntity("aws-handbook", "aws", "AWS Handbook", "Subtitle", "1.0", "Desc")
        val p1 = HandbookPartEntity("aws-p1", "aws-handbook", 1, "Foundations", "Sub", 0)
        val c1 = HandbookChapterEntity("aws-c1", "aws-p1", "Chapter 1", "Compute Architecture", 0)
        val s1 = HandbookSectionEntity("aws-s1", "aws-c1", "1.1", "Nitro Hypervisor", "Doc", 1, 0)
        val b1 = HandbookBlockEntity("aws-b1", "aws-s1", "mechanism", "Nitro Architecture", "Nitro Cards offload networking and storage from host CPU.", null, null, null, 0)
        val b1Code = HandbookBlockEntity("aws-b1-code", "aws-s1", "code_example", "CLI Config", "aws ec2 describe-instances --instance-ids i-12345", "bash", null, null, 1)

        val s2 = HandbookSectionEntity("aws-s2", "aws-c1", "1.2", "VPC Networking", "Doc", 5, 1)
        val b2 = HandbookBlockEntity("aws-b2", "aws-s2", "explanation", "VPC Architecture", "Virtual Private Cloud isolated networks in AWS infrastructure.", null, null, null, 0)

        val hb2 = HandbookEntity("gcp-handbook", "gcp", "GCP Handbook", "Subtitle", "1.0", "Desc")
        val p2 = HandbookPartEntity("gcp-p1", "gcp-handbook", 1, "Core Platform", "Sub", 0)
        val c2 = HandbookChapterEntity("gcp-c1", "gcp-p1", "Chapter 1", "Resource Hierarchy", 0)
        val s3 = HandbookSectionEntity("gcp-s1", "gcp-c1", "1.1", "Organization Nodes", "Doc", 1, 0)
        val b3 = HandbookBlockEntity("gcp-b1", "gcp-s1", "architecture", "Resource Hierarchy Node", "An Organization is the root node for GCP project governance.", null, null, null, 0)

        handbookDao.upsertHandbook(hb1)
        handbookDao.upsertParts(listOf(p1))
        handbookDao.upsertChapters(listOf(c1))
        handbookDao.upsertSections(listOf(s1, s2))
        handbookDao.upsertBlocks(listOf(b1, b1Code, b2))

        handbookDao.upsertHandbook(hb2)
        handbookDao.upsertParts(listOf(p2))
        handbookDao.upsertChapters(listOf(c2))
        handbookDao.upsertSections(listOf(s3))
        handbookDao.upsertBlocks(listOf(b3))
    }

    @Test
    fun testFirstTimeDailyDoseSelection() = runTest {
        seedMockData()
        val lesson = repository.getTodayDailyDose("2026-03-31")
        assertNotNull("First time Daily Dose should return a valid lesson", lesson)
        assertTrue(lesson!!.explanation.isNotBlank())
        assertTrue(lesson.takeaway.isNotBlank())
    }

    @Test
    fun testSameDayPersistence() = runTest {
        seedMockData()
        val date = "2026-03-31"
        val lesson1 = repository.getTodayDailyDose(date)
        val lesson2 = repository.getTodayDailyDose(date)
        assertNotNull(lesson1)
        assertNotNull(lesson2)
        assertEquals("Same day launches must return identical lesson ID", lesson1!!.id, lesson2!!.id)
        assertEquals("Same day launches must return identical lesson title", lesson1.title, lesson2.title)
    }

    @Test
    fun testNextDayRotation() = runTest {
        seedMockData()
        val day1 = repository.getTodayDailyDose("2026-03-31")
        val day2 = repository.getTodayDailyDose("2026-04-01")
        assertNotNull(day1)
        assertNotNull(day2)
        assertNotEquals("Next calendar day must select a different lesson", day1!!.id, day2!!.id)
    }

    @Test
    fun testNoRepetitionBeforePoolExhausted() = runTest {
        seedMockData()
        val seenIds = mutableSetOf<String>()
        val dates = listOf("2026-03-31", "2026-04-01", "2026-04-02")
        for (d in dates) {
            val lesson = repository.getTodayDailyDose(d)
            assertNotNull(lesson)
            assertTrue("Lesson ${lesson!!.id} should not repeat prematurely", lesson.id !in seenIds)
            seenIds.add(lesson.id)
        }
        assertEquals("Should have selected 3 distinct lessons from candidate pool", 3, seenIds.size)
    }

    @Test
    fun testNewShuffledCycle() = runTest {
        seedMockData()
        val dates = listOf("2026-03-31", "2026-04-01", "2026-04-02", "2026-04-03")
        val selectedLessons = mutableListOf<String>()
        for (d in dates) {
            val lesson = repository.getTodayDailyDose(d)
            assertNotNull(lesson)
            selectedLessons.add(lesson!!.id)
        }
        assertEquals("Should complete cycle and start new cycle without throwing exception", 4, selectedLessons.size)
    }

    @Test
    fun testEmptyHandbookDatabase() = runTest {
        val lesson = repository.getTodayDailyDose("2026-03-31")
        assertNull("Empty database should return null lesson cleanly", lesson)
    }

    @Test
    fun testNewlyImportedHandbookContent() = runTest {
        seedMockData()
        val day1 = repository.getTodayDailyDose("2026-03-31")
        assertNotNull(day1)

        // Dynamically add a new handbook
        val hb3 = HandbookEntity("k8s-handbook", "kubernetes", "K8s Handbook", "Sub", "1.0", "Desc")
        val p3 = HandbookPartEntity("k8s-p1", "k8s-handbook", 1, "Pods", "Sub", 0)
        val c3 = HandbookChapterEntity("k8s-c1", "k8s-p1", "Chapter 1", "Control Plane", 0)
        val s4 = HandbookSectionEntity("k8s-s1", "k8s-c1", "1.1", "kube-apiserver", "Doc", 1, 0)
        val b4 = HandbookBlockEntity("k8s-b1", "k8s-s1", "mechanism", "API Server", "kube-apiserver validates and configures data for the api objects.", null, null, null, 0)

        handbookDao.upsertHandbook(hb3)
        handbookDao.upsertParts(listOf(p3))
        handbookDao.upsertChapters(listOf(c3))
        handbookDao.upsertSections(listOf(s4))
        handbookDao.upsertBlocks(listOf(b4))

        val day2 = repository.getTodayDailyDose("2026-04-01")
        assertNotNull(day2)
    }

    @Test
    fun testDuplicateAndPlaceholderExclusion() = runTest {
        val rawCandidateValid = RawLessonCandidate(
            blockId = "b1", blockType = "mechanism", blockTitle = "Valid", blockContent = "Valid content for production engineering.",
            codeLanguage = null, sectionId = "s1", sectionNumber = "1.1", sectionTitle = "Sec 1", chapterId = "c1", chapterNumber = "Ch 1", chapterTitle = "Ch 1",
            partId = "p1", partNumber = 1, partTitle = "Part 1", handbookId = "h1", stackId = "aws", handbookTitle = "AWS"
        )
        val rawCandidatePlaceholder = RawLessonCandidate(
            blockId = "b2", blockType = "explanation", blockTitle = "TODO", blockContent = "TODO: add explanation later",
            codeLanguage = null, sectionId = "s1", sectionNumber = "1.1", sectionTitle = "Sec 1", chapterId = "c1", chapterNumber = "Ch 1", chapterTitle = "Ch 1",
            partId = "p1", partNumber = 1, partTitle = "Part 1", handbookId = "h1", stackId = "aws", handbookTitle = "AWS"
        )

        assertTrue(repository.isValidCandidate(rawCandidateValid))
        assertTrue(!repository.isValidCandidate(rawCandidatePlaceholder))
    }

    @Test
    fun testSourceSectionNavigationIdentifiers() = runTest {
        seedMockData()
        val lesson = repository.getTodayDailyDose("2026-03-31")
        assertNotNull(lesson)
        assertNotNull(lesson!!.handbookId)
        assertNotNull(lesson.partId)
        assertNotNull(lesson.chapterId)
        assertNotNull(lesson.sectionId)
        assertNotNull(lesson.blockId)
    }

    @Test
    fun testManualLessonRefresh() = runTest {
        seedMockData()
        val date = "2026-03-31"
        val initial = repository.getTodayDailyDose(date)
        assertNotNull(initial)

        val manuallyRefreshed = repository.exploreNextLesson(date)
        assertNotNull(manuallyRefreshed)
        assertNotEquals("Manual refresh must select a different lesson", initial!!.id, manuallyRefreshed!!.id)

        val rechecked = repository.getTodayDailyDose(date)
        assertEquals("Rechecking today's dose after manual refresh returns the updated lesson", manuallyRefreshed.id, rechecked!!.id)
    }

    @Test
    fun testAppRestartAndProcessRecreation() = runTest {
        seedMockData()
        val date = "2026-03-31"
        val firstLaunchLesson = repository.getTodayDailyDose(date)
        assertNotNull(firstLaunchLesson)

        // Simulate process recreation with new repository instance pointing to same DB
        val newRepoInstance = DailyDoseRepository(handbookRepository, dailyDoseDao)
        val restartedLaunchLesson = newRepoInstance.getTodayDailyDose(date)
        assertNotNull(restartedLaunchLesson)
        assertEquals("App restart must preserve same-day selected lesson", firstLaunchLesson!!.id, restartedLaunchLesson!!.id)
    }

    @Test
    fun testOrphanedQueueItemSkipping() = runTest {
        seedMockData()

        // Insert an orphaned item into queue pointing to non-existent block
        dailyDoseDao.insertQueue(
            listOf(
                io.github.rsingh0101.odin.core.database.DailyDoseQueueEntity(
                    cycleId = 1,
                    lessonId = "non-existent-block-id",
                    handbookId = "aws-handbook",
                    chapterId = "aws-c1",
                    position = -1,
                    shown = false
                )
            )
        )

        val lesson = repository.getTodayDailyDose("2026-03-31")
        assertNotNull("Daily Dose should safely skip orphaned queue item and return valid candidate", lesson)
        assertNotEquals("non-existent-block-id", lesson!!.id)
    }

    @Test
    fun testBuildLessonWithBlankTitles() = runTest {
        val candidate = RawLessonCandidate(
            blockId = "b_blank",
            blockType = "explanation",
            blockTitle = null,
            blockContent = "Content for testing title fallback mechanisms.",
            codeLanguage = null,
            sectionId = "s_blank",
            sectionNumber = "1.1",
            sectionTitle = "Section Title",
            chapterId = "c_blank",
            chapterNumber = "",
            chapterTitle = "Chapter Title",
            partId = "p_blank",
            partNumber = 1,
            partTitle = "",
            handbookId = "h_blank",
            stackId = "gcp",
            handbookTitle = "GCP"
        )

        val lesson = repository.buildDailyDoseLesson(candidate)
        assertEquals("Section Title", lesson.title)
        assertEquals("Part 1", lesson.partTitle)
        assertEquals("Chapter Title", lesson.chapterTitle)
    }
}
