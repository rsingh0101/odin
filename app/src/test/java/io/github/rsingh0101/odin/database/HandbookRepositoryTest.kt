package io.github.rsingh0101.odin.database

import android.content.Context
import androidx.room.Room
import androidx.room.withTransaction
import androidx.test.core.app.ApplicationProvider
import androidx.test.ext.junit.runners.AndroidJUnit4
import io.github.rsingh0101.odin.core.database.*
import io.github.rsingh0101.odin.network.KnowledgeUpdateManager
import java.io.File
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

    @Test
    fun testGcpHandbookEntitiesProgressAndReimport() = runTest {
        val gcpHandbook = HandbookEntity(
            id = "gcp-handbook",
            stackId = "gcp",
            title = "Google Cloud Platform Production Engineering Handbook",
            subtitle = "Concise AI Reference for GCP Architecture",
            version = "2026.2.0",
            description = "Concise, structured reference..."
        )
        val part = HandbookPartEntity(
            id = "gcp-part-1",
            handbookId = "gcp-handbook",
            partNumber = 1,
            title = "Complete GCP Production Engineering Reference",
            subtitle = "Foundations, IAM, networking, compute",
            orderingIndex = 0
        )
        val chapter = HandbookChapterEntity(
            id = "gcp-ch-1-1",
            partId = "gcp-part-1",
            chapterNumber = "Chapter 1",
            title = "Resource hierarchy and projects",
            orderingIndex = 0
        )
        val section = HandbookSectionEntity(
            id = "gcp-sec-1-1-1",
            chapterId = "gcp-ch-1-1",
            sectionNumber = "1.1",
            title = "Resource hierarchy",
            sourceDocument = "GCP Production Guide",
            sourcePage = 1,
            orderingIndex = 0
        )
        val block = HandbookBlockEntity(
            id = "gcp-blk-1-1-1",
            sectionId = "gcp-sec-1-1-1",
            blockType = "mechanism",
            title = "Resource hierarchy",
            content = "An Organization is the root governance node. Folders group projects.",
            orderingIndex = 0
        )

        handbookDao.upsertHandbook(gcpHandbook)
        handbookDao.upsertParts(listOf(part))
        handbookDao.upsertChapters(listOf(chapter))
        handbookDao.upsertSections(listOf(section))
        handbookDao.upsertBlocks(listOf(block))

        val fetchedHandbook = repository.getHandbookById("gcp-handbook")
        assertNotNull("GCP Handbook should exist", fetchedHandbook)
        assertEquals("gcp", fetchedHandbook!!.stackId)

        val gcpSectionId = "gcp-sec-1-1-1"
        repository.markSectionRead(gcpSectionId)
        repository.toggleCompleted(gcpSectionId, true)
        repository.toggleBookmarked(gcpSectionId, true)

        val progress = repository.getSectionProgress(gcpSectionId).first()
        assertNotNull(progress)
        assertTrue(progress!!.completed)
        assertTrue(progress.bookmarked)

        val sectionRowIds = handbookDao.getAllSectionRowIds().associate { it.id to it.rowid }
        val secRowId = sectionRowIds[gcpSectionId]
        assertNotNull("GCP Section rowid should exist", secRowId)

        handbookDao.upsertHandbookFts(listOf(
            HandbookFtsEntity(
                rowid = secRowId!!,
                title = section.title,
                sectionNumber = section.sectionNumber,
                sourceDocument = section.sourceDocument
            )
        ))

        val searchSectionRes = repository.searchSections("Resource").first()
        assertEquals(1, searchSectionRes.size)
        assertEquals("gcp-sec-1-1-1", searchSectionRes[0].id)
    }

    @Test
    fun testKubernetesHandbookEntitiesProgressAndReimport() = runTest {
        val k8sHandbook = HandbookEntity(
            id = "kubernetes-handbook",
            stackId = "kubernetes",
            title = "Kubernetes Production Engineering Handbook",
            subtitle = "Architecture, Control Plane, Networking, Storage & Operations",
            version = "2026.1.0",
            description = "Production Kubernetes reference guide"
        )
        val part = HandbookPartEntity(
            id = "k8s-part-1",
            handbookId = "kubernetes-handbook",
            partNumber = 1,
            title = "Architecture and Control Plane",
            subtitle = "API Server, etcd, Scheduler and Controllers",
            orderingIndex = 0
        )
        val chapter = HandbookChapterEntity(
            id = "k8s-ch-1",
            partId = "k8s-part-1",
            chapterNumber = "Chapter 1",
            title = "Control Plane Architecture",
            orderingIndex = 0
        )
        val section = HandbookSectionEntity(
            id = "k8s-ch01-sec01",
            chapterId = "k8s-ch-1",
            sectionNumber = "1.1",
            title = "kube-apiserver",
            sourceDocument = "Kubernetes Reference Guide",
            sourcePage = 1,
            orderingIndex = 0
        )
        val block = HandbookBlockEntity(
            id = "k8s-ch01-blk01",
            sectionId = "k8s-ch01-sec01",
            blockType = "mechanism",
            title = "API Server Stateless Architecture",
            content = "The API Server is stateless and horizontal scaling is achieved by running multiple instances.",
            orderingIndex = 0
        )

        handbookDao.upsertHandbook(k8sHandbook)
        handbookDao.upsertParts(listOf(part))
        handbookDao.upsertChapters(listOf(chapter))
        handbookDao.upsertSections(listOf(section))
        handbookDao.upsertBlocks(listOf(block))

        val fetchedHandbook = repository.getHandbookById("kubernetes-handbook")
        assertNotNull("Kubernetes Handbook should exist", fetchedHandbook)
        assertEquals("kubernetes", fetchedHandbook!!.stackId)

        val k8sSectionId = "k8s-ch01-sec01"
        repository.markSectionRead(k8sSectionId)
        repository.toggleCompleted(k8sSectionId, true)
        repository.toggleBookmarked(k8sSectionId, true)

        val progress = repository.getSectionProgress(k8sSectionId).first()
        assertNotNull(progress)
        assertTrue(progress!!.completed)
        assertTrue(progress.bookmarked)

        val sectionRowIds = handbookDao.getAllSectionRowIds().associate { it.id to it.rowid }
        val secRowId = sectionRowIds[k8sSectionId]
        assertNotNull("Kubernetes Section rowid should exist", secRowId)

        handbookDao.upsertHandbookFts(listOf(
            HandbookFtsEntity(
                rowid = secRowId!!,
                title = section.title,
                sectionNumber = section.sectionNumber,
                sourceDocument = section.sourceDocument
            )
        ))

        val searchSectionRes = repository.searchSections("apiserver").first()
        assertEquals(1, searchSectionRes.size)
        assertEquals("k8s-ch01-sec01", searchSectionRes[0].id)
    }

    @Test
    fun testFullAssetSeedingOfKubernetesHandbook() = runTest {
        val file = java.io.File("src/main/assets/handbook/kubernetes_handbook_odin_ready.json")
        val jsonString = if (file.exists()) file.readText() else {
            val stream = javaClass.classLoader?.getResourceAsStream("handbook/kubernetes_handbook_odin_ready.json")
                ?: javaClass.classLoader?.getResourceAsStream("assets/handbook/kubernetes_handbook_odin_ready.json")
            stream?.bufferedReader()?.use { it.readText() } ?: throw IllegalStateException("Cannot find asset file")
        }
        val root = org.json.JSONObject(jsonString)

        val hbId = root.getString("id")
        val stackId = root.getString("stackId")
        val title = root.getString("title")
        val version = root.getString("version")
        val description = root.getString("description")

        val handbook = HandbookEntity(hbId, stackId, title, root.optString("subtitle"), version, description)

        val partsList = mutableListOf<HandbookPartEntity>()
        val chaptersList = mutableListOf<HandbookChapterEntity>()
        val sectionsList = mutableListOf<HandbookSectionEntity>()
        val blocksList = mutableListOf<HandbookBlockEntity>()

        val partsArr = root.getJSONArray("parts")
        for (p in 0 until partsArr.length()) {
            val pObj = partsArr.getJSONObject(p)
            val partId = pObj.getString("id")
            val partNum = pObj.getInt("partNumber")
            val partTitle = pObj.getString("title")
            val partSubtitle = pObj.optString("subtitle", "")

            partsList.add(HandbookPartEntity(partId, hbId, partNum, partTitle, partSubtitle, p))

            val chArr = pObj.getJSONArray("chapters")
            for (c in 0 until chArr.length()) {
                val cObj = chArr.getJSONObject(c)
                val chId = cObj.getString("id")
                val rawChNum = cObj.optString("chapterNumber", "")
                val chNum = if (rawChNum.isNotEmpty() && !rawChNum.startsWith("Chapter") && !rawChNum.startsWith("Phase") && !rawChNum.startsWith("Vol")) {
                    "Chapter $rawChNum"
                } else {
                    rawChNum
                }
                val chTitle = cObj.getString("title")

                chaptersList.add(HandbookChapterEntity(chId, partId, chNum, chTitle, c))

                val secArr = cObj.getJSONArray("sections")
                for (s in 0 until secArr.length()) {
                    val sObj = secArr.getJSONObject(s)
                    val secId = sObj.getString("id")
                    val secNum = sObj.getString("sectionNumber")
                    val secTitle = sObj.getString("title")
                    val srcDoc = sObj.optString("sourceDocument", "Technical Handbook Reference")
                    val srcPage = sObj.optInt("sourcePage", 1)
                    val vNote = sObj.optString("verificationNote", "").takeIf { it.isNotEmpty() }

                    sectionsList.add(HandbookSectionEntity(secId, chId, secNum, secTitle, srcDoc, srcPage, s, vNote))

                    val blkArr = sObj.getJSONArray("blocks")
                    for (b in 0 until blkArr.length()) {
                        val bObj = blkArr.getJSONObject(b)
                        val blkId = bObj.getString("id")
                        val blkType = bObj.getString("blockType")
                        val blkTitle = bObj.optString("title", "").takeIf { it.isNotEmpty() }
                        val content = bObj.getString("content")
                        val lang = bObj.optString("codeLanguage", "").takeIf { it.isNotEmpty() }
                        val diagram = bObj.optString("diagramData", "").takeIf { it.isNotEmpty() }
                        val meta = bObj.optJSONObject("metadata")?.toString()

                        blocksList.add(HandbookBlockEntity(blkId, secId, blkType, blkTitle, content, lang, diagram, meta, b))
                    }
                }
            }
        }

        handbookDao.upsertHandbook(handbook)
        handbookDao.upsertParts(partsList)
        handbookDao.upsertChapters(chaptersList)
        handbookDao.upsertSections(sectionsList)
        handbookDao.upsertBlocks(blocksList)

        // 1. Verify Handbook entity
        val k8sHandbook = repository.getHandbookById("kubernetes-handbook")
        assertNotNull("Kubernetes Handbook should exist", k8sHandbook)
        assertEquals("kubernetes", k8sHandbook!!.stackId)
        assertEquals("Kubernetes Production Engineering Handbook", k8sHandbook.title)
        assertEquals("2026.1.1", k8sHandbook.version)

        // 2. Verify parts and chapters
        val parts = repository.getPartsForHandbook("kubernetes-handbook").first()
        assertEquals(10, parts.size)

        var totalChapters = 0
        parts.forEach { partWithChapters ->
            totalChapters += partWithChapters.chapters.size
        }
        assertEquals(10, totalChapters)

        // 3. Verify section count
        val sectionCount = repository.getSectionCountForHandbook("kubernetes-handbook").first()
        assertEquals(78, sectionCount)

        // 4. Test opening sections from different parts of the handbook
        val firstSection = repository.getSectionWithBlocksOnce("k8s-ch01-sec01")
        assertNotNull("First section (Part 1) should exist", firstSection)
        assertEquals("What Kubernetes Solves", firstSection!!.section.title)
        assertTrue(firstSection.blocks.isNotEmpty())

        val midSection = repository.getSectionWithBlocksOnce("k8s-ch05-sec01")
        assertNotNull("Mid section (Part 5) should exist", midSection)
        assertTrue(midSection!!.blocks.isNotEmpty())

        val lastSection = repository.getSectionWithBlocksOnce("k8s-ch10-sec06")
        assertNotNull("Last section (Part 10) should exist", lastSection)
        assertTrue(lastSection!!.blocks.isNotEmpty())

        // 5. Test progress, completion, and bookmarking
        val testSecId = "k8s-ch01-sec01"
        repository.markSectionRead(testSecId)
        repository.toggleCompleted(testSecId, true)
        repository.toggleBookmarked(testSecId, true)

        var progress = repository.getSectionProgress(testSecId).first()
        assertNotNull(progress)
        assertTrue(progress!!.completed)
        assertTrue(progress.bookmarked)

        // 6. Test re-upsert for duplicate prevention and progress preservation
        val savedProgress = progressDao.getAllProgress()
        db.withTransaction {
            handbookDao.deletePartsForHandbook(hbId)
            handbookDao.upsertHandbook(handbook)
            handbookDao.upsertParts(partsList)
            handbookDao.upsertChapters(chaptersList)
            handbookDao.upsertSections(sectionsList)
            handbookDao.upsertBlocks(blocksList)
            for (prog in savedProgress) {
                progressDao.upsertSectionProgress(prog)
            }
        }

        val sectionCountAfterReimport = repository.getSectionCountForHandbook("kubernetes-handbook").first()
        assertEquals("Re-importing should not duplicate sections", 78, sectionCountAfterReimport)

        progress = repository.getSectionProgress(testSecId).first()
        assertNotNull("Progress must be preserved after re-importing", progress)
        assertTrue("Completed status must be preserved", progress!!.completed)
        assertTrue("Bookmarked status must be preserved", progress.bookmarked)
    }

    @Test
    fun testFullAssetSeedingOfGitExpertiseHandbook() = runTest {
        val file = java.io.File("src/main/assets/handbook/git_expertise_handbook_odin_ready.json")
        val jsonString = if (file.exists()) file.readText() else {
            val stream = javaClass.classLoader?.getResourceAsStream("handbook/git_expertise_handbook_odin_ready.json")
                ?: javaClass.classLoader?.getResourceAsStream("assets/handbook/git_expertise_handbook_odin_ready.json")
            stream?.bufferedReader()?.use { it.readText() } ?: throw IllegalStateException("Cannot find Git handbook asset file")
        }
        val root = org.json.JSONObject(jsonString)

        val hbId = root.getString("id")
        val stackId = root.getString("stackId")
        val title = root.getString("title")
        val version = root.getString("version")
        val description = root.getString("description")

        val handbook = HandbookEntity(hbId, stackId, title, root.optString("subtitle"), version, description)

        val partsList = mutableListOf<HandbookPartEntity>()
        val chaptersList = mutableListOf<HandbookChapterEntity>()
        val sectionsList = mutableListOf<HandbookSectionEntity>()
        val blocksList = mutableListOf<HandbookBlockEntity>()

        val partsArr = root.getJSONArray("parts")
        for (p in 0 until partsArr.length()) {
            val pObj = partsArr.getJSONObject(p)
            val partId = pObj.getString("id")
            val partNum = pObj.optInt("partNumber", p + 1)
            val partTitle = pObj.getString("title")
            val partSubtitle = pObj.optString("subtitle", "")

            partsList.add(HandbookPartEntity(partId, hbId, partNum, partTitle, partSubtitle, p))

            val chArr = pObj.getJSONArray("chapters")
            for (c in 0 until chArr.length()) {
                val cObj = chArr.getJSONObject(c)
                val chId = cObj.getString("id")
                val rawChNum = cObj.optString("chapterNumber", "")
                val chNum = if (rawChNum.isNotEmpty() && !rawChNum.startsWith("Chapter") && !rawChNum.startsWith("Phase") && !rawChNum.startsWith("Vol")) {
                    "Chapter $rawChNum"
                } else {
                    rawChNum
                }
                val chTitle = cObj.getString("title")

                chaptersList.add(HandbookChapterEntity(chId, partId, chNum, chTitle, c))

                val secArr = cObj.getJSONArray("sections")
                for (s in 0 until secArr.length()) {
                    val sObj = secArr.getJSONObject(s)
                    val secId = sObj.getString("id")
                    val secNum = sObj.optString("sectionNumber", "")
                    val secTitle = sObj.getString("title")
                    val srcDoc = sObj.optString("sourceDocument", "Technical Handbook Reference")
                    val srcPage = sObj.optInt("sourcePage", 1)
                    val vNote = sObj.optString("verificationNote", "").takeIf { it.isNotEmpty() }

                    sectionsList.add(HandbookSectionEntity(secId, chId, secNum, secTitle, srcDoc, srcPage, s, vNote))

                    val blkArr = sObj.getJSONArray("blocks")
                    for (b in 0 until blkArr.length()) {
                        val bObj = blkArr.getJSONObject(b)
                        val blkId = bObj.getString("id")
                        val blkType = bObj.getString("blockType")
                        val blkTitle = bObj.optString("title", "").takeIf { it.isNotEmpty() }
                        val content = bObj.getString("content")
                        val lang = bObj.optString("codeLanguage", "").takeIf { it.isNotEmpty() }
                        val diagram = bObj.optString("diagramData", "").takeIf { it.isNotEmpty() }
                        val meta = bObj.optJSONObject("metadata")?.toString()

                        blocksList.add(HandbookBlockEntity(blkId, secId, blkType, blkTitle, content, lang, diagram, meta, b))
                    }
                }
            }
        }

        handbookDao.upsertHandbook(handbook)
        handbookDao.upsertParts(partsList)
        handbookDao.upsertChapters(chaptersList)
        handbookDao.upsertSections(sectionsList)
        handbookDao.upsertBlocks(blocksList)

        // 1. Verify Handbook entity
        val gitHandbook = repository.getHandbookById("git-handbook")
        assertNotNull("Git Handbook should exist", gitHandbook)
        assertEquals("git", gitHandbook!!.stackId)
        assertEquals("Git Expertise Handbook", gitHandbook.title)
        assertEquals("2026.2.1", gitHandbook.version)

        // 2. Verify parts and chapters
        val parts = repository.getPartsForHandbook("git-handbook").first()
        assertEquals(10, parts.size)

        var totalChapters = 0
        parts.forEach { partWithChapters ->
            totalChapters += partWithChapters.chapters.size
        }
        assertEquals(10, totalChapters)

        // 3. Verify section count = 70
        val sectionCount = repository.getSectionCountForHandbook("git-handbook").first()
        assertEquals(70, sectionCount)

        // 4. Verify all 6 required block types are present
        val blockTypes = blocksList.map { it.blockType.lowercase() }.toSet()
        val requiredTypes = listOf("explanation", "mechanism", "code_example", "comparison", "troubleshooting", "production_checklist")
        requiredTypes.forEach { reqType ->
            assertTrue("Block type $reqType should be present in Git handbook", blockTypes.contains(reqType))
        }

        // 5. Test opening sections from different parts of the handbook
        val firstSection = repository.getSectionWithBlocksOnce("git-part01-sec01")
        assertNotNull("First section (Part 1) should exist", firstSection)
        assertEquals("What Git Is", firstSection!!.section.title)
        assertTrue(firstSection.blocks.isNotEmpty())

        val midSection = repository.getSectionWithBlocksOnce("git-part05-sec01")
        assertNotNull("Mid section (Part 5) should exist", midSection)
        assertTrue(midSection!!.blocks.isNotEmpty())

        val lastSection = repository.getSectionWithBlocksOnce("git-part10-sec06")
        assertNotNull("Last section (Part 10) should exist", lastSection)
        assertTrue(lastSection!!.blocks.isNotEmpty())

        // 6. Test progress, completion, and bookmarking
        val testSecId = "git-part01-sec01"
        repository.markSectionRead(testSecId)
        repository.toggleCompleted(testSecId, true)
        repository.toggleBookmarked(testSecId, true)

        var progress = repository.getSectionProgress(testSecId).first()
        assertNotNull(progress)
        assertTrue(progress!!.completed)
        assertTrue(progress.bookmarked)

        // 7. Test re-upsert for duplicate prevention and progress preservation
        val savedProgress = progressDao.getAllProgress()
        db.withTransaction {
            handbookDao.deletePartsForHandbook(hbId)
            handbookDao.upsertHandbook(handbook)
            handbookDao.upsertParts(partsList)
            handbookDao.upsertChapters(chaptersList)
            handbookDao.upsertSections(sectionsList)
            handbookDao.upsertBlocks(blocksList)
            for (prog in savedProgress) {
                progressDao.upsertSectionProgress(prog)
            }
        }

        val sectionCountAfterReimport = repository.getSectionCountForHandbook("git-handbook").first()
        assertEquals("Re-importing should not duplicate sections", 70, sectionCountAfterReimport)

        progress = repository.getSectionProgress(testSecId).first()
        assertNotNull("Progress must be preserved after re-importing", progress)
        assertTrue("Completed status must be preserved", progress!!.completed)
        assertTrue("Bookmarked status must be preserved", progress.bookmarked)
    }

    @Test
    fun testReseedHandbookFromDiskUpdatesBlocksAndPreservesProgress() = runTest {
        val context = ApplicationProvider.getApplicationContext<Context>()
        val kum = KnowledgeUpdateManager(context)
        val testRepository = HandbookRepository(context, db, handbookDao, progressDao, kum)

        val handbook = HandbookEntity(
            id = "aws-handbook",
            stackId = "aws",
            title = "AWS Handbook",
            subtitle = "Sub",
            version = "1.0",
            description = "Desc"
        )
        val part = HandbookPartEntity("aws-part-1", "aws-handbook", 1, "Part 1", null, 0)
        val chapter = HandbookChapterEntity("aws-ch-1", "aws-part-1", "Ch 1", "Chapter 1", 0)
        val section = HandbookSectionEntity("aws-sec-1.1", "aws-ch-1", "1.1", "Global Infra", "AWS Vol 1", 1, 0)
        val initialBlock = HandbookBlockEntity("aws-blk-1.1.1", "aws-sec-1.1", "explanation", "Old Title", "Old Content", orderingIndex = 0)

        handbookDao.upsertHandbook(handbook)
        handbookDao.upsertParts(listOf(part))
        handbookDao.upsertChapters(listOf(chapter))
        handbookDao.upsertSections(listOf(section))
        handbookDao.upsertBlocks(listOf(initialBlock))

        testRepository.markSectionRead("aws-sec-1.1")
        testRepository.toggleCompleted("aws-sec-1.1", true)
        testRepository.toggleBookmarked("aws-sec-1.1", true)

        var progress = testRepository.getSectionProgress("aws-sec-1.1").first()
        assertNotNull(progress)
        assertTrue(progress!!.completed)
        assertTrue(progress.bookmarked)
        assertTrue(progress.lastReadTimestamp > 0)

        var secWithBlocks = testRepository.getSectionWithBlocksOnce("aws-sec-1.1")
        assertNotNull(secWithBlocks)
        assertEquals(1, secWithBlocks!!.blocks.size)
        assertEquals("Old Content", secWithBlocks.blocks[0].content)

        val updatedJson = """
            {
              "id": "aws-handbook",
              "stackId": "aws",
              "title": "AWS Handbook Updated",
              "subtitle": "Sub",
              "version": "1.1",
              "description": "Desc",
              "parts": [
                {
                  "id": "aws-part-1",
                  "partNumber": 1,
                  "title": "Part 1",
                  "chapters": [
                    {
                      "id": "aws-ch-1",
                      "chapterNumber": "Ch 1",
                      "title": "Chapter 1",
                      "sections": [
                        {
                          "id": "aws-sec-1.1",
                          "sectionNumber": "1.1",
                          "title": "Global Infra",
                          "sourceDocument": "AWS Vol 1",
                          "sourcePage": 1,
                          "blocks": [
                            {
                              "id": "aws-blk-1.1.1",
                              "blockType": "explanation",
                              "title": "New Title",
                              "content": "New Updated Block Content",
                              "orderingIndex": 0
                            },
                            {
                              "id": "aws-blk-1.1.2",
                              "blockType": "mechanism",
                              "title": "Added Block",
                              "content": "Newly Added Block Content",
                              "orderingIndex": 1
                            }
                          ]
                        }
                      ]
                    }
                  ]
                }
              ]
            }
        """.trimIndent()

        val cacheDir = File(context.filesDir, "ota_handbooks").apply { mkdirs() }
        File(cacheDir, "aws_handbook.json").writeText(updatedJson)

        testRepository.reseedHandbookFromDisk(listOf("aws_handbook.json"))

        secWithBlocks = testRepository.getSectionWithBlocksOnce("aws-sec-1.1")
        assertNotNull(secWithBlocks)
        assertEquals(2, secWithBlocks!!.blocks.size)
        assertEquals("New Updated Block Content", secWithBlocks.blocks[0].content)
        assertEquals("Newly Added Block Content", secWithBlocks.blocks[1].content)

        progress = testRepository.getSectionProgress("aws-sec-1.1").first()
        assertNotNull("Section progress must NOT be wiped when re-seeding", progress)
        assertTrue("Completed status must be preserved", progress!!.completed)
        assertTrue("Bookmarked status must be preserved", progress.bookmarked)
        assertTrue("Last read timestamp must be preserved", progress.lastReadTimestamp > 0)
    }
}
