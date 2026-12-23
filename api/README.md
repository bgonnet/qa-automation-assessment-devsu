# Documentación del módulo API – Swagger PetStore

## Propósito

Este módulo automatiza el ciclo de vida de una mascota utilizando la API REST de Swagger PetStore. La implementación seleccionada corresponde a la opción 2 del ejercicio API.

El escenario se mantiene en un solo caso de prueba para que las cuatro operaciones compartan el mismo identificador y se ejecuten en el orden funcional requerido: crear, consultar, actualizar y buscar por estado.

## Organización de archivos

| Archivo | Responsabilidad |
|---|---|
| `api/clients/petstore_client.py` | Encapsula URL base, timeout, encabezados y operaciones HTTP. |
| `api/tests/test_pet_lifecycle.py` | Orquesta el escenario y contiene las validaciones funcionales. |
| `reports/evidencias/api/` | Conserva un JSON por operación con solicitud, respuesta y aserciones. |

## Cliente HTTP: `PetStoreClient`

La clase `PetStoreClient` separa el transporte HTTP de las reglas de prueba. Usa `requests.Session` para mantener una configuración común durante el caso y centraliza el timeout. La URL base se puede configurar mediante `PETSTORE_BASE_URL`; el timeout, mediante `API_TIMEOUT`.

| Método | Endpoint | Función |
|---|---|---|
| `create_pet(payload)` | `POST /pet` | Envía el JSON de una nueva mascota. |
| `get_pet(pet_id)` | `GET /pet/{petId}` | Recupera una mascota por su ID. |
| `update_pet(payload)` | `PUT /pet` | Actualiza la representación de la mascota. |
| `find_pets_by_status(status)` | `GET /pet/findByStatus` | Busca recursos usando el parámetro `status`. |
| `close()` | — | Cierra la sesión HTTP y libera recursos. |

Los métodos devuelven el objeto `requests.Response`. No convierten silenciosamente la respuesta ni deciden si la prueba pasó: esa responsabilidad queda en el módulo de pruebas, donde se inspeccionan el código HTTP y el cuerpo.

## Caso de prueba: `test_create_read_update_and_find_pet_by_status`

1. **Preparación de datos.** Se genera un ID para la ejecución y se define un nombre inicial. La mascota se crea con estado `available`.
2. **Creación.** `POST /pet` envía el payload. Se valida HTTP 200 y que el ID, nombre y estado devueltos coincidan con los enviados.
3. **Consulta por ID.** `GET /pet/{petId}` recupera el recurso y vuelve a comprobar ID, nombre y estado.
4. **Actualización.** Se utiliza el objeto consultado como base del payload, se cambia el nombre y se asigna `sold`. `PUT /pet` debe devolver el mismo ID y los nuevos valores.
5. **Búsqueda por estado.** `GET /pet/findByStatus?status=sold` debe devolver un arreglo que contenga la mascota de esta ejecución. Se valida el ID, el nombre actualizado y el estado `sold`.

## Funciones auxiliares de la prueba

- `petstore_client` es una fixture de Pytest. Crea el cliente antes del caso y lo cierra en `finally`, incluso si la prueba falla.
- `_send_request` ejecuta la operación HTTP. Si la solicitud falla antes de recibir respuesta (por ejemplo, por timeout o conexión), registra los datos disponibles y vuelve a lanzar la excepción.
- `_validate_and_record` verifica el código HTTP y delega la comprobación del cuerpo en un validador. Registra la respuesta y las aserciones tanto cuando pasan como cuando fallan.
- `_validate_pet_fields` centraliza la comparación de ID, nombre y estado.
- `validate_find_results`, definido dentro del caso, localiza en el arreglo la mascota identificada por el ID de la ejecución y valida sus datos finales.

## Evidencia generada

Cada operación genera un archivo JSON en `reports/evidencias/api/`. El documento incluye método, URL, encabezados relevantes, payload o parámetros, código HTTP, tiempo de respuesta, cuerpo disponible, aserciones y estado de validación. El informe HTML presenta el resumen de esos mismos datos dentro del detalle del caso.

Los archivos JSON del ZIP son evidencia de la ejecución incluida. Al ejecutar nuevamente el caso, se reemplazan con los datos de las respuestas recibidas en esa ejecución.

## Ejecución independiente

Desde la raíz del proyecto:

```powershell
python -m pytest api/tests -v
```

Para actualizar el informe HTML consolidado, ejecutar el comando general documentado en `README.txt`.

## Consideraciones

- PetStore es un servicio público de demostración; depende de la conectividad y disponibilidad del proveedor.
- El ID se genera dinámicamente para evitar depender de un registro fijo.
- El escenario valida el flujo positivo solicitado. No pretende cubrir pruebas negativas, rendimiento ni seguridad, porque están fuera del alcance seleccionado.
