from pathlib import Path

from check_private import load_config, scan

CFG = load_config(Path(__file__).with_name("privacy.example.json"))


def build(tmp_path, files: dict[str, str]) -> Path:
    for name, text in files.items():
        p = tmp_path / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
    return tmp_path


def test_a_clean_build_passes(tmp_path):
    root = build(tmp_path, {"index.html": "<p>Welcome</p><footer>Created by Example Creator</footer>",
                            "privacy.html": "We use ExampleAI for feedback."})
    assert scan(root, CFG) == []


def test_agent_notes_and_env_files_are_blocked(tmp_path):
    root = build(tmp_path, {"NOTES.md": "x", "assets/.env.local": "x"})
    assert len(scan(root, CFG)) == 2


def test_blocked_text_is_found(tmp_path):
    root = build(tmp_path, {"app.js": "// internal-only: remove before launch"})
    assert "blocked text" in scan(root, CFG)[0]


def test_private_name_only_as_creator_credit(tmp_path):
    root = build(tmp_path, {"a.html": "Created by Example Creator", "b.js": "const owner = 'Sample Owner'"})
    problems = scan(root, CFG)
    assert len(problems) == 1 and problems[0].startswith("b.js")


def test_limited_word_only_on_its_pages(tmp_path):
    root = build(tmp_path, {"privacy.html": "ExampleAI", "home.html": "Powered by ExampleAI"})
    problems = scan(root, CFG)
    assert len(problems) == 1 and problems[0].startswith("home.html")
