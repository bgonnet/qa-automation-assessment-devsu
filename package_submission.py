from __future__ import annotations

import argparse
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parent
SKIP_DIRS = {".git", ".venv", "venv", "__pycache__", ".pytest_cache", "dist", ".idea", ".vscode", "test-results", "playwright-report"}
SKIP_SUFFIXES = {".pyc", ".pyo"}


def should_include(path: Path) -> bool:
    rel = path.relative_to(ROOT)
    if any(part in SKIP_DIRS for part in rel.parts):
        return False
    if path.suffix.lower() in SKIP_SUFFIXES:
        return False
    if path.name in {".DS_Store", "Thumbs.db", "e2e_failure.png", ".env"}:
        return False
    if path.name.startswith(".env.") or path.suffix.lower() == ".log":
        return False
    if rel.as_posix().startswith("reports/videos/"):
        return False
    return path.is_file()


def main() -> int:
    parser = argparse.ArgumentParser(description="Crea un ZIP limpio de la evaluación QA.")
    parser.add_argument("--output", help="Ruta opcional para el ZIP de entrega.")
    args = parser.parse_args()

    output = Path(args.output).expanduser().resolve() if args.output else ROOT / "dist" / "qa_automation_assessment_entrega.zip"
    output.parent.mkdir(parents=True, exist_ok=True)
    files = sorted(p for p in ROOT.rglob("*") if should_include(p) and p.resolve() != output)

    required = [
        ROOT / "README.txt",
        ROOT / "README.md",
        ROOT / "conclusiones.txt",
        ROOT / "DOCUMENTACION_TECNICA.md",
        ROOT / "api" / "README.md",
        ROOT / "e2e" / "README.md",
        ROOT / "Jenkinsfile",
        ROOT / "requirements.txt",
        ROOT / "pytest.ini",
        ROOT / "reports" / "reporte_ejecucion.html",
        ROOT / "reports" / "e2e_compra_saucedemo.webm",
    ]
    missing = [p.relative_to(ROOT).as_posix() for p in required if not p.exists()]
    e2e_images = list((ROOT / "reports" / "evidencias" / "e2e").glob("*.png"))
    api_json = list((ROOT / "reports" / "evidencias" / "api").glob("*.json"))
    if len(e2e_images) < 7:
        missing.append(f"reports/evidencias/e2e/ (se esperan al menos 7 PNG; hay {len(e2e_images)})")
    if len(api_json) < 4:
        missing.append(f"reports/evidencias/api/ (se esperan 4 JSON; hay {len(api_json)})")
    if missing:
        print("ADVERTENCIA: faltan entregables o evidencias esperadas:")
        for name in missing:
            print(f"  - {name}")

    with ZipFile(output, "w", compression=ZIP_DEFLATED, compresslevel=9) as archive:
        for path in files:
            archive.write(path, Path("qa_automation_assessment") / path.relative_to(ROOT))

    size_mb = output.stat().st_size / (1024 * 1024)
    print(f"ZIP creado: {output}")
    print(f"Archivos incluidos: {len(files)}")
    print(f"Tamaño: {size_mb:.2f} MB")
    print(f"Capturas E2E incluidas: {len(e2e_images)}")
    print(f"Evidencias API incluidas: {len(api_json)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
