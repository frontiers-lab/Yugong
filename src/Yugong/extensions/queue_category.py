"""Swap the public-test cleanup queue category after a sandbox page is cleaned.

Enabled only when ``queue_done_category`` is configured.  The processor has
already filtered pages by ``queue_allowed_prefixes``; the check here is defence
in depth.  The sort key (``[[Category:X|key]]``) is preserved.
"""

from __future__ import annotations

from src.Yugong.core.settings import (
    bare_category_name,
    settings,
    title_matches_prefixes,
)
from src.Yugong.core.wikitext import Wikitext
from src.Yugong.utilities.mark_job_intro import intro, job

_CATEGORY_PREFIXES: tuple[str, ...] = (
    "category:", "分类:", "分類:", "catégorie:",
)


def _category_bare(title: str) -> str | None:
    """Return the bare category name, or ``None`` for a non-category link."""
    text = str(title).strip()
    if text.startswith(":"):
        # ``[[:Category:X]]`` is a link, not a category membership.
        return None
    folded = text.casefold()
    for prefix in _CATEGORY_PREFIXES:
        if folded.startswith(prefix):
            return text[len(prefix):].strip()
    return None


@job
def queue_category_job(wikitext: Wikitext) -> None:
    """Replace ``Category:<queue>`` with ``Category:<done>`` on allowed pages."""
    done = bare_category_name(settings.queue_done_category)
    source = bare_category_name(settings.category)
    if not done or not source:
        return
    if not title_matches_prefixes(wikitext.title, settings.queue_allowed_prefixes):
        return

    links = [
        (link, _category_bare(str(link.title)))
        for link in wikitext.wikilinks()
    ]
    already_done = any(
        bare is not None and bare.casefold() == done.casefold()
        for _link, bare in links
    )

    for link, bare in links:
        if bare is None or bare.casefold() != source.casefold():
            continue
        if already_done:
            wikitext.wikitext.remove(link)
        else:
            link.title = f"Category:{done}"
            already_done = True


@intro
def queue_category_intro() -> str:
    if not str(settings.queue_done_category).strip():
        return "Queue category: disabled (queue_done_category is empty)"
    return (
        f"Queue category: {settings.category} → {settings.queue_done_category} "
        f"for {', '.join(settings.queue_allowed_prefixes)}"
    )
