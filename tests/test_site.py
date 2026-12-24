"""Offline checks for the published site and the competency framework."""
import json
import pathlib
import re
import subprocess
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / "data" / "referentiel.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("script", ["sync_sources.py", "build_site.py"])
def test_generated_pages_are_up_to_date(script):
    run = subprocess.run([sys.executable, str(ROOT / "build" / script), "--check"], capture_output=True, text=True)
    assert run.returncode == 0, run.stderr


def test_root_copy_of_evidence_lab_matches():
    assert (ROOT / "evidence-lab.html").read_bytes() == (ROOT / "docs" / "evidence-lab.html").read_bytes()


def walk(node, path=""):
    if isinstance(node, dict):
        if "fr" in node or "en" in node:
            yield path, node
        else:
            for k, v in node.items():
                yield from walk(v, f"{path}/{k}")
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from walk(v, f"{path}/{i}")


def test_every_text_exists_in_both_languages():
    for path, text in walk(DATA):
        assert set(text) == {"fr", "en"} and all(v.strip() for v in text.values()), path


def test_framework_follows_its_own_rules():
    scales = {s["id"] for s in DATA["cefr"]}
    assert 4 <= len(DATA["competences"]) <= 6
    for c in DATA["competences"]:
        assert 3 <= len(c["components"]) <= 6
        assert all(x["fr"].startswith("en ") for x in c["components"]), c["id"]
        assert 2 <= len(c["situations"]) <= 4
        assert len(c["levels"]) == 3
        assert all(3 <= len(level["ac"]) <= 6 for level in c["levels"])
        assert set(c["scales"]) <= scales
        example = c["example"]
        assert example["level"] in (1, 2, 3)
        targeted = example["ac_targeted"]
        assert targeted and max(targeted) < len(c["levels"][example["level"] - 1]["ac"])


def test_cefr_landmarks_cover_a2_to_c1():
    for scale in DATA["cefr"]:
        assert {"A2", "B1", "B2", "C1"} <= set(scale), scale["id"]


def test_prompts_do_not_judge_authorship_from_style():
    for path in ("src/agents/assessment/agent.md", "skills/assessment/SKILL.md", "docs/studio.html"):
        assert "INTEGRITY FLAG" not in (ROOT / path).read_text(encoding="utf-8")


def test_local_links_exist():
    for page in (ROOT / "docs").glob("*.html"):
        for link in re.findall(r'(?:href|src)="(?!https?:|#|data:|mailto:)([^"#?]+)', page.read_text(encoding="utf-8")):
            assert (page.parent / link).exists(), f"{page.name}: {link}"


def test_workshop_content_is_complete():
    content = json.loads((ROOT / "data" / "atelier.json").read_text(encoding="utf-8"))
    for path, text in walk(content):
        assert set(text) == {"fr", "en"} and all(v.strip() for v in text.values()), path
    ids = {c["id"] for c in DATA["competences"]}
    assert set(content["tasks"]) == set(content["phrases"]) == ids
    for tasks in content["tasks"].values():
        assert len(tasks) == 3
        for task in tasks:
            assert len(task["traces"]) == 3
            assert task["uses"] and set(task["uses"]) <= set(content["help"])
            assert set(task["note"]) == {"article", "theme"}
            for lang in ("fr", "en"):
                assert set(re.findall(r"{(\w+)}", task["task"][lang])) <= {"public", "decider"}
    assert {s["id"] for s in DATA["cefr"]} == set(content["scale_group"])
    for group, _, _ in content["language_groups"]:
        assert set(content["help"][group]) == {"A2", "B1", "B2", "C1"}


def test_pages_load_nothing_from_third_parties():
    for name in ("index", "atelier", "referentiel", "apc"):
        page = (ROOT / "docs" / f"{name}.html").read_text(encoding="utf-8")
        assert not re.findall(r'<(?:script|img|video|source|iframe)[^>]+src="https?:', page)
        assert not re.findall(r'<link[^>]+rel="(?:stylesheet|preload)"[^>]+href="https?:', page)
