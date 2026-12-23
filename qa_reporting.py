"""Utilidades comunes para registrar la evidencia de los casos de prueba.

Los tests llaman a estas funciones para guardar capturas E2E o intercambios API.
Los pasos se asocian al elemento actual de Pytest y luego ``conftest.py`` los
convierte en contenido HTML dentro del detalle de cada prueba.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

ROOT = Path.cwd()
REPORTS_DIR = ROOT / "reports"
E2E_EVIDENCE_DIR = REPORTS_DIR / "evidencias" / "e2e"
API_EVIDENCE_DIR = REPORTS_DIR / "evidencias" / "api"


def add_step(request, title: str, detail: str, *, status: str = "VALIDADO",
             screenshot: str | None = None, data: dict[str, Any] | list | None = None,
             artifact: str | None = None) -> None:
    """Agrega un checkpoint al registro de evidencia del test actual.

    Args:
        request: fixture ``request`` de Pytest, que identifica el caso activo.
        title: nombre corto del paso que se mostrará en el informe.
        detail: explicación de la acción realizada y de su comprobación.
        status: estado visible, por ejemplo VALIDADO, ERROR o GENERADO.
        screenshot: ruta de una captura PNG opcional.
        data: datos estructurados que se mostrarán como JSON en el informe.
        artifact: ruta de un archivo adicional asociado al paso.
    """
    steps = getattr(request.node, "_qa_evidence_steps", None)
    if steps is None:
        steps = []
        setattr(request.node, "_qa_evidence_steps", steps)
    steps.append({
        "title": title,
        "detail": detail,
        "status": status,
        "screenshot": screenshot,
        "data": data,
        "artifact": artifact,
    })


def capture_screenshot(page, request, filename: str, title: str, detail: str) -> str:
    """Guarda una captura completa de la página y registra el checkpoint.

    Crea el directorio de evidencias cuando no existe. La ruta devuelta también
    puede utilizarse para localizar la imagen fuera del informe HTML.
    """
    E2E_EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    path = E2E_EVIDENCE_DIR / filename
    page.screenshot(path=str(path), full_page=True)
    add_step(request, title, detail, screenshot=str(path))
    return str(path)


def record_api_step(request, *, filename: str, title: str, detail: str,
                    method: str, response, request_data: dict[str, Any] | None,
                    assertions: list[str], response_for_report: Any | None = None,
                    status: str = "VALIDADO", error_detail: str | None = None) -> str:
    """Guarda el intercambio HTTP en JSON y añade un resumen al informe.

    El archivo conserva método, URL efectiva, encabezados relevantes, entrada,
    código HTTP, tiempo, cuerpo de respuesta, aserciones y estado. Cuando el
    test proporciona ``response_for_report``, ese valor permite mostrar un
    resumen funcional en HTML sin modificar el cuerpo completo almacenado en
    el JSON. El detalle de error se conserva cuando una validación falla.
    """
    API_EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    try:
        response_json = response.json()
    except ValueError:
        response_json = response.text

    evidence = {
        "step": title,
        "request": {
            "method": method,
            "url": response.url,
            "headers": {
                "Accept": response.request.headers.get("Accept"),
                "Content-Type": response.request.headers.get("Content-Type"),
            },
            "payload_or_parameters": request_data,
        },
        "response": {
            "http_status": response.status_code,
            "elapsed_ms": round(response.elapsed.total_seconds() * 1000, 2),
            "body": response_json,
        },
        "assertions": assertions,
        "validation_status": status,
        "error_detail": error_detail,
    }
    evidence_path = API_EVIDENCE_DIR / filename
    evidence_path.write_text(json.dumps(evidence, ensure_ascii=False, indent=2), encoding="utf-8")

    report_data = {
        "HTTP": f"{method} {response.url}",
        "Estado HTTP": response.status_code,
        "Tiempo de respuesta (ms)": round(response.elapsed.total_seconds() * 1000, 2),
        "Entrada (payload/parámetros)": request_data,
        "Salida (respuesta)": response_for_report if response_for_report else response_json,
        "Validaciones": assertions,
        "Archivo de evidencia": str(evidence_path.relative_to(ROOT)).replace(os.sep, "/"),
    }
    if error_detail:
        report_data["Error"] = error_detail
    add_step(request, title, detail, status=status, data=report_data,
             artifact=str(evidence_path.relative_to(ROOT)).replace(os.sep, "/"))
    return str(evidence_path)
