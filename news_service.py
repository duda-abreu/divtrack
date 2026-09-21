import html
import re
from datetime import datetime
from email.utils import parsedate_to_datetime
from urllib.error import HTTPError, URLError
from urllib.parse import quote_plus
from urllib.request import Request, urlopen
from xml.etree import ElementTree

from database import DividendRepository
from schemas import NewsSyncResult


GOOGLE_NEWS_RSS = "https://news.google.com/rss/search"
SOURCES = {
    "Bora Investir": "borainvestir.b3.com.br",
    "Money Times": "moneytimes.com.br",
}


class NewsSyncError(RuntimeError):
    pass


def _fetch_xml(query: str) -> bytes:
    url = (
        f"{GOOGLE_NEWS_RSS}?q={quote_plus(query)}"
        "&hl=pt-BR&gl=BR&ceid=BR:pt-419"
    )
    request = Request(url, headers={"User-Agent": "DivTrack/0.3"})
    try:
        with urlopen(request, timeout=30) as response:
            return response.read()
    except (HTTPError, URLError, TimeoutError) as exc:
        raise NewsSyncError("não foi possível consultar notícias") from exc


def _plain_text(value: str | None) -> str:
    without_tags = re.sub(r"<[^>]+>", " ", value or "")
    return re.sub(r"\s+", " ", html.unescape(without_tags)).strip()


def _source(title: str) -> str:
    lowered = title.lower()
    if "money times" in lowered:
        return "Money Times"
    if "bora investir" in lowered or "b3" in lowered:
        return "Bora Investir"
    return "Mercado"


def _published(value: str | None) -> str | None:
    if not value:
        return None
    try:
        return parsedate_to_datetime(value).isoformat()
    except (TypeError, ValueError):
        return None


def sync_portfolio_news(repository: DividendRepository) -> NewsSyncResult:
    tickers = sorted({holding.ticker for holding in repository.list_holdings()})
    if not tickers:
        return NewsSyncResult(tickers=0, imported=0)

    imported = 0
    domains = " OR ".join(f"site:{domain}" for domain in SOURCES.values())
    for start in range(0, len(tickers), 8):
        batch = tickers[start : start + 8]
        symbols = " OR ".join(batch)
        query = (
            f"({symbols}) (dividendos OR proventos OR JCP) "
            f"({domains}) when:14d"
        )
        try:
            root = ElementTree.fromstring(_fetch_xml(query))
        except ElementTree.ParseError as exc:
            raise NewsSyncError("feed de notícias inválido") from exc
        for item in root.findall("./channel/item"):
            title = _plain_text(item.findtext("title"))
            summary = _plain_text(item.findtext("description"))
            combined = f"{title} {summary}".upper()
            matched = [ticker for ticker in batch if ticker in combined]
            url = (item.findtext("link") or "").strip()
            if not title or not url or not matched:
                continue
            imported += repository.save_news_article(
                title=title,
                url=url,
                source=_source(title),
                published_at=_published(item.findtext("pubDate")),
                summary=summary[:600] or None,
                matched_tickers=matched,
            )
    return NewsSyncResult(tickers=len(tickers), imported=imported)
