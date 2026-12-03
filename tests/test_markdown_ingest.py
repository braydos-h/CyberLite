from __future__ import annotations

from pathlib import Path

from cyberlite.data.markdown import segment_markdown
from cyberlite.data.sources import SourceRegistry, normalize_source


def test_heading_segmentation_preserves_code_and_removes_nav(
    tmp_path: Path, repo_root: Path
) -> None:
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "guide.md").write_text(
        """# Secure configuration

[Home](../index.md) | [Next](next.md)

## SSH

Use key-based authentication and restrict source addresses.Use key-based authentication and restrict source addresses.Use key-based authentication and restrict source addresses.Use key-based authentication and restrict source addresses.

```bash
# This is a code comment, not a heading
PermitRootLogin no
AllowUsers deploy
```

[Back to top](#top)

## Logging

Forward authentication events to a central collector and alert on repeated failures.Forward authentication events to a central collector and alert on repeated failures.Forward authentication events to a central collector and alert on repeated failures.Forward authentication events to a central collector and alert on repeated failures.
"""
        * 3,
        encoding="utf-8",
    )
    from dataclasses import replace

    spec = replace(
        SourceRegistry.load(repo_root / "data" / "sources.yaml").get("owasp_cheatsheets"),
        options={"min_section_chars": 50},
    )
    records = normalize_source(docs, spec)
    assert records
    assert all(record.license == "CC-BY-SA-4.0" for record in records)
    ssh = [record for record in records if "SSH" in record.metadata["heading"]]
    assert ssh
    assert "```bash" in ssh[0].response
    assert "PermitRootLogin no" in ssh[0].response
    assert "[Back to top]" not in ssh[0].response
    assert "code comment, not a heading" in ssh[0].response
    assert ssh[0].metadata["code_blocks"] >= 1
    # Sections from one document share a leakage-control group.
    assert len({record.metadata["group"] for record in records}) == 1


def test_directory_ingestion_is_recursive_and_deterministic(tmp_path: Path) -> None:
    root = tmp_path / "docs"
    (root / "nested").mkdir(parents=True)
    body = "A precise defensive explanation with verification steps and conditions. " * 8
    (root / "a.md").write_text(f"# A\n\n{body}", encoding="utf-8")
    (root / "nested" / "b.md").write_text(f"# B\n\n{body}", encoding="utf-8")
    from dataclasses import replace

    from cyberlite.data.sources import SourceRegistry

    spec = SourceRegistry.load(Path(__file__).resolve().parents[1] / "data" / "sources.yaml").get(
        "owasp_cheatsheets"
    )
    spec = replace(spec, options={"min_section_chars": 100})
    first = normalize_source(root, spec)
    second = normalize_source(root, spec)
    assert {record.metadata["document"] for record in first} == {"a.md", "b.md"}
    assert [record.id for record in first] == [record.id for record in second]


def test_long_section_splits_outside_code_fences() -> None:
    code = "```python\n" + "\n".join(f"print({index})" for index in range(100)) + "\n```"
    paragraph = "A long paragraph about defensive verification. " * 30
    text = f"# Topic\n\n{paragraph}\n\n{code}\n\n{paragraph}"
    sections = segment_markdown(text, min_section_chars=50, max_section_chars=300)
    assert len(sections) > 1
    combined = "\n".join(section.body for section in sections)
    assert combined.count("```") % 2 == 0
    assert "print(99)" in combined


def test_inline_code_keeps_generic_types_while_html_is_removed() -> None:
    text = (
        "# Rust\n\n"
        "Use `Result<T, E>` and ``Vec<Option<T>>`` for values. "
        "<em>Important</em>: keep the generic parameters in examples. "
        "See [`Result<T, E>`][result] for a return type.\n\n"
        "```rust\nlet x: Option<Vec<T>> = None;\n```\n"
    )
    sections = segment_markdown(text, min_section_chars=10)
    body = sections[0].body
    assert body.count("`Result<T, E>`") == 2
    assert "``Vec<Option<T>>``" in body
    assert "<em>" not in body and "Important" in body
    assert "Option<Vec<T>>" in body


def test_explicit_heading_preservation_keeps_default_boilerplate_filter() -> None:
    text = (
        "# Overview\n\n" + "Overview text. " * 20 + "\n\n"
        "## License\n\n" + "A substantive license check. " * 15 + "\n\n"
        "## Contributors\n\n" + "A substantive contributor check. " * 15 + "\n\n"
        "## Acknowledgments\n\n" + "Acknowledgment boilerplate. " * 15
    )
    default = segment_markdown(text, min_section_chars=50)
    assert [section.heading for section in default] == ["Overview"]
    preserved = segment_markdown(
        text, min_section_chars=50, preserve_headings=("License", "Contributors")
    )
    assert [section.heading for section in preserved] == ["Overview", "License", "Contributors"]


def test_source_options_can_preserve_substantive_boilerplate_heading(
    tmp_path: Path, repo_root: Path
) -> None:
    from dataclasses import replace

    file_path = tmp_path / "checks.md"
    file_path.write_text(
        "## License\n\n" + "A substantive license check and its limitations. " * 8,
        encoding="utf-8",
    )
    spec = SourceRegistry.load(repo_root / "data" / "sources.yaml").get("owasp_cheatsheets")
    assert not normalize_source(file_path, spec)
    spec = replace(spec, options={"preserve_headings": ["License"]})
    records = normalize_source(file_path, spec)
    assert len(records) == 1
    assert records[0].metadata["heading"] == "License"


def test_opt_in_safe_link_preservation_and_relative_resolution() -> None:
    text = """# Guidance

Read [documentation](../guide.md#setup), [section](#checks), and
[external](https://example.org/guide). Avoid [script](javascript:alert(1)),
[protocol relative](//evil.example/a), [credentials](https://user:pass@example.org/x),
[invalid](https://[broken), and ![image](https://example.org/a.png).

[See security guidance](https://example.org/security)

[Back to top](#top)

```text
[not a link](javascript:alert(1))
```
"""
    default = segment_markdown(text, min_section_chars=10)[0].body
    assert "https://example.org/guide" not in default
    body = segment_markdown(
        text, min_section_chars=10, link_base="https://example.com/docs/checks.md"
    )[0].body
    assert "[documentation](https://example.com/guide.md#setup)" in body
    assert "[section](https://example.com/docs/checks.md#checks)" in body
    assert "[external](https://example.org/guide)" in body
    assert "[See security guidance](https://example.org/security)" in body
    assert "[Back to top]" not in body
    assert "[script](" not in body and "[credentials](" not in body
    assert "[protocol relative](" not in body and "![image]" not in body
    assert "[invalid](" not in body
    assert "[not a link](javascript:alert(1))" in body


def test_included_heading_retains_all_split_parts(tmp_path: Path, repo_root: Path) -> None:
    from dataclasses import replace

    file_path = tmp_path / "checks.md"
    paragraphs = [f"Paragraph {i}: " + "grounded technical explanation " * 8 for i in range(4)]
    file_path.write_text("## Details\n\n" + "\n\n".join(paragraphs), encoding="utf-8")
    spec = SourceRegistry.load(repo_root / "data" / "sources.yaml").get("owasp_cheatsheets")
    spec = replace(
        spec,
        options={
            "include_headings": ["Details"],
            "min_section_chars": 120,
            "max_section_chars": 350,
        },
    )
    records = normalize_source(file_path, spec)
    assert len(records) == 4
    assert all(f"Paragraph {i}:" in records[i].response for i in range(4))


def test_source_option_preserves_resolved_links(tmp_path: Path, repo_root: Path) -> None:
    from dataclasses import replace

    file_path = tmp_path / "checks.md"
    file_path.write_text(
        "## Guidance\n\n" + "Refer to [guidance](./details) for the full context. " * 8,
        encoding="utf-8",
    )
    spec = SourceRegistry.load(repo_root / "data" / "sources.yaml").get("owasp_cheatsheets")
    spec = replace(
        spec, homepage="https://example.org/docs/checks", options={"preserve_links": True}
    )
    records = normalize_source(file_path, spec)
    assert len(records) == 1
    assert "[guidance](https://example.org/docs/details)" in records[0].response
