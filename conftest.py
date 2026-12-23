"""Configuración global de Pytest para el reporte HTML de esta evaluación.

El archivo se descubre automáticamente por Pytest. Añade al detalle de cada
caso un bloque HTML con checkpoints, estados, capturas y datos estructurados
registrados durante la ejecución.
"""

from __future__ import annotations

import base64
import html
import json
from pathlib import Path

import pytest
import pytest_html


def pytest_html_report_title(report):
    """Define el título que aparece en la pestaña y encabezado del informe."""
    report.title = "Informe de ejecución – Evaluación técnica QA"


def _render_evidence(steps, test_outcome: str) -> str:
    """Convierte los pasos registrados en tarjetas HTML para pytest-html.

    Las capturas disponibles se insertan embebidas en Base64 para que el
    informe sea autocontenido. Los datos estructurados se presentan como JSON
    legible y las rutas de artefactos adicionales se muestran como referencia.
    """
    cards = []
    for index, step in enumerate(steps, start=1):
        title = html.escape(str(step.get("title", "Paso")))
        detail = html.escape(str(step.get("detail", "")))
        status = html.escape(str(step.get("status", "REGISTRADO")))
        status_color = ("#137547" if status == "VALIDADO" else "#b42318" if status == "ERROR" else "#9a6700")
        body = []

        image_path = step.get("screenshot")
        if image_path:
            path = Path(image_path)
            if path.exists():
                encoded = base64.b64encode(path.read_bytes()).decode("ascii")
                body.append(
                    f'<figure style="margin:12px 0 0">'
                    f'<img alt="{title}" src="data:image/png;base64,{encoded}" '
                    f'style="max-width:100%;height:auto;border:1px solid #d0d7de;border-radius:6px">'
                    f'<figcaption style="font-size:12px;color:#57606a">'
                    f'{html.escape(path.name)}</figcaption></figure>'
                )

        data = step.get("data")
        if data is not None:
            serialized = html.escape(json.dumps(data, ensure_ascii=False, indent=2))
            body.append(
                '<details open style="margin-top:10px"><summary style="cursor:pointer;font-weight:600">'
                'Ver entrada, salida y validaciones</summary>'
                f'<pre style="white-space:pre-wrap;overflow-wrap:anywhere;background:#f6f8fa;'
                f'padding:12px;border-radius:6px;font-size:12px">{serialized}</pre></details>'
            )

        artifact = step.get("artifact")
        if artifact:
            artifact_path = Path(artifact)
            body.append(
                f'<p style="font-size:12px;color:#57606a">Evidencia guardada en: '
                f'<code>{html.escape(str(artifact_path))}</code></p>'
            )

        cards.append(
            '<article style="border:1px solid #d8dee4;border-radius:8px;padding:14px;'
            'margin:12px 0;background:#fff">'
            f'<div style="display:flex;gap:12px;align-items:center;flex-wrap:wrap">'
            f'<strong>{index}. {title}</strong>'
            f'<span style="font-size:11px;font-weight:700;color:{status_color};'
            f'border:1px solid {status_color};border-radius:12px;padding:2px 8px">{status}</span>'
            '</div>'
            f'<p style="margin:8px 0 0">{detail}</p>'
            f'{"".join(body)}</article>'
        )

    outcome_color = "#137547" if test_outcome == "passed" else "#b42318"
    return (
        '<section style="margin-top:18px;padding:16px;border:1px solid #d0d7de;'
        'border-radius:10px;background:#f8fafc;color:#24292f">'
        '<h3 style="margin:0 0 8px">Evidencia detallada por pasos</h3>'
        f'<p style="margin:0 0 12px">Resultado global: '
        f'<strong style="color:{outcome_color}">{html.escape(test_outcome.upper())}</strong>. '
        'Los estados distinguen validaciones aprobadas, errores y archivos generados.</p>'
        f'{"".join(cards)}'
        '</section>'
    )


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Adjunta la sección de evidencias al reporte al finalizar la fase call.

    El hook es wrapper para conservar el reporte construido por Pytest y
    añadir el HTML de evidencia sin reemplazar los extras que ya existan.
    """
    outcome = yield
    report = outcome.get_result()
    if report.when != "call":
        return

    steps = getattr(item, "_qa_evidence_steps", [])
    extras = list(getattr(report, "extras", []))
    if steps:
        extras.append(pytest_html.extras.html(_render_evidence(steps, report.outcome)))
    report.extras = extras
