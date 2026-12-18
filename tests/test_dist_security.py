from __future__ import annotations

from pathlib import Path

import pytest

from scripts.build_public_dist import DistBuildError, build_public_dist


def make_public_inputs(root: Path, *, products: str = "[]") -> None:
    (root / "index.html").write_text("<h1>MODAVO</h1>", encoding="utf-8")
    import json
    records = json.loads(products)
    for product in records:
        product.setdefault("category", "Pulseiras")
    categories = ["Pulseiras", "Kits e conjuntos", "Colares e correntes", "Anéis", "Pingentes", "Acessórios"]
    (root / "catalogo-publico.json").write_text(
        json.dumps({"categories": categories, "products": records}),
        encoding="utf-8",
    )


def test_dist_excludes_internal_files(tmp_path: Path) -> None:
    make_public_inputs(tmp_path)
    (tmp_path / "inventario.csv").write_text("id_link\n146\n", encoding="utf-8")
    (tmp_path / "manifesto_146.json").write_text("{}", encoding="utf-8")
    dist = tmp_path / "dist"
    copied = build_public_dist(tmp_path, dist, ["index.html", "catalogo-publico.json"])
    assert set(copied) == {"index.html", "catalogo-publico.json"}
    assert sorted(p.name for p in dist.iterdir()) == ["catalogo-publico.json", "index.html"]
    assert not (dist / "inventario.csv").exists()
    assert not (dist / "manifesto_146.json").exists()


@pytest.mark.parametrize("forbidden", ["inventario.csv", "auditoria.csv", "manifesto_146.json", "qualquer.bin"])
def test_blocks_paths_outside_allowlist(tmp_path: Path, forbidden: str) -> None:
    make_public_inputs(tmp_path)
    with pytest.raises(ValueError, match="allowlist"):
        build_public_dist(tmp_path, tmp_path / "dist", [forbidden])


@pytest.mark.parametrize("traversal", ["../inventario.csv", "../../etc/passwd", "/etc/passwd", "\\etc\\passwd", "index.html/../inventario.csv"])
def test_blocks_traversal_and_preserves_dist(tmp_path: Path, traversal: str) -> None:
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
    with pytest.raises(ValueError, match="duplicado"):
        build_public_dist(tmp_path, tmp_path / "dist", ["index.html", "index.html"])


def test_accepts_valid_affiliate_product_and_preserves_original_url(tmp_path: Path) -> None:
    affiliate_url = "https://meli.la/AbC123"
    products = '[{"id":"MLB1234567890","title":"Corrente masculina grumet","affiliate_url":"' + affiliate_url + '","category":"Colares e correntes"}]'
    make_public_inputs(tmp_path, products=products)
    dist = tmp_path / "dist"

    copied = build_public_dist(tmp_path, dist, ["index.html", "catalogo-publico.json"])

    assert set(copied) == {"index.html", "catalogo-publico.json"}
    published = __import__("json").loads((dist / "catalogo-publico.json").read_text(encoding="utf-8"))
    assert published["products"][0]["affiliate_url"] == affiliate_url
    assert "price" not in published["products"][0]
    assert "commission_percent" not in published["products"][0]


@pytest.mark.parametrize(
    ("product", "message"),
    [
        ({"title": "Corrente", "affiliate_url": "https://meli.la/abc123"}, "identificador"),
        ({"id": "MLB1", "affiliate_url": "https://meli.la/abc123"}, "título"),
        ({"id": "MLB1", "title": "Corrente"}, "link afiliado"),
        ({"id": "MLB1", "title": "Corrente", "affiliate_url": "https://example.com/abc"}, "link afiliado inválido"),
        ({"id": "MLB1", "title": "Corrente", "affiliate_url": " https://meli.la/abc123"}, "espaços"),
        ({"id": "MLB1", "title": "Corrente", "affiliate_url": "https://meli.la/abc123", "category": "Brincos"}, "categoria"),
        ({"id": "MLB1", "title": "Corrente", "affiliate_url": "https://meli.la/abc123", "commission_percent": 15}, "comissão"),
    ],
)
def test_rejects_invalid_public_product_and_preserves_dist(
    tmp_path: Path, product: dict[str, str], message: str
) -> None:
    import json

    make_public_inputs(tmp_path, products=json.dumps([product]))
    dist = tmp_path / "dist"
    dist.mkdir()
    marker = dist / "previous.html"
    marker.write_text("PRESERVAR", encoding="utf-8")

    with pytest.raises(ValueError, match=message):
        build_public_dist(tmp_path, dist, ["index.html", "catalogo-publico.json"])

    assert marker.read_text(encoding="utf-8") == "PRESERVAR"


def test_rejects_duplicate_public_product_ids(tmp_path: Path) -> None:
    products = (
        '[{"id":"MLB1","title":"Corrente A","affiliate_url":"https://meli.la/abc123"},'
        '{"id":"mlb1","title":"Corrente B","affiliate_url":"https://meli.la/def456"}]'
    )
    make_public_inputs(tmp_path, products=products)
    with pytest.raises(ValueError, match="duplicado"):
        build_public_dist(tmp_path, tmp_path / "dist", ["catalogo-publico.json"])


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
        build_public_dist(tmp_path, tmp_path / "dist", ["index.html"])
    assert marker.read_text(encoding="utf-8") == "PRESERVAR"


def test_broken_dist_symlink_is_preserved_without_staging_or_backup(tmp_path: Path) -> None:
    make_public_inputs(tmp_path)
    dist = tmp_path / "dist"
    missing_target = tmp_path / "missing-dist-target"
    dist.symlink_to(missing_target, target_is_directory=True)
    with pytest.raises(ValueError, match="symlink"):
        build_public_dist(tmp_path, dist, ["index.html"])
    assert dist.is_symlink()
    assert dist.readlink() == missing_target
    assert not missing_target.exists()
    assert not list(tmp_path.glob(".dist-staging-*"))
    assert not list(tmp_path.glob(".dist.backup-*"))


def test_promotion_failure_without_previous_dist_reports_no_rollback(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import scripts.build_public_dist as module
    make_public_inputs(tmp_path)
    dist = tmp_path / "dist"
    real_replace = module.os.replace
    def fail_stage_promotion(src: Path, dst: Path) -> None:
        if Path(src).name.startswith(".dist-staging-") and Path(dst) == dist:
            raise OSError("falha simulada na promoção sem backup")
        real_replace(src, dst)
    monkeypatch.setattr(module.os, "replace", fail_stage_promotion)
    with pytest.raises(DistBuildError) as error:
        build_public_dist(tmp_path, dist, ["index.html"])
    recovery = error.value.recovery
    assert recovery.rollback_status == "not_required"
    assert recovery.backup_dir is None
    assert recovery.backup_is_real_dir is False
    assert recovery.staging_dir is None
    assert recovery.staging_residual is None
    assert not dist.exists()
    assert not list(tmp_path.glob(".dist-staging-*"))


def test_rejects_repo_root_as_destination(tmp_path: Path) -> None:
    make_public_inputs(tmp_path)
    with pytest.raises(ValueError, match="raiz"):
        build_public_dist(tmp_path, tmp_path, ["index.html"])
    assert (tmp_path / "index.html").exists()


def test_rejects_destination_outside_repo(tmp_path: Path) -> None:
    make_public_inputs(tmp_path)
    outside = tmp_path.parent / f"{tmp_path.name}-outside"
    outside.mkdir()
    marker = outside / "keep.txt"
    marker.write_text("PRESERVAR", encoding="utf-8")
    with pytest.raises(ValueError, match="raiz"):
        build_public_dist(tmp_path, outside, ["index.html"])
    assert marker.read_text(encoding="utf-8") == "PRESERVAR"


def test_successful_build_replaces_previous_dist_after_copy(tmp_path: Path) -> None:
    make_public_inputs(tmp_path)
    dist = tmp_path / "dist"
    dist.mkdir()
    (dist / "old.html").write_text("ANTIGO", encoding="utf-8")
    copied = build_public_dist(tmp_path, dist, ["index.html", "catalogo-publico.json"])
    assert set(copied) == {"index.html", "catalogo-publico.json"}
    assert not (dist / "old.html").exists()
    assert (dist / "index.html").read_text(encoding="utf-8") == "<h1>MODAVO</h1>"


def test_rejects_symlinked_repository_root(tmp_path: Path) -> None:
    real = tmp_path / "real"
    real.mkdir()
    make_public_inputs(real)
    link = tmp_path / "repo-link"
    link.symlink_to(real, target_is_directory=True)
    with pytest.raises(ValueError, match="Raiz"):
        build_public_dist(link, real / "dist", ["index.html"])


def test_promotion_failure_restores_previous_dist(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    import scripts.build_public_dist as module

    make_public_inputs(tmp_path)
    dist = tmp_path / "dist"
    dist.mkdir()
    marker = dist / "previous.html"
    marker.write_text("PRESERVAR", encoding="utf-8")
    real_replace = module.os.replace
    failed = False

    def fail_stage_promotion(src: Path, dst: Path) -> None:
        nonlocal failed
        if Path(src).name.startswith(".dist-staging-") and Path(dst) == dist and not failed:
            failed = True
            raise OSError("falha simulada na promoção")
        real_replace(src, dst)

    monkeypatch.setattr(module.os, "replace", fail_stage_promotion)
    with pytest.raises(DistBuildError) as error:
        build_public_dist(tmp_path, dist, ["index.html"])
    recovery = error.value.recovery
    assert recovery.restore_error is None
    assert recovery.rollback_status == "restored"
    assert recovery.backup_dir is None
    assert recovery.backup_is_real_dir is False
    assert recovery.staging_residual is None
    assert marker.read_text(encoding="utf-8") == "PRESERVAR"


def test_restore_failure_reports_recoverable_backup(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    import scripts.build_public_dist as module

    make_public_inputs(tmp_path)
    dist = tmp_path / "dist"
    dist.mkdir()
    marker = dist / "previous.html"
    marker.write_text("PRESERVAR", encoding="utf-8")
    real_replace = module.os.replace

    def fail_both_moves(src: Path, dst: Path) -> None:
        src_path, dst_path = Path(src), Path(dst)
        if src_path.name.startswith(".dist-staging-") and dst_path == dist:
            raise OSError("falha na promoção")
        if src_path.name.startswith(".dist.backup-") and dst_path == dist:
            raise OSError("falha na restauração")
        real_replace(src, dst)

    monkeypatch.setattr(module.os, "replace", fail_both_moves)
    with pytest.raises(DistBuildError) as error:
        build_public_dist(tmp_path, dist, ["index.html"])
    recovery = error.value.recovery
    assert recovery.restore_error is not None
    assert recovery.rollback_status == "restore_failed"
    assert recovery.backup_dir is not None and recovery.backup_dir.exists()
    assert recovery.backup_is_real_dir is True
    assert recovery.staging_residual is not None and recovery.staging_residual.exists()
    assert (recovery.backup_dir / "previous.html").read_text(encoding="utf-8") == "PRESERVAR"
    assert not dist.exists()
def test_backup_cleanup_failure_keeps_new_dist_and_reports_real_backup(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import scripts.build_public_dist as module
    make_public_inputs(tmp_path)
    dist = tmp_path / "dist"
    dist.mkdir()
    (dist / "previous.html").write_text("ANTIGO", encoding="utf-8")
    real_remove_tree = module._remove_tree
    def fail_backup_cleanup(path: Path | None) -> str | None:
        if path is not None and path.name.startswith(".dist.backup-"):
            return "falha simulada na limpeza do backup"
        return real_remove_tree(path)
    monkeypatch.setattr(module, "_remove_tree", fail_backup_cleanup)
    with pytest.raises(DistBuildError, match="limpeza do backup") as error:
        build_public_dist(tmp_path, dist, ["index.html"])
    recovery = error.value.recovery
    assert recovery.rollback_status == "not_required"
    assert recovery.restore_error is None
    assert recovery.cleanup_error == "falha simulada na limpeza do backup"
    assert recovery.backup_dir is not None and recovery.backup_dir.is_dir()
    assert recovery.backup_is_real_dir is True
    assert recovery.staging_residual is None
    assert (dist / "index.html").read_text(encoding="utf-8") == "<h1>MODAVO</h1>"
    assert not (dist / "previous.html").exists()
    assert (recovery.backup_dir / "previous.html").read_text(encoding="utf-8") == "ANTIGO"
