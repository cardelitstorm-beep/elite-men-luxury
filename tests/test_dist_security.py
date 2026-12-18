from __future__ import annotations

from pathlib import Path

import pytest

from scripts.build_public_dist import build_public_dist


def make_public_inputs(root: Path, *, products: str = "[]") -> None:
    (root / "index.html").write_text("<h1>MODAVO</h1>", encoding="utf-8")
    (root / "catalogo-publico.json").write_text(
        '{"products": ' + products + '}',
        encoding="utf-8",
    )


def test_dist_excludes_internal_files(tmp_path: Path) -> None:
    make_public_inputs(tmp_path)
    (tmp_path / "inventario.csv").write_text("id_link\n146\n", encoding="utf-8")
    (tmp_path / "manifesto_146.json").write_text("{}", encoding="utf-8")

    dist = tmp_path / "dist"
    copied = build_public_dist(
        tmp_path,
        dist,
        ["index.html", "catalogo-publico.json"],
    )

    assert set(copied) == {"index.html", "catalogo-publico.json"}
    assert sorted(p.name for p in dist.iterdir()) == [
        "catalogo-publico.json",
        "index.html",
    ]
    assert not (dist / "inventario.csv").exists()
    assert not (dist / "manifesto_146.json").exists()


@pytest.mark.parametrize(
    "forbidden",
    [
        "inventario.csv",
        "auditoria.csv",
        "manifesto_146.json",
        "qualquer.bin",
    ],
)
def test_blocks_paths_outside_allowlist(tmp_path: Path, forbidden: str) -> None:
    make_public_inputs(tmp_path)
    with pytest.raises(ValueError, match="allowlist"):
        build_public_dist(tmp_path, tmp_path / "dist", [forbidden])


@pytest.mark.parametrize("traversal", ["../inventario.csv", "../../etc/passwd"])
def test_blocks_path_traversal_and_preserves_existing_dist(
    tmp_path: Path,
    traversal: str,
) -> None:
    make_public_inputs(tmp_path)
    dist = tmp_path / "dist"
    dist.mkdir()
    marker = dist / "previous.html"
    marker.write_text("PRESERVAR", encoding="utf-8")

    with pytest.raises(ValueError):
        build_public_dist(tmp_path, dist, [traversal])

    assert marker.read_text(encoding="utf-8") == "PRESERVAR"


def test_blocks_duplicate_entries(tmp_path: Path) -> None:
    make_public_inputs(tmp_path)
    with pytest.raises(ValueError, match="duplicada"):
        build_public_dist(
            tmp_path,
            tmp_path / "dist",
            ["index.html", "index.html"],
        )


def test_non_empty_catalog_is_rejected_and_previous_dist_is_preserved(
    tmp_path: Path,
) -> None:
    make_public_inputs(tmp_path, products='[{"id": "146"}]')
    dist = tmp_path / "dist"
    dist.mkdir()
    marker = dist / "previous.html"
    marker.write_text("PRESERVAR", encoding="utf-8")

    with pytest.raises(ValueError, match="deve permanecer vazio"):
        build_public_dist(
            tmp_path,
            dist,
            ["index.html", "catalogo-publico.json"],
        )

    assert marker.read_text(encoding="utf-8") == "PRESERVAR"


def test_missing_asset_does_not_destroy_previous_dist(tmp_path: Path) -> None:
    (tmp_path / "index.html").write_text("OK", encoding="utf-8")
    dist = tmp_path / "dist"
    dist.mkdir()
    marker = dist / "previous.html"
    marker.write_text("PRESERVAR", encoding="utf-8")

    with pytest.raises(FileNotFoundError):
        build_public_dist(tmp_path, dist, ["index.html", "catalogo-publico.json"])

    assert marker.read_text(encoding="utf-8") == "PRESERVAR"


def test_blocks_symlink_source(tmp_path: Path) -> None:
    outside = tmp_path.parent / f"{tmp_path.name}-outside.html"
    outside.write_text("EXTERNAL", encoding="utf-8")
    (tmp_path / "index.html").symlink_to(outside)

    with pytest.raises(ValueError, match="Symlink"):
        build_public_dist(tmp_path, tmp_path / "dist", ["index.html"])


def test_blocks_dist_symlink_without_touching_target(tmp_path: Path) -> None:
    make_public_inputs(tmp_path)
    outside = tmp_path.parent / f"{tmp_path.name}-outside-dist"
    outside.mkdir()
    marker = outside / "keep.txt"
    marker.write_text("PRESERVAR", encoding="utf-8")
    (tmp_path / "dist").symlink_to(outside, target_is_directory=True)

    with pytest.raises(ValueError, match="symlink"):
        build_public_dist(
            tmp_path,
            tmp_path / "dist",
            ["index.html"],
        )

    assert marker.read_text(encoding="utf-8") == "PRESERVAR"


def test_rejects_repo_root_as_destination_without_deleting_files(
    tmp_path: Path,
) -> None:
    make_public_inputs(tmp_path)

    with pytest.raises(ValueError, match="raiz"):
        build_public_dist(tmp_path, tmp_path, ["index.html"])

    assert (tmp_path / "index.html").exists()


def test_rejects_destination_outside_repo_without_deleting_files(
    tmp_path: Path,
) -> None:
    make_public_inputs(tmp_path)
    outside = tmp_path.parent / f"{tmp_path.name}-outside"
    outside.mkdir()
    marker = outside / "keep.txt"
    marker.write_text("PRESERVAR", encoding="utf-8")

    with pytest.raises(ValueError, match="fora da raiz"):
        build_public_dist(tmp_path, outside, ["index.html"])

    assert marker.read_text(encoding="utf-8") == "PRESERVAR"


def test_successful_build_replaces_previous_dist_only_after_copy(
    tmp_path: Path,
) -> None:
    make_public_inputs(tmp_path)
    dist = tmp_path / "dist"
    dist.mkdir()
    (dist / "old.html").write_text("ANTIGO", encoding="utf-8")

    copied = build_public_dist(
        tmp_path,
        dist,
        ["index.html", "catalogo-publico.json"],
    )

    assert set(copied) == {"index.html", "catalogo-publico.json"}
    assert not (dist / "old.html").exists()
    assert (dist / "index.html").read_text(encoding="utf-8") == "<h1>MODAVO</h1>"
