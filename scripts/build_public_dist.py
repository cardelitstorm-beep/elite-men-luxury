from __future__ import annotations

import json
import os
import re
import shutil
import tempfile
import uuid
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

ALLOWED_PUBLIC_PATHS: frozenset[str] = frozenset({
    "index.html",
    "catalogo-publico.json",
})


@dataclass(frozen=True)
class RecoveryGuidance:
    dist_dir: Path
    staging_dir: Path | None
    backup_dir: Path | None
    restore_error: str | None
    cleanup_error: str | None
    backup_is_real_dir: bool = False
    rollback_status: str = "not_attempted"
    staging_residual: Path | None = None


class DistBuildError(RuntimeError):
    def __init__(self, message: str, recovery: RecoveryGuidance) -> None:
        super().__init__(message)
        self.recovery = recovery


def _absolute_lexical(path: Path) -> Path:
    return Path(os.path.abspath(os.fspath(path)))


def _walk_ancestry_no_symlink(target: Path, stop_at: Path) -> None:
    current = _absolute_lexical(target)
    stop = _absolute_lexical(stop_at)
    while True:
        if current.is_symlink():
            raise ValueError(f"Symlink detectado na hierarquia: {current}")
        if current == stop:
            return
        if current.parent == current:
            raise ValueError(f"Caminho fora da raiz permitida: {target}")
        current = current.parent


def _validate_parent_dir(parent: Path, root: Path) -> Path:
    if not parent.exists() or not parent.is_dir() or parent.is_symlink():
        raise ValueError(f"Diretório pai inválido para staging/backup: {parent}")
    _walk_ancestry_no_symlink(parent, root)
    resolved = parent.resolve(strict=True)
    if not resolved.is_relative_to(root):
        raise ValueError(f"Diretório pai fora da raiz: {parent}")
    return resolved


def _validate_public_catalog(path: Path) -> None:
    """Validate public product records without inventing commercial data."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError("catalogo-publico.json não contém JSON válido.") from exc

    if not isinstance(data, dict) or not isinstance(data.get("products"), list):
        raise ValueError("catalogo-publico.json inválido: 'products' deve ser lista.")

    allowed_categories = data.get("categories")
    if not isinstance(allowed_categories, list) or not allowed_categories or len(allowed_categories) != len(set(allowed_categories)):
        raise ValueError("catalogo-publico.json precisa declarar categories únicas.")
    if set(allowed_categories) != {"Pulseiras", "Kits e conjuntos", "Colares e correntes", "Anéis", "Pingentes", "Acessórios"}:
        raise ValueError("Taxonomia pública diverge da lista canônica.")
    seen_products: set[str] = set()
    for index, product in enumerate(data["products"]):
        label = f"products[{index}]"
        if not isinstance(product, dict):
            raise ValueError(f"{label} deve ser um objeto.")
        if any(key in product for key in ("commission", "commission_percent", "commission_rate")):
            raise ValueError(f"{label}: comissão é dado interno e não pode integrar o catálogo público.")
        if set(product) - {"id", "title", "affiliate_url", "category"}:
            raise ValueError(f"{label}: campos não permitidos no catálogo público.")
        product_id = str(product.get("id") or product.get("item_id") or product.get("mlb_id") or "").strip()
        title = str(product.get("title") or "").strip()
        affiliate_url = product.get("affiliate_url") or product.get("url")
        if not product_id:
            raise ValueError(f"{label}: identificador obrigatório ausente.")
        variation_id = str(product.get("variation_id") or product.get("variant_id") or "").strip().casefold()
        duplicate_key = f"{product_id.casefold()}::{variation_id}"
        if duplicate_key in seen_products:
            raise ValueError(f"{label}: identificador duplicado.")
        if not title:
            raise ValueError(f"{label}: título obrigatório ausente.")
        if not isinstance(affiliate_url, str) or not affiliate_url or affiliate_url != affiliate_url.strip():
            raise ValueError(f"{label}: link afiliado obrigatório ausente ou contém espaços.")
        if not re.fullmatch(r"https://meli[.]la/[A-Za-z0-9]+", affiliate_url, flags=re.IGNORECASE):
            raise ValueError(f"{label}: link afiliado inválido; use a URL original https://meli.la/.")
        category = product.get("category")
        if not isinstance(category, str) or category not in allowed_categories:
            raise ValueError(f"{label}: categoria fora da taxonomia pública.")
        if any(key in product for key in ("commission", "commission_percent", "commission_rate")):
            raise ValueError(f"{label}: comissão é dado interno e não pode integrar o catálogo público.")
        seen_products.add(duplicate_key)


def _validate_paths(root: Path, requested_paths: list[str]) -> list[tuple[str, Path]]:
    if not isinstance(requested_paths, list):
        raise TypeError("requested_paths deve ser uma lista de caminhos.")
    seen: set[str] = set()
    validated: list[tuple[str, Path]] = []

    for raw in requested_paths:
        if (
            not isinstance(raw, str)
            or not raw
            or raw.startswith(("/", "\\"))
            or "\\" in raw
        ):
            raise ValueError(f"Caminho inválido: {raw!r}")
        rel = PurePosixPath(raw)
        if (
            rel.is_absolute()
            or any(part in ("", ".", "..") for part in raw.split("/"))
            or raw not in ALLOWED_PUBLIC_PATHS
            or raw in seen
        ):
            raise ValueError(f"Caminho fora da allowlist ou duplicado: {raw!r}")

        src = root.joinpath(*rel.parts)
        _walk_ancestry_no_symlink(src, root)
        if src.is_symlink() or not src.is_file():
            raise FileNotFoundError(f"Arquivo ausente ou inválido: {raw}")
        resolved = src.resolve(strict=True)
        if not resolved.is_relative_to(root) or not resolved.is_file():
            raise ValueError(f"Origem fora da raiz permitida: {raw}")
        if raw == "catalogo-publico.json":
            _validate_public_catalog(resolved)

        seen.add(raw)
        validated.append((raw, resolved))

    return validated


def _remove_tree(path: Path | None) -> str | None:
    if path is None or not path.exists():
        return None
    try:
        if path.is_symlink():
            path.unlink()
        else:
            shutil.rmtree(path)
    except OSError as exc:
        return str(exc)
    return None


def build_public_dist(
    repo_root: Path,
    dist_dir: Path,
    requested_paths: list[str],
) -> list[str]:
    """Build an allowlisted dist with explicit rollback and recovery diagnostics."""
    if repo_root.is_symlink() or not repo_root.is_dir():
        raise ValueError("Raiz do repositório inválida ou simbólica.")
    root = repo_root.resolve(strict=True)
    if dist_dir.is_symlink():
        raise ValueError("dist_dir não pode ser symlink.")

    lexical_dist = _absolute_lexical(dist_dir)
    if lexical_dist == root or not lexical_dist.is_relative_to(root):
        raise ValueError("dist_dir deve ficar dentro da raiz e não pode ser a raiz.")
    _walk_ancestry_no_symlink(lexical_dist.parent, root)
    parent = _validate_parent_dir(lexical_dist.parent, root)
    target = parent / lexical_dist.name
    if target.exists() and (target.is_symlink() or not target.is_dir()):
        raise ValueError("Destino existente deve ser diretório real, não symlink/arquivo.")

    validated = _validate_paths(root, requested_paths)
    staging = Path(tempfile.mkdtemp(prefix=".dist-staging-", dir=parent))
    backup: Path | None = None

    try:
        for raw, original_src in validated:
            src = root / raw
            _walk_ancestry_no_symlink(src, root)
            if src.is_symlink() or not src.is_file():
                raise ValueError(f"Origem alterada antes da cópia: {raw}")
            current_src = src.resolve(strict=True)
            if not current_src.is_relative_to(root) or not current_src.is_file():
                raise ValueError(f"Origem fora da raiz durante a cópia: {raw}")
            if raw == "catalogo-publico.json":
                _validate_public_catalog(current_src)
            shutil.copyfile(current_src, staging / raw)

        # Revalidar o destino imediatamente antes da troca.
        if target.is_symlink() or _walk_ancestry_no_symlink(target.parent, root) is None and not target.parent.is_dir():
            raise ValueError("Hierarquia do destino foi alterada durante a construção.")
        if target.exists() and not target.is_dir():
            raise ValueError("Destino deixou de ser um diretório.")

        if target.exists():
            backup = parent / f".{target.name}.backup-{uuid.uuid4().hex}"
            if backup.exists() or backup.is_symlink():
                raise DistBuildError(
                    "Nome de backup já existe; nenhuma substituição foi iniciada.",
                    RecoveryGuidance(target, staging, backup, None, None),
                )
            os.replace(target, backup)

        try:
            os.replace(staging, target)
        except OSError as promotion_error:
            restore_error: str | None = None
            rollback_status = "not_required" if backup is None else "restore_failed"
            if backup is not None and backup.exists() and not target.exists():
                try:
                    os.replace(backup, target)
                    backup = None
                    rollback_status = "restored"
                except OSError as exc:
                    restore_error = str(exc)
            cleanup_error = None
            if restore_error is None:
                cleanup_error = _remove_tree(staging)
            staging_residual = staging if staging.exists() or staging.is_symlink() else None
            raise DistBuildError(
                f"Falha ao promover staging para dist: {promotion_error}",
                RecoveryGuidance(
                    target, staging_residual, backup, restore_error, cleanup_error,
                    bool(backup and backup.is_dir() and not backup.is_symlink()),
                    rollback_status, staging_residual,
                ),
            ) from promotion_error

        cleanup_error = _remove_tree(backup)
        if cleanup_error is not None:
            raise DistBuildError(
                f"Novo dist ativo, mas a limpeza do backup falhou: {cleanup_error}",
                RecoveryGuidance(
                    target, None, backup, None, cleanup_error,
                    bool(backup and backup.is_dir() and not backup.is_symlink()),
                    "not_required", None,
                ),
            )
        backup = None
        return [raw for raw, _ in validated]

    except DistBuildError:
        raise
    except Exception as exc:
        cleanup_error = _remove_tree(staging)
        staging_residual = staging if staging.exists() or staging.is_symlink() else None
        raise DistBuildError(
            f"Falha na preparação do dist: {exc}",
            RecoveryGuidance(
                target, staging_residual, backup, None, cleanup_error,
                bool(backup and backup.is_dir() and not backup.is_symlink()),
                "not_attempted", staging_residual,
            ),
        ) from exc
