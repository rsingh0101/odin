package io.github.rsingh0101.odin.database

import android.content.Context
import androidx.room.Room
import androidx.test.core.app.ApplicationProvider
import androidx.test.ext.junit.runners.AndroidJUnit4
import io.github.rsingh0101.odin.core.database.ConceptEntity
import io.github.rsingh0101.odin.core.database.ConceptFtsEntity
import io.github.rsingh0101.odin.core.database.ConceptProgressEntity
import io.github.rsingh0101.odin.core.database.CurriculumDao
import io.github.rsingh0101.odin.core.database.CurriculumRepository
import io.github.rsingh0101.odin.core.database.OdinDatabase
import io.github.rsingh0101.odin.core.database.ProgressDao
import io.github.rsingh0101.odin.core.database.SourcesDao
import io.github.rsingh0101.odin.core.database.StackEntity
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.test.runTest
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Test
import org.junit.runner.RunWith

@RunWith(AndroidJUnit4::class)
class FtsSearchAndProgressTest {

    private lateinit var db: OdinDatabase
    private lateinit var curriculumDao: CurriculumDao
    private lateinit var progressDao: ProgressDao
    private lateinit var sourcesDao: SourcesDao
    private lateinit var repository: CurriculumRepository

    @Before
    fun setup() {
        val context = ApplicationProvider.getApplicationContext<Context>()
        db = Room.inMemoryDatabaseBuilder(context, OdinDatabase::class.java)
            .allowMainThreadQueries()
            .build()

        curriculumDao = db.curriculumDao()
        progressDao = db.progressDao()
        sourcesDao = db.sourcesDao()
        repository = CurriculumRepository(context, db, curriculumDao, progressDao, sourcesDao)
    }

    @After
    fun tearDown() {
        db.close()
    }

    @Test
    fun testFtsSearchJoinMatchesConceptTitleAndText() = runTest {
        val stack = StackEntity(id = "linux", title = "Linux Track", version = "1.0")
        val concept = ConceptEntity(
            id = "linux.files",
            stackId = "linux",
            title = "File System Hierarchy",
            tier = 1,
            plain = "Linux organizes files in a hierarchical tree starting from root.",
            why = "Understanding file storage is fundamental.",
            how = listOf("ls -la", "cd /etc"),
            tryCmd = "ls /",
            gotchas = listOf("Everything is a file"),
            related = emptyList(),
            checkQ = "What is root?",
            checkA = "/",
            volatile = false
        )

        curriculumDao.upsertStacks(listOf(stack))
        curriculumDao.upsertConcepts(listOf(concept))

        val conceptRowIds = curriculumDao.getAllConceptRowIds().associate { it.id to it.rowid }
        val rowid = conceptRowIds["linux.files"]
        assertNotNull("Concept rowid should exist", rowid)

        val ftsEntity = ConceptFtsEntity(
            rowid = rowid!!,
            title = concept.title,
            plain = concept.plain,
            why = concept.why,
            how = concept.how.joinToString(" "),
            gotchas = concept.gotchas.joinToString(" ")
        )
        curriculumDao.upsertFts(listOf(ftsEntity))

        val resultsWithProgress = repository.searchConcepts("hierarchical").first()
        assertEquals(1, resultsWithProgress.size)
        assertEquals("linux.files", resultsWithProgress[0].concept.id)

        val topConcepts = repository.getTopConceptsForQuery("hierarchy")
        assertEquals(1, topConcepts.size)
        assertEquals("linux.files", topConcepts[0].id)
    }

    @Test
    fun testEdgeCasesInFtsSearchQuery() = runTest {
        val stack = StackEntity(id = "git", title = "Git Track", version = "1.0")
        val concept = ConceptEntity(
            id = "git.rebase",
            stackId = "git",
            title = "Interactive Rebase",
            tier = 2,
            plain = "Reapply commits on top of another base tip.",
            why = "Clean commit history",
            how = listOf("git rebase -i HEAD~3"),
            tryCmd = "git rebase -i",
            gotchas = listOf("Don't rebase public branches"),
            related = emptyList(),
            checkQ = "What flag is interactive?",
            checkA = "-i",
            volatile = false
        )

        curriculumDao.upsertStacks(listOf(stack))
        curriculumDao.upsertConcepts(listOf(concept))

        val rowid = curriculumDao.getAllConceptRowIds().associate { it.id to it.rowid }["git.rebase"]!!
        curriculumDao.upsertFts(listOf(ConceptFtsEntity(
            rowid = rowid,
            title = concept.title,
            plain = concept.plain,
            why = concept.why,
            how = concept.how.joinToString(" "),
            gotchas = concept.gotchas.joinToString(" ")
        )))

        // Multi-word search
        val multiWordResults = repository.searchConcepts("interactive rebase").first()
        assertEquals(1, multiWordResults.size)
        assertEquals("git.rebase", multiWordResults[0].concept.id)

        // Punctuation search returns empty without crashing
        val punctResults = repository.searchConcepts("!@#$%^&*()").first()
        assertTrue(punctResults.isEmpty())

        // Empty search query returns empty list
        val emptyResults = repository.searchConcepts("   ").first()
        assertTrue(emptyResults.isEmpty())
    }

    @Test
    fun testProgressPreservedOnContentUpdate() = runTest {
        val stackV1 = StackEntity(id = "aws", title = "AWS Fundamentals", version = "1.0")
        val conceptV1 = ConceptEntity(
            id = "aws.s3",
            stackId = "aws",
            title = "S3 Object Storage",
            tier = 1,
            plain = "Store files as objects in buckets.",
            why = "Scalable storage",
            how = listOf("aws s3 ls"),
            tryCmd = "aws s3 mb s3://mybucket",
            gotchas = listOf("Bucket names are globally unique"),
            related = emptyList(),
            checkQ = "Are bucket names global?",
            checkA = "Yes",
            volatile = false
        )

        curriculumDao.upsertStacks(listOf(stackV1))
        curriculumDao.upsertConcepts(listOf(conceptV1))

        // Record user progress
        progressDao.upsertProgress(ConceptProgressEntity(conceptId = "aws.s3", known = true, reviewLater = true))

        var progress = progressDao.getProgressOnce("aws.s3")
        assertNotNull(progress)
        assertTrue(progress!!.known)
        assertTrue(progress.reviewLater)

        // Update content pack (simulating re-seeding with v1.1)
        val stackV2 = StackEntity(id = "aws", title = "AWS Fundamentals Expanded", version = "1.1")
        val conceptV2 = conceptV1.copy(plain = "Updated description: Store objects with versioning and lifecycle policies.")

        curriculumDao.upsertStacks(listOf(stackV2))
        curriculumDao.upsertConcepts(listOf(conceptV2))

        // Verify user progress was NOT deleted by cascade
        progress = progressDao.getProgressOnce("aws.s3")
        assertNotNull("User progress must be preserved after content update", progress)
        assertTrue("User known status must remain true", progress!!.known)
        assertTrue("User reviewLater status must remain true", progress.reviewLater)

        // Verify updated concept text was applied
        val updatedConcept = curriculumDao.getConceptByIdOnce("aws.s3")
        assertNotNull(updatedConcept)
        assertEquals("Updated description: Store objects with versioning and lifecycle policies.", updatedConcept!!.plain)
    }
}
