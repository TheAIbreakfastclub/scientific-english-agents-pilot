"""Embed the pedagogical sources of src/ into docs/studio.html.

Usage: python build/sync_sources.py [--check]
--check exits with status 1 when the page is out of date (used by the tests).
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGE = ROOT / "docs" / "studio.html"
BLOCK = re.compile(r'(<script type="application/json" id="sea-workspace-data">)(.*?)(</script>)', re.S)


def rendered():
    page = PAGE.read_text(encoding="utf-8")
    bundle = json.loads(BLOCK.search(page)[2])
    bundle["sources"] = {
        path: (ROOT / path).read_text(encoding="utf-8") for path in bundle["sources"]
    }
    data = json.dumps(bundle, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return page, BLOCK.sub(lambda m: m[1] + data + m[3], page)


if __name__ == "__main__":
    before, after = rendered()
    if "--check" in sys.argv:
        sys.exit(0 if before == after else "docs/studio.html is out of date: run build/sync_sources.py")
    PAGE.write_text(after, encoding="utf-8")
