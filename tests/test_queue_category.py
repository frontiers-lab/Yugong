"""The public-test cleanup queue category swap."""

from __future__ import annotations

import unittest
from unittest import mock

from src.Yugong.extensions import queue_category
from tests.support import run_job

ALLOWED = ["User:LEMON-bot/", "Template:沙盒/"]


def run(
    text: str,
    *,
    title: str = "User:LEMON-bot/test/1",
    category: str = "Yugong待清理页面",
    done: str = "Yugong已清理页面",
    prefixes: list[str] | None = None,
) -> str:
    with mock.patch.object(queue_category.settings, "category", category), \
         mock.patch.object(queue_category.settings, "queue_done_category", done), \
         mock.patch.object(
             queue_category.settings, "queue_allowed_prefixes", prefixes or ALLOWED
         ):
        return run_job(queue_category.queue_category_job, text, title=title)


class QueueCategoryTest(unittest.TestCase):
    def test_source_category_becomes_done(self) -> None:
        self.assertEqual(
            run("[[Category:Yugong待清理页面]]"),
            "[[Category:Yugong已清理页面]]",
        )

    def test_sort_key_is_preserved(self) -> None:
        self.assertEqual(
            run("[[Category:Yugong待清理页面|foo]]"),
            "[[Category:Yugong已清理页面|foo]]",
        )

    def test_duplicate_source_links_leave_one_done_link(self) -> None:
        text = "[[Category:Yugong待清理页面]]\n[[Category:Yugong待清理页面]]"
        self.assertEqual(
            run(text),
            "[[Category:Yugong已清理页面]]\n",
        )

    def test_existing_done_link_removes_the_source_link(self) -> None:
        text = "[[Category:Yugong已清理页面]]\n[[Category:Yugong待清理页面]]"
        self.assertEqual(run(text), "[[Category:Yugong已清理页面]]\n")

    def test_no_source_link_is_a_no_op(self) -> None:
        text = "只是正文\n[[Category:其他]]"
        self.assertEqual(run(text), text)

    def test_disallowed_title_is_left_alone(self) -> None:
        text = "[[Category:Yugong待清理页面]]"
        self.assertEqual(run(text, title="Template:Other/1"), text)

    def test_empty_done_category_is_a_no_op(self) -> None:
        text = "[[Category:Yugong待清理页面]]"
        self.assertEqual(run(text, done=""), text)

    def test_leading_colon_link_is_not_a_membership(self) -> None:
        text = "[[:Category:Yugong待清理页面]]"
        self.assertEqual(run(text), text)

    def test_chinese_category_prefix_is_accepted(self) -> None:
        self.assertEqual(
            run("[[分类:Yugong待清理页面]]"),
            "[[Category:Yugong已清理页面]]",
        )


if __name__ == "__main__":
    unittest.main()
