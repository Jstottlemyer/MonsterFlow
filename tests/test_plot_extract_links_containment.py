"""Regression: Plot Markdown link extraction remains inside the repository."""
import tempfile
import unittest
from pathlib import Path

from scripts._plot_annotations import extract_links


class ExtractLinksContainmentTests(unittest.TestCase):
    def test_relative_internal_links_allowed_but_escapes_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            top = Path(temp)
            root = top / "repo"
            docs = root / "docs"
            docs.mkdir(parents=True)
            (root / "overview.md").write_text("internal")
            (docs / "scene.md").write_text("scene")
            (top / "secret.md").write_text("outside")
            (docs / "good-link").symlink_to(root / "overview.md")
            (docs / "bad-link").symlink_to(top / "secret.md")
            chapter = docs / "plot.md"
            chapter.write_text(
                "[parent](../overview.md) [same](scene.md#intro) "
                "[within](good-link) [escape](../../secret.md) "
                "[symlink](bad-link) [absolute](" + str(top / "secret.md") + ") "
                "[url](https://example.org/a) [scheme](file:../overview.md) "
                "[win](C:\\secret.md)"
            )
            self.assertEqual(
                extract_links(str(chapter), repo_root=str(root)),
                ["overview.md", "docs/scene.md"],
            )

    def test_auto_detects_worktree_gitfile_and_contains_links(self):
        # Linked worktrees use a .git pointer file, not a .git directory.
        with tempfile.TemporaryDirectory() as temp:
            top = Path(temp)
            root = top / "worktree"
            docs = root / "docs"
            docs.mkdir(parents=True)
            (root / ".git").write_text("gitdir: ../common/.git/worktrees/worktree\n")
            (root / "overview.md").write_text("inside")
            (top / "secret.md").write_text("outside")
            chapter = docs / "plot.md"
            chapter.write_text("[inside](../overview.md) [escape](../../secret.md)")
            self.assertEqual(extract_links(str(chapter)), ["overview.md"])

    def test_outside_chapter_and_sibling_prefix_fail_closed(self):
        with tempfile.TemporaryDirectory() as temp:
            top = Path(temp)
            root = top / "repo"
            docs = root / "docs"
            docs.mkdir(parents=True)
            sibling = top / "repo-escape"
            sibling.mkdir()
            (sibling / "secret.md").write_text("secret")
            chapter = docs / "plot.md"
            chapter.write_text("[escape](../../repo-escape/secret.md)")
            self.assertEqual(extract_links(str(chapter), repo_root=str(root)), [])
            with self.assertRaisesRegex(ValueError, "outside repository root"):
                extract_links(str(sibling / "secret.md"), repo_root=str(root))


    def test_link_extraction_ignores_inline_code_examples(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for name in ("example.md", "real.md"):
                (root / name).write_text(name)
            chapter = root / "plot.md"
            chapter.write_text(
                "`[inline](example.md)` [real](real.md)\n"
                "``[long](example.md)``\n"
                "`[multiline](example.md)\ncontinued`\n"
            )
            self.assertEqual(
                extract_links(str(chapter), repo_root=str(root)),
                ["real.md"],
            )

    def test_escaped_open_bracket_is_not_a_link(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "example.md").write_text("example")
            (root / "real.md").write_text("real")
            chapter = root / "plot.md"
            for markdown, expected in (
                (r"\[literal](example.md) [real](real.md)", ["real.md"]),
                (r"\\[valid](example.md) [real](real.md)", ["example.md", "real.md"]),
            ):
                with self.subTest(markdown=markdown):
                    chapter.write_text(markdown)
                    self.assertEqual(
                        extract_links(str(chapter), repo_root=str(root)), expected,
                    )

    def test_link_extraction_ignores_fenced_markdown_examples(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "repo"
            docs = root / "docs"
            docs.mkdir(parents=True)
            for name in ("inside.md", "example.md", "after.md"):
                (docs / name).write_text(name)
            chapter = docs / "plot.md"
            chapter.write_text(
                "[before](inside.md)\n"
                "```md\n[example](example.md)\n```\n"
                "[after](after.md)\n"
                "~~~txt\n[another example](example.md)\n~~~\n"
            )
            self.assertEqual(
                extract_links(str(chapter), repo_root=str(root)),
                ["docs/inside.md", "docs/after.md"],
            )


    def test_quoted_markdown_titles_are_not_part_of_local_paths(self):
        # Standard Markdown link titles must not be interpreted as filenames.
        with tempfile.TemporaryDirectory() as temp:
            top = Path(temp)
            root = top / "repo"
            root.mkdir()
            (root / "scene.md").write_text("inside")
            (top / "secret.md").write_text("outside")
            chapter = root / "plot.md"
            chapter.write_text(
                "[double](scene.md \"Scene #1\") "
                "[single](scene.md 'another title') "
                "[escape](../secret.md \"outside\") "
                "[url](https://example.org/scene \"remote\") "
                '`[code](scene.md "not a link")`'
            )
            self.assertEqual(extract_links(str(chapter), repo_root=str(root)), ["scene.md"])


    def test_escaped_quotes_in_titles_are_not_part_of_local_paths(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "double.md").touch()
            (root / "single.md").touch()
            chapter = root / "plot.md"
            chapter.write_text(
                r'[double](double.md "Scene \"Draft\" notes")' "\n"
                r"[single](single.md 'Writer\'s notes')" "\n"
            )
            self.assertEqual(
                extract_links(str(chapter), repo_root=str(root)),
                ["double.md", "single.md"],
            )

    def test_literal_apostrophe_inside_angle_bracket_destination(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            filename = "Scene 'draft notes.md"
            (root / filename).touch()
            chapter = root / "plot.md"
            chapter.write_text(f'[draft](<{filename}> "Review notes")' "\n")
            self.assertEqual(extract_links(str(chapter), repo_root=str(root)), [filename])

    def test_angle_bracket_destinations_with_spaces_titles_and_fragments(self):
        # Contained paths with spaces use standard Markdown angle destinations.
        with tempfile.TemporaryDirectory() as temp:
            top = Path(temp)
            root = top / "repo"
            root.mkdir()
            (root / "scene one.md").write_text("inside")
            (root / "plain.md").write_text("plain")
            (top / "secret.md").write_text("outside")
            chapter = root / "plot.md"
            chapter.write_text(
                '[space](<scene one.md>) '
                '[title](<scene one.md> "Scene Title") '
                '[fragment](<scene one.md#section>) '
                '[plain](plain.md) '
                '[escape](<../secret.md>) '
                '[url](<https://example.org/scene>)'
            )
            self.assertEqual(
                extract_links(str(chapter), repo_root=str(root)),
                ["scene one.md", "plain.md"],
            )



    def test_parentheses_in_angle_bracket_destinations(self):
        # Markdown angle destinations can include literal closing parentheses.
        with tempfile.TemporaryDirectory() as temp:
            top = Path(temp)
            root = top / "repo"
            root.mkdir()
            (root / "scene (draft).md").write_text("inside")
            (root / "ordinary.md").write_text("ordinary")
            (top / "secret (draft).md").write_text("outside")
            chapter = root / "plot.md"
            chapter.write_text(
                '[draft](<scene (draft).md>) '
                '[title](<scene (draft).md> "Review (v2)") '
                '[ordinary](ordinary.md) '
                '[escape](<../secret (draft).md>) '
                '[url](<https://example.org/a(b)>)'
            )
            self.assertEqual(
                extract_links(str(chapter), repo_root=str(root)),
                ["scene (draft).md", "ordinary.md"],
            )



    def test_bare_destinations_balance_parentheses_and_quoted_titles(self):
        # Ordinary Markdown bare link targets may contain balanced parentheses.
        with tempfile.TemporaryDirectory() as temp:
            top = Path(temp)
            root = top / "repo"
            root.mkdir()
            for name in ("scene_(draft).md", "scene_(part(v2)).md", "it's.md", "ordinary.md"):
                (root / name).write_text(name)
            (top / "secret_(draft).md").write_text("outside")
            chapter = root / "plot.md"
            chapter.write_text(
                '[draft](scene_(draft).md) '
                '[nested](scene_(part(v2)).md "Review (v2)") '
                "[apostrophe](it's.md) "
                '[outside](../secret_(draft).md) '
                '[remote](https://example.org/a(b)) '
                '[ordinary](ordinary.md)'
            )
            self.assertEqual(
                extract_links(str(chapter), repo_root=str(root)),
                ["scene_(draft).md", "scene_(part(v2)).md", "it's.md", "ordinary.md"],
            )


    def test_markdown_escaped_parentheses_resolve_inside_root_only(self):
        # Escaped '(' and ')' denote filename punctuation, not path separators.
        with tempfile.TemporaryDirectory() as temp:
            top = Path(temp)
            root = top / "repo"
            root.mkdir()
            (root / "scene_(draft).md").write_text("inside")
            (root / "scene (draft).md").write_text("inside")
            (top / "secret(draft).md").write_text("outside")
            chapter = root / "plot.md"
            chapter.write_text(
                r"[bare](scene_\(draft\).md) "
                r"[angle](<scene \(draft\).md>) "
                r"[escape](../secret\(draft\).md)"
            )
            self.assertEqual(
                extract_links(str(chapter), repo_root=str(root)),
                ["scene_(draft).md", "scene (draft).md"],
            )

if __name__ == "__main__":
    unittest.main()
