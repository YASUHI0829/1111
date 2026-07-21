from pathlib import Path


def test_static_workbench_assets_exist() -> None:
    for name in ("index.html", "styles.css", "app.js"):
        path = Path("web") / name
        assert path.exists()
        assert path.stat().st_size > 1_000


def test_workbench_exposes_engineering_controls() -> None:
    html = Path("web/index.html").read_text(encoding="utf-8")
    script = Path("web/app.js").read_text(encoding="utf-8")
    assert "Run engineering workflow" in html
    assert "INVOLUTE MESH PREVIEW" in html
    assert "function toothPolygon" in script
    assert "GBX-FORMAL-STANDARD-001" in script
