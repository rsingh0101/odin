package io.github.rsingh0101.odin.core.network

data class OfficialSource(
    val id: String,
    val name: String,
    val technology: String,
    val feedUrl: String,
    val docUrl: String,
    val isVerified: Boolean = true
)

object OfficialSourceRegistry {
    val SOURCES = listOf(
        OfficialSource(
            id = "k8s-release",
            name = "Kubernetes Official Blog & Releases",
            technology = "Kubernetes",
            feedUrl = "https://kubernetes.io/feed.xml",
            docUrl = "https://kubernetes.io/docs/home/"
        ),
        OfficialSource(
            id = "aws-whats-new",
            name = "AWS What's New",
            technology = "AWS",
            feedUrl = "https://aws.amazon.com/about-aws/whats-new/recent/feed/",
            docUrl = "https://aws.amazon.com/documentation/"
        ),
        OfficialSource(
            id = "gcp-release-notes",
            name = "Google Cloud Release Notes",
            technology = "GCP",
            feedUrl = "https://cloud.google.com/feeds/gcp-release-notes.xml",
            docUrl = "https://cloud.google.com/docs"
        ),
        OfficialSource(
            id = "go-blog",
            name = "Go Programming Language Blog",
            technology = "Go",
            feedUrl = "https://go.dev/blog/feed.atom",
            docUrl = "https://go.dev/doc/"
        ),
        OfficialSource(
            id = "linux-kernel-lwn",
            name = "Linux Kernel News (LWN)",
            technology = "Linux",
            feedUrl = "https://lwn.net/headlines/rss",
            docUrl = "https://kernel.org/"
        ),
        OfficialSource(
            id = "github-devops-blog",
            name = "GitHub Engineering & DevOps Blog",
            technology = "DevOps & CI/CD",
            feedUrl = "https://github.blog/feed/",
            docUrl = "https://docs.github.com/en/actions"
        ),
        OfficialSource(
            id = "cisa-vulnerabilities",
            name = "CISA Known Exploited Vulnerabilities",
            technology = "Cloud & Infrastructure Security",
            feedUrl = "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json",
            docUrl = "https://www.cisa.gov/"
        )
    )
}