"""Prueba de integración API para el ciclo de vida de una mascota en PetStore.

El escenario ejecuta en secuencia POST, GET por ID, PUT y GET por estado.
El identificador se genera al inicio de cada ejecución para evitar depender
de datos creados manualmente o de un ID fijo compartido con otros usuarios.
Las funciones auxiliares registran cada intercambio y conservan evidencia
tanto en el reporte HTML como en archivos JSON.
"""

from __future__ import annotations

from typing import Any, Callable
from uuid import uuid4

import pytest
import requests

from api.clients.petstore_client import PetStoreClient
from qa_reporting import add_step, record_api_step


# Este fixture comparte la configuración del cliente durante el caso, pero no
# comparte estado entre ejecuciones: cada test obtiene su propia Session HTTP.
@pytest.fixture
def petstore_client():
    """Entrega un cliente PetStore exclusivo para esta prueba.

    El bloque ``yield`` permite que Pytest ejecute el caso y, al finalizar
    (incluso si falla una aserción), cierre la sesión HTTP en el bloque
    ``finally``. Así no quedan conexiones abiertas entre ejecuciones.
    """
    client = PetStoreClient()
    try:
        # yield entrega el cliente al test y permite ejecutar la limpieza después
        # de la prueba, tanto si termina correctamente como si una aserción falla.
        yield client
    finally:
        client.close()


def _send_request(request, operation: Callable[[], requests.Response], *,
                  title: str, detail: str, method: str, url: str,
                  request_data: dict[str, Any] | None) -> requests.Response:
    """Ejecuta una llamada HTTP y registra fallos previos a recibir respuesta.

    ``requests`` puede lanzar una excepción por timeout, DNS, conexión u otros
    problemas de transporte. En ese escenario no existe un objeto Response
    para guardar; por eso se registra método, URL, entrada y excepción antes
    de propagar el error para que Pytest marque el caso como fallido.
    """
    # La llamada se recibe como función para que este helper pueda ejecutar
    # cualquiera de los cuatro métodos del cliente sin conocer su implementación.
    try:
        return operation()
    except requests.RequestException as exc:
        # Si ocurre un error de transporte no hay Response que serializar. Se
        # conserva lo que sí se conoce (método, URL y entrada) antes de propagarlo.
        add_step(
            request,
            title,
            f"No se recibió una respuesta HTTP. Detalle: {exc}",
            status="ERROR",
            data={
                "method": method,
                "url": url,
                "payload_or_parameters": request_data,
                "exception": f"{type(exc).__name__}: {exc}",
            },
        )
        raise


def _validate_and_record(request, *, response: requests.Response, filename: str,
                         title: str, detail: str, method: str,
                         request_data: dict[str, Any] | None,
                         assertions: list[str],
                         validator: Callable[[Any], Any],
                         response_for_report: dict[str, Any] | None = None):
    """Valida una respuesta y registra el intercambio tanto en éxito como en error.

    Primero comprueba el código HTTP 200, convierte el cuerpo a JSON y ejecuta
    el validador específico de la operación. Si alguna comprobación falla,
    conserva la respuesta, las aserciones y el detalle del error antes de
    volver a lanzar la excepción. Si todo es correcto, registra el paso como
    ``VALIDADO`` y devuelve el cuerpo junto con el resultado del validador.
    """
    # Primero se valida el contrato HTTP; luego se interpreta el JSON y se
    # ejecutan las reglas funcionales específicas de la operación.
    try:
        assert response.status_code == 200, (
            f"Expected HTTP 200, received HTTP {response.status_code}: {response.text}"
        )
        body = response.json()
        validation_result = validator(body)
    except Exception as exc:
        # La evidencia se registra también en el camino de error. Esto evita
        # perder el cuerpo recibido cuando una respuesta no cumple lo esperado.
        record_api_step(
            request,
            filename=filename,
            title=title,
            detail=detail,
            method=method,
            response=response,
            request_data=request_data,
            assertions=assertions + [f"ERROR: {type(exc).__name__}: {exc}"],
            response_for_report=response_for_report,
            status="ERROR",
            error_detail=f"{type(exc).__name__}: {exc}",
        )
        raise

    # Solo se marca VALIDADO después de que hayan pasado el estado HTTP y las
    # aserciones del body. El JSON de evidencia se genera con los datos reales.
    record_api_step(
        request,
        filename=filename,
        title=title,
        detail=detail,
        method=method,
        response=response,
        request_data=request_data,
        assertions=assertions,
        response_for_report=response_for_report,
        status="VALIDADO",
    )
    return body, validation_result


def _validate_pet_fields(pet: dict[str, Any], pet_id: int, name: str, status: str) -> None:
    """Comprueba los campos de negocio comunes del recurso mascota.

    Se reutiliza para no duplicar las validaciones de ID, nombre y estado en
    las respuestas de creación, consulta y actualización.
    """
    # La respuesta debe representar un objeto Pet y conservar las propiedades
    # que identifican el registro en cada etapa del ciclo de vida.
    assert isinstance(pet, dict), "Expected a JSON object for the pet"
    assert pet["id"] == pet_id
    assert pet["name"] == name
    assert pet["status"] == status


@pytest.mark.api
def test_create_read_update_and_find_pet_by_status(request, petstore_client):
    """API: crear, consultar por ID, actualizar a sold y buscar por estado."""
    # El ID variable relaciona las cuatro operaciones sin depender de datos
    # preexistentes en el servicio público de demostración.
    client = petstore_client
    pet_id = (uuid4().int % 2_000_000_000) + 1
    initial_name = f"qa-pet-{pet_id}"
    updated_name = f"qa-pet-sold-{pet_id}"

    # Datos iniciales del recurso. El estado comienza en available para que
    # la actualización posterior a sold sea verificable.
    create_payload = {
        "id": pet_id,
        "category": {"id": 1, "name": "test-category"},
        "name": initial_name,
        "photoUrls": ["https://example.com/qa-pet.png"],
        "tags": [{"id": 1, "name": "qa-automation"}],
        "status": "available",
    }

    # 1. Alta: se registra el payload enviado para comparar la entrada con la
    # respuesta que devuelve el servicio al crear el recurso.
    create_response = _send_request(
        request,
        lambda: client.create_pet(create_payload),
        title="Crear una mascota en la tienda",
        detail="Se envió el payload de alta y se validó que la respuesta devuelve el mismo ID, nombre y estado available.",
        method="POST", url=f"{client.base_url}/pet", request_data=create_payload,
    )
    _, _ = _validate_and_record(
        request,
        response=create_response,
        filename="01_crear_mascota_post_pet.json",
        title="Crear una mascota en la tienda",
        detail="Se envió el payload de alta y se validó que la respuesta devuelve el mismo ID, nombre y estado available.",
        method="POST", request_data=create_payload,
        assertions=[
            "HTTP 200",
            f"response.id == {pet_id}",
            f"response.name == {initial_name}",
            "response.status == available",
        ],
        validator=lambda body: _validate_pet_fields(body, pet_id, initial_name, "available"),
    )

    # 2. Lectura: una consulta independiente confirma que el registro quedó
    # disponible y puede recuperarse usando el ID generado al inicio.
    get_response = _send_request(
        request,
        lambda: client.get_pet(pet_id),
        title="Consultar la mascota ingresada por ID",
        detail="Se consultó el recurso creado usando su ID dinámico y se verificaron sus datos persistidos.",
        method="GET", url=f"{client.base_url}/pet/{pet_id}",
        request_data={"petId": pet_id},
    )
    retrieved_pet, _ = _validate_and_record(
        request,
        response=get_response,
        filename="02_consultar_mascota_por_id.json",
        title="Consultar la mascota ingresada por ID",
        detail="Se consultó el recurso creado usando su ID dinámico y se verificaron sus datos persistidos.",
        method="GET", request_data={"petId": pet_id},
        assertions=[
            "HTTP 200",
            f"response.id == {pet_id}",
            f"response.name == {initial_name}",
            "response.status == available",
        ],
        validator=lambda body: _validate_pet_fields(body, pet_id, initial_name, "available"),
    )

    # 3. Actualización: se parte del objeto obtenido por GET para conservar
    # categoría, tags y photoUrls. Solo se cambian nombre y estado.
    update_payload = {**retrieved_pet, "name": updated_name, "status": "sold"}
    update_response = _send_request(
        request,
        lambda: client.update_pet(update_payload),
        title="Actualizar nombre y estado a sold",
        detail="Se actualizó la mascota conservando el ID, cambiando el nombre y asignando el estado sold.",
        method="PUT", url=f"{client.base_url}/pet", request_data=update_payload,
    )
    _, _ = _validate_and_record(
        request,
        response=update_response,
        filename="03_actualizar_mascota_put_pet.json",
        title="Actualizar nombre y estado a sold",
        detail="Se actualizó la mascota conservando el ID, cambiando el nombre y asignando el estado sold.",
        method="PUT", request_data=update_payload,
        assertions=[
            "HTTP 200",
            f"response.id == {pet_id}",
            f"response.name == {updated_name}",
            "response.status == sold",
        ],
        validator=lambda body: _validate_pet_fields(body, pet_id, updated_name, "sold"),
    )

    # 4. Búsqueda: se verifica que el filtro sold incluya el recurso actualizado.
    # La búsqueda por estado puede devolver registros creados por otros usuarios.
    # Por eso se filtra por el ID único de esta ejecución y no basta con que la
    # respuesta sea una lista no vacía.
    status = "sold"
    find_response = _send_request(
        request,
        lambda: client.find_pets_by_status(status),
        title="Consultar la mascota modificada por estado",
        detail="Se consultó findByStatus con status=sold y se comprobó que la lista contiene la mascota actualizada.",
        method="GET", url=f"{client.base_url}/pet/findByStatus?status={status}",
        request_data={"status": status},
    )

    # El reporte HTML muestra un resumen legible de la búsqueda. El registro JSON
    # de la operación conserva el contenido de la respuesta HTTP recibida.
    report_summary: dict[str, Any] = {}

    def validate_find_results(body):
        """Localiza y valida en la respuesta el recurso creado por esta ejecución.

        ``findByStatus`` puede devolver mascotas de otras ejecuciones o
        usuarios; por ello no basta con comprobar que la lista no esté vacía.
        Se busca el ID dinámico y se validan los campos del registro exacto.
        """
        assert isinstance(body, list), "Expected a JSON array"
        # next() devuelve el primer elemento con el ID esperado; si no existe,
        # matching queda en None y la prueba falla con un mensaje identificable.
        matching = next((pet for pet in body if pet.get("id") == pet_id), None)
        assert matching is not None, f"Pet ID {pet_id} not found in sold status results"
        _validate_pet_fields(matching, pet_id, updated_name, "sold")

        # Se guardan métricas concisas para el detalle del HTML sin reemplazar
        # el JSON de intercambio, que es la evidencia técnica de la respuesta.
        report_summary.update({"items_returned": len(body), "matching_pet": matching})
        return matching

    _validate_and_record(
        request,
        response=find_response,
        filename="04_buscar_mascota_por_estado_sold.json",
        title="Consultar la mascota modificada por estado",
        detail="Se consultó findByStatus con status=sold y se comprobó que la lista contiene la mascota actualizada.",
        method="GET", request_data={"status": status},
        assertions=[
            "HTTP 200",
            "La respuesta es un arreglo JSON",
            f"La lista contiene el ID {pet_id}",
            f"El registro coincidente tiene name={updated_name}",
            "El registro coincidente tiene status=sold",
        ],
        validator=validate_find_results,
        response_for_report=report_summary,
    )
