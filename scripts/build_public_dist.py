from __future__ import annotations

import json
import os
import shutil
import tempfile
import uuid
from pathlib import Path, PurePosixPath

ALLOWED_PUBLIC_PATHS: frozenset[str] = frozenset({
    "index.html",
    "catalogo-publico.json",
})


def _absolute_without_resolving(path: Path) -> Path:
    """Return an absolute lexical path, preserving symlinks for inspection."""
    return Path(os.path.abspath(os.fspath(path)))


def _has_symlink_in_ancestry(target: Path, stop_at: Path) -> bool:
    current = _absolute_without_resolving(target)
    stop = _absolute_without_resolving(stop_at)

    while True:
        if current.is_symlink():
            return True
        if current == stop:
            return False
        if current.parent == current:
            return True
        current = current.parent


def _validate_dist_dir(repo_root: Path, dist_dir: Path) -> tuple[Path, Path]:
    root = repo_root.resolve(strict=True)
    if not root.is_dir():
        raise ValueError("A raiz do repositório precisa ser um diretório.")

    lexical_dist = _absolute_without_resolving(dist_dir)

    if lexical_dist == root:
        raise ValueError("Diretório de destino não pode ser a raiz do repositório.")
    if not lexical_dist.is_relative_to(root):
        raise ValueError("Diretório de destino fora da raiz permitida.")
    if _has_symlink_in_ancestry(lexical_dist, root):
        raise ValueError("Caminho de destino contém symlink na hierarquia.")

    parent = lexical_dist.parent
    if not parent.exists() or not parent.is_dir():
        raise ValueError("O diretório pai do destino precisa existir.")
    if lexical_dist.exists() and not lexical_dist.is_dir():
        raise ValueError("Destino existente não é um diretório.")

    return root, lexical_dist


def _validate_requested_sources(
    root: Path,
    requested_paths: list[str],
) -> list[tuple[str, Path]]:
    validated: list[tuple[str, Path]] = []
    seen: set[str] = set()

    for raw_rel in requested_paths:
        if (
            not isinstance(raw_rel, str)
            or not raw_rel
            or raw_rel.startswith("/")
            or "\\\\" in raw_rel
        ):
            raise ValueError(f"Caminho relativo inválido: {raw_rel}")

        posix_rel = PurePosixPath(raw_rel)
        if (
            posix_rel.is_absolute()
            or ".." in posix_rel.parts
            or raw_rel not in ALLOWED_PUBLIC_PATHS
        ):
            raise ValueError(f"Arquivo fora da allowlist pública: {raw_rel}")

        if raw_rel in seen:
            raise ValueError(f"Entrada duplicada na allowlist: {raw_rel}")

        src = root.joinpath(*posix_rel.parts)
        if _has_symlink_in_ancestry(src, root):
            raise ValueError(f"Symlink detectado na origem: {raw_rel}")

        try:
            resolved_src = src.resolve(strict=True)
        except FileNotFoundError as exc:
            raise FileNotFoundError(
                f"Arquivo público ausente ou inválido: {raw_rel}"
            ) from exc

        if not resolved_src.is_relative_to(root) or not resolved_src.is_file():
            raise FileNotFoundError(f"Arquivo público ausente ou inválido: {raw_rel}")

        if raw_rel == "catalogo-publico.json":
            try:
                payload = json.loads(resolved_src.read_text(encoding="utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                raise ValueError("catalogo-publico.json não contém JSON válido.") from exc

            if not isinstance(payload, dict):
                raise ValueError("catalogo-publico.json deve conter um objeto JSON.")

            products = payload.get("products")
            if not isinstance(products, list):
                raise ValueError(
                    "catalogo-publico.json inválido: products deve ser uma lista."
                )
            if products:
                raise ValueError(
                    "catalogo-publico.json deve permanecer vazio (products: [])."
                )

        validated.append((raw_rel, resolved_src))
        seen.add(raw_rel)

    return validated


def build_public_dist(
    repo_root: Path,
    dist_dir: Path,
    requested_paths: list[str],
) -> list[str]:
    """Build an allowlisted public directory, preserving the previous build on validation/copy failure."""
    root, destination = _validate_dist_dir(repo_root, dist_dir)
    sources = _validate_requested_sources(root, requested_paths)

    staging = Path(tempfile.mkdtemp(prefix=".modavo-dist-stage-", dir=destination.parent))
    backup: Path | None = None

    try:
        copied: list[str] = []

        for rel, src in sources:
            relative = PurePosixPath(rel)
            dst = staging.joinpath(*relative.parts)
            dst.parent.mkdir(parents=True, exist_ok=True)

            # Recheck source containment and symlinks immediately before copying.
            if _has_symlink_in_ancestry(src, root):
                raise ValueError(f"Symlink detectado na origem: {rel}")
            current_src = src.resolve(strict=True)
            if not current_src.is_relative_to(root) or not current_src.is_file():
                raise ValueError(f"Origem deixou de ser válida: {rel}")

            shutil.copyfile(current_src, dst)
            copied.append(rel)

        if destination.exists():
            if destination.is_symlink() or _has_symlink_in_ancestry(destination, root):
                raise ValueError("Destino contém symlink; substituição bloqueada.")
            backup = destination.parent / f".{destination.name}.backup-{uuid.uuid4().hex}"
            os.replace(destination, backup)

        try:
            os.replace(staging, destination)
        except Exception:
            if backup is not None and backup.exists() and not destination.exists():
                os.replace(backup, destination)
                backup = None
            raise

        if backup is not None:
            shutil.rmtree(backup)
            backup = None

        return copied
    finally:
        if staging.exists():
            shutil.rmtree(staging)
        if backup is not None and backup.exists() and not destination.exists():
            os.replace(backup, destination)
