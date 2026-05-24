import os
import tempfile
from Brother import load_chunks, parse_chunks


def sorted_chunks(chunks):
    return sorted(chunks, key=lambda chunk: (chunk["source"], chunk["title"]))


def test_parse_chunks_single_section():
    content = """## Pets\nCat is soft."""
    expected = [
        {"title": "Pets", "content": "Cat is soft.", "source": "file.md"}
    ]
    assert parse_chunks(content, "file.md") == expected


def test_parse_chunks_multiple_sections():
    content = """## Heroes\nMario is brave.\n## Villains\nBowser is mean."""
    expected = [
        {"title": "Heroes", "content": "Mario is brave.", "source": "file.md"},
        {"title": "Villains", "content": "Bowser is mean.", "source": "file.md"},
    ]
    assert parse_chunks(content, "file.md") == expected


def test_parse_chunks_section_without_body():
    content = """## Title Only\n"""
    expected = [
        {"title": "Title Only", "content": "", "source": "file.md"}
    ]
    assert parse_chunks(content, "file.md") == expected


def test_parse_chunks_body_preserves_lines():
    content = """## Facts\nLine one.\nLine two.\n## More\nAnother item."""
    expected = [
        {"title": "Facts", "content": "Line one.\nLine two.", "source": "file.md"},
        {"title": "More", "content": "Another item.", "source": "file.md"},
    ]
    assert parse_chunks(content, "file.md") == expected


def test_load_chunks_reads_markdown_files():
    with tempfile.TemporaryDirectory() as temp_dir:
        file_a = os.path.join(temp_dir, "a.md")
        file_b = os.path.join(temp_dir, "b.md")
        non_md = os.path.join(temp_dir, "ignore.txt")

        with open(file_a, "w", encoding="utf-8") as f:
            f.write("## A\nAlpha\n## B\nBeta")
        with open(file_b, "w", encoding="utf-8") as f:
            f.write("## C\nCharlie")
        with open(non_md, "w", encoding="utf-8") as f:
            f.write("Should be ignored")

        chunks = load_chunks(temp_dir)
        expected = [
            {"title": "A", "content": "Alpha", "source": "a.md"},
            {"title": "B", "content": "Beta", "source": "a.md"},
            {"title": "C", "content": "Charlie", "source": "b.md"},
        ]
        assert sorted_chunks(chunks) == sorted_chunks(expected)
