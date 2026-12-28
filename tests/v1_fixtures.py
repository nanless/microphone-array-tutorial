"""Frozen v1 chapter prose used only as Markdown-renderer contract fixtures.

The paragraph/list/equation structure tests exercise ``scripts.build_site.render``
on real, historically tricky passages (nested lists, display equations next to
prose, tables with scoped budgets). Those passages were rewritten in the 2.0
book, so the original text is kept verbatim under ``tests/fixtures/chapters_v1``
and is rendered under the *current* chapter path. Renderer regressions stay
guarded without pinning the current prose.
"""
from pathlib import Path

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "chapters_v1"


def v1_source(path):
    path = Path(path)
    folder = {"chapters": "chapters_v1", "chapters_en": "chapters_en_v1"}.get(path.parent.name)
    frozen = FIXTURES.parent / folder / path.name if folder else None
    if frozen is not None and frozen.is_file():
        return frozen.read_text(encoding="utf-8")
    return path.read_text(encoding="utf-8")
