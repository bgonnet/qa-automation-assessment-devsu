# Documentación técnica del código fuente

## 1. Objetivo de este documento

Este documento explica cómo se distribuyen las responsabilidades en el código fuente, qué hace cada módulo y cómo se relacionan las pruebas con las evidencias. Complementa las instrucciones de instalación y ejecución de `README.txt`; no las sustituye.

La solución contiene dos ejercicios independientes que comparten Pytest y el mecanismo de reporte:

- **E2E – SauceDemo:** automatización de la interfaz web mediante Playwright y Page Object Model.
- **API – Swagger PetStore:** consumo de servicios REST mediante Requests y validaciones con Pytest.

## 2. Vista general de arquitectura

```text
qa_automation_assessment/
├── api/
│   ├── clients/
│   │   └── petstore_client.py       # Cliente HTTP; no contiene aserciones del caso
│   └── tests/
│       └── test_pet_lifecycle.py    # Datos, secuencia API y validaciones
├── e2e/
│   ├── pages/                       # Page Objects por pantalla
│   │   ├── login_page.py
│   │   ├── inventory_page.py
│   │   ├── cart_page.py
│   │   └── checkout_page.py
│   └── tests/
│       └── test_purchase_flow.py    # Orquestación del escenario E2E
├── reports/
│   ├── evidencias/e2e/              # Capturas PNG
│   ├── evidencias/api/              # Intercambios HTTP en JSON
│   ├── reporte_ejecucion.html       # Informe consolidado
│   └── e2e_compra_saucedemo.webm    # Video E2E
├── conftest.py                      # Integración de evidencia con pytest-html
├── qa_reporting.py                  # Registro de pasos, capturas y JSON
├── package_submission.py             # Generación del ZIP limpio
└── Jenkinsfile                       # Pipeline de CI, reportes y artefactos
```

La dirección de dependencias es deliberada: los tests conocen los Page Objects o el cliente API; los componentes de página no conocen el test completo y el cliente API no contiene las aserciones del escenario. El módulo `qa_reporting.py` recibe los datos producidos por los tests y los prepara para el informe y los archivos de evidencia.

## 3. Ejercicio E2E: responsabilidades y flujo

### 3.1. `e2e/tests/test_purchase_flow.py`

Es el punto de entrada del ejercicio E2E. Define la configuración externa, prepara Playwright, coordina las páginas, ejecuta las aserciones y solicita las capturas de cada hito.

**Configuración:**

- `BASE_URL`, `USERNAME` y `PASSWORD` se leen de variables de entorno, con los valores de demostración indicados en la consigna como predeterminados.
- `HEADLESS` controla si Chromium se ejecuta en segundo plano o se muestra en pantalla.
- `VIDEO_DIR` es el directorio temporal usado por Playwright para grabar.
- `VIDEO_FILE` es la ruta fija a la que se copia el video terminado.
- `INTRO_HTML` define la portada visual inicial de la grabación; no forma parte de la aplicación bajo prueba.
- `_video_pause(page, milliseconds)` deja cada estado visible en el video. No reemplaza las esperas ni las aserciones funcionales.

**Función `test_complete_purchase_with_two_products`:**

1. Crea el directorio de video y lanza Playwright/Chromium.
2. Crea un contexto con grabación y viewport de 1280 × 720.
3. Presenta la portada y luego abre la aplicación.
4. Utiliza `LoginPage` para abrir y autenticar.
5. Utiliza `InventoryPage` para comprobar el catálogo, agregar los dos artículos y abrir el carrito.
6. Utiliza `CartPage` para validar que los nombres de ambos artículos estén presentes.
7. Utiliza `CheckoutPage` para completar los datos, validar el resumen y finalizar.
8. Captura cada punto de control mediante `capture_screenshot`.
9. Si se produce un error, intenta guardar `reports/e2e_failure.png`, registra el fallo y vuelve a lanzar la excepción.
10. Cierra el contexto y copia el video ya finalizado al nombre estable `reports/e2e_compra_saucedemo.webm`.

La estructura `try/except/finally` permite registrar el estado de error sin ocultarlo y asegurar el cierre del contexto y del navegador. Playwright termina de escribir el archivo de video al cerrar el contexto; por esa razón, el archivo se copia después de `context.close()`.

### 3.2. Page Objects

Los Page Objects encapsulan selectores y acciones de una pantalla. Cada constructor recibe el mismo objeto `Page` creado por el test.

| Clase | Métodos públicos | Responsabilidad |
|---|---|---|
| `LoginPage` | `open`, `login` | Abrir SauceDemo y enviar credenciales. |
| `InventoryPage` | `assert_loaded`, `add_product`, `assert_cart_count`, `open_cart` | Validar catálogo, agregar artículos, comprobar contador y navegar al carrito. |
| `CartPage` | `assert_contains_products`, `continue_to_checkout` | Comprobar artículos por nombre y avanzar al checkout. |
| `CheckoutPage` | `fill_customer_information`, `continue_to_overview`, `assert_order_overview`, `finish_order`, `assert_order_confirmation` | Completar datos, revisar artículos, finalizar y comprobar confirmación. |

Los selectores `data-test` se utilizan cuando están disponibles porque identifican controles de prueba por su propósito y no por su apariencia visual. Los selectores de texto y clases se limitan a elementos para los que el flujo actual utiliza esas referencias.

### 3.3. Relación entre pasos y capturas

| Archivo de captura | Comprobación documentada |
|---|---|
| `00_pantalla_login.png` | Formulario de autenticación visible. |
| `01_login_catalogo.png` | Acceso exitoso y página Products cargada. |
| `02_dos_productos_agregados.png` | Backpack y Bike Light agregados; contador en 2. |
| `03_carrito_validado.png` | Los dos nombres aparecen en el carrito. |
| `04_checkout_datos_comprador.png` | Formulario del comprador completado. |
| `05_resumen_checkout.png` | Resumen con dos artículos antes de finalizar. |
| `06_confirmacion_compra.png` | Mensaje final y texto de despacho. |

## 4. Ejercicio API: responsabilidades y flujo

### 4.1. `api/clients/petstore_client.py`

`PetStoreClient` encapsula el transporte HTTP. Su constructor prepara una sesión de Requests con encabezados JSON, URL base y timeout. El módulo no determina si una respuesta es correcta: devuelve `requests.Response` para que el test pueda revisar el código y el cuerpo.

| Método | Método HTTP y ruta | Uso en el escenario |
|---|---|---|
| `create_pet(payload)` | `POST /pet` | Crear la mascota. |
| `get_pet(pet_id)` | `GET /pet/{petId}` | Consultarla por ID. |
| `update_pet(payload)` | `PUT /pet` | Actualizar nombre y estado. |
| `find_pets_by_status(status)` | `GET /pet/findByStatus` | Consultar por estado. |
| `close()` | — | Cerrar la sesión. |

La URL base se puede reemplazar mediante `PETSTORE_BASE_URL`; el límite de espera se configura con `API_TIMEOUT`. Esto permite ajustar el entorno sin cambiar las operaciones del cliente.

### 4.2. `api/tests/test_pet_lifecycle.py`

El test genera un ID por ejecución y lo reutiliza en todo el ciclo. El payload inicial define el estado `available`, lo que permite verificar explícitamente la transición a `sold`.

| Orden | Operación | Validaciones principales |
|---|---|---|
| 1 | `POST /pet` | HTTP 200; ID, nombre y estado `available`. |
| 2 | `GET /pet/{petId}` | Se recupera la mascota creada con los mismos datos. |
| 3 | `PUT /pet` | Se conserva el ID, se actualiza el nombre y el estado queda `sold`. |
| 4 | `GET /pet/findByStatus?status=sold` | La respuesta es una lista y contiene el recurso creado con su nombre y estado actualizados. |

**Funciones auxiliares:**

- `petstore_client`: fixture que crea y cierra el cliente por prueba.
- `_send_request`: ejecuta una operación y registra la información disponible si ocurre una excepción de transporte antes de recibir respuesta.
- `_validate_and_record`: comprueba HTTP 200, convierte el cuerpo a JSON, ejecuta el validador y registra la respuesta incluso cuando la validación falla.
- `_validate_pet_fields`: verifica que el cuerpo de una mascota sea un objeto y que sus campos `id`, `name` y `status` coincidan con los valores esperados.
- `validate_find_results`: función interna del test que localiza la mascota por el ID de la ejecución dentro del arreglo devuelto por `findByStatus`.

### 4.3. Evidencia API

`qa_reporting.record_api_step` guarda cada intercambio en un archivo JSON y adjunta al reporte método, URL, código HTTP, tiempo medido, entrada, salida y aserciones. La evidencia permite distinguir una respuesta HTTP recibida de la validación funcional que se ejecuta sobre ella.

## 5. Mecanismo común de reporte

### `qa_reporting.py`

- `add_step`: agrega un registro al elemento actual de Pytest. Guarda título, detalle, estado, captura, datos y ruta a un artefacto.
- `capture_screenshot`: genera el directorio requerido, toma una captura PNG de la página y registra el checkpoint.
- `record_api_step`: serializa la solicitud y respuesta API a JSON y agrega un resumen al reporte.

### `conftest.py`

El hook `pytest_html_report_title` establece el título del documento. El helper `_render_evidence` construye el bloque HTML que se muestra en el detalle de cada caso: estado global, estado por paso, descripción, imagen embebida y datos JSON. El hook `pytest_runtest_makereport` incorpora ese bloque como contenido adicional cuando termina la fase de ejecución del test.

El informe usa imágenes embebidas en Base64, por lo que las capturas del detalle no dependen de rutas locales al abrir el HTML. Los JSON y el WebM se conservan además como archivos separados dentro de `reports/`.

## 6. Configuración y ejecución

Las instrucciones operativas completas están en `README.txt`. Los comandos principales, desde PowerShell y la raíz del proyecto, son:

```powershell
python -m pip install -r requirements.txt
python -m playwright install chromium
python -m pytest -v --html=reports/reporte_ejecucion.html --self-contained-html
```

Para ejecutar por separado:

```powershell
python -m pytest e2e/tests -v
python -m pytest api/tests -v
```

Variables de entorno principales:

| Variable | Aplicación | Valor predeterminado |
|---|---|---|
| `SAUCEDEMO_URL` | E2E | `https://www.saucedemo.com/` |
| `SAUCEDEMO_USER` | E2E | `standard_user` |
| `SAUCEDEMO_PASSWORD` | E2E | `secret_sauce` |
| `HEADLESS` | E2E | `true` |
| `PETSTORE_BASE_URL` | API | `https://petstore.swagger.io/v2` |
| `API_TIMEOUT` | API | `30` segundos |

## 7. Ejecución desde Jenkins

El `Jenkinsfile` de la raíz contiene un Pipeline declarativo que prepara Python,
instala las dependencias, instala Chromium, ejecuta ambos grupos de pruebas con Pytest,
genera XML JUnit e informe HTML, empaqueta la entrega cuando las pruebas finalizan
correctamente y archiva los artefactos disponibles. Contempla comandos para agentes
Windows y Linux. En Linux, el agente debe tener previamente las bibliotecas de sistema
que necesita Chromium.

No se activa un cron automáticamente. Para programar el job se puede utilizar
**Build periodically** desde la configuración de Jenkins o descomentar el bloque
`triggers` del Jenkinsfile. El ejemplo `H 7 * * 1-5` agenda una ejecución distribuida
dentro de la hora 07:00 de lunes a viernes, en la zona horaria del controlador Jenkins.

## 8. Criterio de lectura del código

Para comprender el caso E2E, conviene leer primero `e2e/tests/test_purchase_flow.py` y luego el Page Object que corresponde a cada pantalla. Para API, leer primero `api/tests/test_pet_lifecycle.py` y después `api/clients/petstore_client.py`. Finalmente, `qa_reporting.py` y `conftest.py` explican cómo se producen y presentan las evidencias.

Esta organización separa el escenario funcional, las interacciones con la aplicación o el servicio, y la presentación del resultado. El código fuente contiene docstrings en módulos, clases, métodos y funciones auxiliares para que la explicación también esté disponible desde el propio editor mediante IntelliSense o inspección de documentación.
