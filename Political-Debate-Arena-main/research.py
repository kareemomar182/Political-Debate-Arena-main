
import re
from ddgs import DDGS
from urllib.parse import urlparse


class Researcher:
    """Retrieves, filters, and ranks political research sources."""

    TRUSTED_DOMAINS = [
        "worldbank.org",
        "imf.org",
        "afdb.org",
        "ebrd.com",
        "un.org",
        "oecd.org",
        "gov.eg",
        "cbe.org.eg"
    ]

    STOP_WORDS = {
        "the", "and", "for", "with", "from", "that",
        "this", "are", "was", "were", "has", "have",
        "government", "policy", "statistics", "official",
        "data", "recent", "about", "using", "their"
    }

    def get_query_terms(self, query):
        words = re.findall(r"[a-z0-9]+", query.lower())

        return [
            word for word in words
            if len(word) > 2 and word not in self.STOP_WORDS
        ]

    def is_trusted(self, url):
        domain = (urlparse(url).hostname or "").lower()
        domain = domain.removeprefix("www.")

        return any(
            domain == trusted or domain.endswith("." + trusted)
            for trusted in self.TRUSTED_DOMAINS
        )

    def relevance_score(self, title, snippet, query_terms):
        title_words = set(re.findall(r"[a-z0-9]+", title.lower()))
        snippet_words = set(re.findall(r"[a-z0-9]+", snippet.lower()))

        score = 0

        for term in query_terms:
            if term in title_words:
                score += 3
            elif term in snippet_words:
                score += 1
            elif len(term) >= 5 and any(
                word.startswith(term[:5])
                for word in title_words | snippet_words
            ):
                score += 1

        return score

    def search(self, query, max_results=6):
        if not isinstance(query, str) or not query.strip():
            return []

        max_results = max(1, min(int(max_results), 10))
        query_terms = self.get_query_terms(query)

        search_queries = [
            f"{query} site:worldbank.org",
            f"{query} site:imf.org",
            f"{query} site:afdb.org",
            f"{query} site:ebrd.com",
            f"{query} site:un.org",
            f"{query} site:oecd.org",
            query
        ]

        collected = []
        seen_urls = set()

        try:
            with DDGS() as ddgs:
                for search_query in search_queries:
                    try:
                        results = ddgs.text(
                            search_query,
                            region="wt-wt",
                            safesearch="moderate",
                            max_results=3,
                            backend="duckduckgo"
                        )

                        for item in results or []:
                            url = (
                                item.get("href")
                                or item.get("url")
                                or ""
                            ).strip()

                            title = (
                                item.get("title")
                                or "Untitled source"
                            ).strip()

                            snippet = (
                                item.get("body")
                                or ""
                            ).strip()

                            parsed = urlparse(url)

                            if (
                                parsed.scheme not in ("http", "https")
                                or not parsed.hostname
                            ):
                                continue

                            normalized_url = url.rstrip("/").lower()

                            if normalized_url in seen_urls:
                                continue

                            seen_urls.add(normalized_url)

                            score = self.relevance_score(
                                title,
                                snippet,
                                query_terms
                            )

                            if query_terms and score == 0:
                                continue

                            collected.append({
                                "title": title,
                                "url": url,
                                "snippet": snippet,
                                "trusted": self.is_trusted(url),
                                "relevance": score
                            })

                    except Exception as search_error:
                        print(
                            f"Search query skipped: {search_error}"
                        )
                        continue

        except Exception as error:
            print(f"Research search error: {error}")
            return []

        collected.sort(
            key=lambda item: (
                item["relevance"],
                item["trusted"]
            ),
            reverse=True
        )

        cleaned = []

        for item in collected[:max_results]:
            cleaned.append({
                "id": len(cleaned) + 1,
                "title": item["title"],
                "url": item["url"],
                "snippet": item["snippet"],
                "trusted": item["trusted"]
            })

        return cleaned

    @staticmethod
    def format_sources(sources):
        if not sources:
            return (
                "No external research sources were retrieved. "
                "Do not invent statistics or citations."
            )

        formatted = []

        for source in sources:
            source_type = (
                "Recognized institutional domain"
                if source.get("trusted")
                else "Other web source"
            )

            formatted.append(
                f"[Source {source['id']}]\n"
                f"Title: {source['title']}\n"
                f"URL: {source['url']}\n"
                f"Source type: {source_type}\n"
                f"Search snippet (not independently verified): "
                f"{source['snippet']}\n"
                "Use only information supported by this evidence. "
                "Do not assume that a search snippet verifies "
                "a statistic or its publication date."
            )

        return "\n\n".join(formatted)
