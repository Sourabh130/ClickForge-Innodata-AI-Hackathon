"""Package export and distribution bundling."""

from __future__ import annotations

import zipfile
from pathlib import Path

from clickforge.config import PROJECT_ROOT, TASKS_DIR


def export_task_packages(output_path: Path | None = None) -> Path:
    """Bundle generated_tasks/ into a self-contained ZIP archive."""
    exports_dir = PROJECT_ROOT / "exports"
    exports_dir.mkdir(parents=True, exist_ok=True)
    target_zip = output_path or exports_dir / "clickforge_tasks.zip"

    with zipfile.ZipFile(target_zip, "w", zipfile.ZIP_DEFLATED) as zip_out:
        for f in TASKS_DIR.rglob("*"):
            if f.is_file():
                rel = f.relative_to(TASKS_DIR)
                zip_out.write(f, arcname=str(rel))

    return target_zip
