package helium314.keyboard

import androidx.test.core.app.ApplicationProvider
import helium314.keyboard.latin.App
import helium314.keyboard.latin.BuildConfig
import helium314.keyboard.latin.common.Links
import helium314.keyboard.latin.common.LocaleUtils.constructLocale
import helium314.keyboard.latin.utils.getKnownDictionariesForLocale
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import java.io.File
import java.net.HttpURLConnection
import java.net.URL
import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertTrue

@RunWith(RobolectricTestRunner::class)
class XLinkTest { // Without the X, SubtypeTests fail with ClassCastException. WTF?
    @Test fun knownDictionaries() {
        if (BuildConfig.BUILD_TYPE == "runTests") return // don't spam requests to Codeberg on every PR update
        val context = ApplicationProvider.getApplicationContext<App>()
        val base = Links.DICTIONARY_URL + Links.DICTIONARY_DOWNLOAD_SUFFIX
        val cldrPrefix = base + Links.DICTIONARY_EMOJI_CLDR_SUFFIX
        val normalPrefix = base + Links.DICTIONARY_NORMAL_SUFFIX
        val actualUrls = mutableSetOf<String>()
        val expectedUrls = mutableSetOf<String>()
        val locales = mutableSetOf<String>()
        val cldrRow = Regex("cldr,([a-z0-9]+(?:_[a-z0-9]+)*)")
        val namedRow = Regex("[a-z]+_([a-z0-9]+(?:_[a-z0-9]+)*)(?:__[a-z0-9_]+)?")
        val rows = context.assets.open("dictionaries_in_dict_repo.txt").bufferedReader().use { it.readLines() }
        rows.forEachIndexed { index, row ->
            if (row.isBlank()) return@forEachIndexed
            val cldrLocale = cldrRow.matchEntire(row)
            val namedFile = namedRow.matchEntire(row)
            val locale = when {
                cldrLocale != null -> cldrLocale.groupValues[1]
                namedFile != null -> namedFile.groupValues[1]
                else -> error("Invalid dictionary catalog row ${index + 1}: $row")
            }
            val expected = if (cldrLocale != null) "${cldrPrefix}emoji_$locale.dict" else "$normalPrefix$row.dict"
            assertTrue(expectedUrls.add(expected), "Duplicate dictionary catalog entry: $row")
            locales.add(locale)
        }
        locales.forEach { locale ->
            actualUrls.addAll(getKnownDictionariesForLocale(locale.constructLocale(), context).map { it.second })
        }
        assertEquals(expectedUrls, actualUrls, "Every catalog entry must resolve to exactly its documented URL")
        // Keep the original one-group reachability check to avoid rate limiting. Experimental
        // files now live beside ordinary files and are identified by their filename suffix.
        val groups = listOf(
            actualUrls.filter { it.startsWith(cldrPrefix) },
            actualUrls.filter { it.startsWith(normalPrefix) && it.endsWith("__experimental.dict") },
            actualUrls.filter { it.startsWith(normalPrefix) && !it.endsWith("__experimental.dict") },
        )
        assertTrue(groups.all { it.isNotEmpty() }, "Dictionary reachability groups must not be empty")
        groups.random().sorted().forEach(::checkLink)
    }

    @Test fun readmeLinks() {
        val file = File("../README.md")
        val linkRegex = "(?:https?:\\/\\/.)?(?:www\\.)?[-a-zA-Z0-9@%._\\+~#=]{2,256}\\.[a-z]{2,6}\\b(?:[-a-zA-Z0-9@:%_\\+.~#?&\\/\\/=]*)".toRegex()
        val links = linkRegex.findAll(file.readText())
        links.forEach {
            if (it.value.contains("heli", true))
                checkReadmeLink(it.value.trim('.'))
        }
    }

    @Test fun layoutsLinks() {
        val file = File("../layouts.md")
        val linkRegex = "(?:https?:\\/\\/.)?(?:www\\.)?[-a-zA-Z0-9@%._\\+~#=]{2,256}\\.[a-z]{2,6}\\b(?:[-a-zA-Z0-9@:%_\\+.~#?&\\/\\/=]*)".toRegex()
        val links = linkRegex.findAll(file.readText())
        links.forEach {
            if (it.value.contains("heli", true))
                checkLink(it.value)
        }
    }

    @Test fun layoutsLinksInternal() {
        val file = File("../layouts.md")
        val internalLinkRegex = "app/src/\\b(?:[-a-zA-Z0-9@:%_\\+.~#?&\\/\\/=]*)".toRegex()
        val links = internalLinkRegex.findAll(file.readText())
        val root = File("..").canonicalFile
        val references = links.map { it.value }.toList()
        assertTrue(references.isNotEmpty(), "No internal layout references found")
        references.forEach { reference ->
            val path = reference.substringBefore('#')
            val target = File(root, path).canonicalFile
            assertTrue(target.toPath().startsWith(root.toPath()), "Reference escapes checkout: $reference")
            assertTrue(target.isFile || target.isDirectory, "Missing internal layout reference: $reference")
            if ('#' in reference) {
                assertTrue(target.isFile, "Line anchor must refer to a file: $reference")
                val anchor = Regex("L(\\d+)(?:-L(\\d+))?").matchEntire(reference.substringAfter('#'))
                assertTrue(anchor != null, "Invalid line anchor: $reference")
                val first = anchor!!.groupValues[1].toInt()
                val last = anchor.groupValues[2].ifEmpty { anchor.groupValues[1] }.toInt()
                val count = target.useLines { it.count() }
                assertTrue(first in 1..count && last in first..count, "Line anchor out of range: $reference")
            }
            // Preserve the original HTTP 200 check for upstream reference availability,
            // but use its immutable v4.2 revision and the correct tree/blob endpoint.
            val kind = if (target.isDirectory) "tree" else "blob"
            val url = URL(Links.GITHUB + "/$kind/0c60dffb03a4e2e7a37cb82210f5299f93c03979/$path")
            var status = linkResponseCode(url, "HEAD")
            for (attempt in 1..2) {
                if (status !in setOf(500, 502, 503, 504)) break
                Thread.sleep(1000L * attempt)
                status = linkResponseCode(url, "HEAD")
            }
            assertEquals(200, status, "Upstream layout reference $url")
        }
    }

    @Test fun otherLinks() {
        listOf(Links.LICENSE, Links.LAYOUT_WIKI_URL, Links.WIKI_URL, Links.CUSTOM_LAYOUTS, Links.CUSTOM_COLORS).forEach {
            checkLink(it)
        }
    }

    private fun linkResponseCode(url: URL, method: String): Int {
        val connection = url.openConnection() as HttpURLConnection
        try {
            connection.requestMethod = method
            connection.connectTimeout = 15000
            connection.readTimeout = 15000
            return connection.responseCode
        } finally {
            connection.disconnect()
        }
    }

    private fun readmeResponseCode(url: URL): Int {
        val head = linkResponseCode(url, "HEAD")
        if (head != 403 && head != 405 && head != 501) return head
        val get = linkResponseCode(url, "GET")
        println("README link $url: HEAD=$head, GET=$get")
        return get
    }

    private fun checkReadmeLink(link: String) {
        if (link.contains("wiki/"))
            return checkWikiLink(link)
        // A documentation link is opened by GET in a browser. HEAD rejection
        // is not success: require an actual HTTP 200 from the ordinary GET.
        assertEquals(200, readmeResponseCode(URL(link)), "README link $link")
    }

    private fun checkLink(link: String) {
        if (link.contains("wiki/"))
            return checkWikiLink(link)
        val url = URL(link)
        val connection = url.openConnection() as HttpURLConnection
        connection.requestMethod = "HEAD"
        if (connection.responseCode != 200)
            println("error checking $link")
        assertEquals(200, connection.responseCode)
    }

    private fun checkWikiLink(link: String) {
        val url = URL(link)
        val connection = url.openConnection() as HttpURLConnection
        if (connection.responseCode != 200)
            println("error checking $link")
        assertEquals(200, connection.responseCode)
        val text = connection.getInputStream().reader().readText()
        if ("Create new page" in text)
            println("error checking wiki $link")
        assert("Create new page" !in text)
    }
}
