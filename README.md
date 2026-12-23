# Evaluación técnica QA – Bruno Gonnet – Automatización E2E y API

## 1. OBJETIVO Y ALCANCE
Este proyecto contiene los dos ejercicios seleccionados para la evaluación:

- Automatización E2E, opción 2: flujo de compra en SauceDemo.
- Automatización de API, opción 2: ciclo de vida de una mascota en Swagger PetStore.

Se desarrolló un único proyecto para mantener juntos el código, las instrucciones,
los informes y las evidencias de ambos ejercicios.

## 2. TECNOLOGÍAS Y MOTIVO DE SELECCIÓN
La consigna permite utilizar cualquier framework y presenta Serenity, Cypress,
Selenium WebDriver y Karate como herramientas deseables. No las establece como
requisitos excluyentes. Por eso se seleccionaron herramientas que permiten resolver
los escenarios solicitados y mantener una implementación sencilla de ejecutar.

Python 3.12
  Lenguaje utilizado para las pruebas E2E y API. Permite mantener ambos ejercicios
  en el mismo lenguaje y compartir el mismo ejecutor de pruebas.

Pytest 8.4.2
  Ejecutor de pruebas. Organiza los casos, ejecuta aserciones, devuelve el resultado
  de cada prueba y permite separar los escenarios mediante marcadores.

Playwright 1.66.1
  Herramienta de automatización de navegador utilizada en SauceDemo. Interactúa con
  los controles de la página, espera condiciones de forma integrada y permite tomar
  capturas y grabar la sesión del navegador.

Requests 2.32.5
  Cliente HTTP utilizado para consumir la API REST de PetStore. Permite enviar
  solicitudes GET, POST y PUT, establecer timeout y revisar código y cuerpo de
  respuesta.

Page Object Model (POM)
  Patrón aplicado al ejercicio E2E. Las páginas Login, Inventory, Cart y Checkout
  concentran sus selectores y acciones, mientras el test describe el flujo completo.

pytest-html
  Plugin de Pytest que genera el informe HTML. El proyecto incorpora una sección
  de evidencia por pasos en el detalle de cada prueba.

Chromium
  Navegador instalado mediante Playwright para ejecutar el escenario E2E.

WebM
  Formato del video generado por Playwright. La grabación permite revisar el flujo
  de compra sin depender únicamente de las capturas estáticas.

No se utiliza Cypress ni Karate porque la consigna permite otras herramientas.
Playwright cubre la automatización de navegador y Requests cubre las operaciones
HTTP requeridas; ambas pruebas se ejecutan mediante Pytest.

## 3. ESTRUCTURA DEL PROYECTO
qa_automation_assessment/
  api/
    README.md                        Explicación del módulo API
    clients/petstore_client.py       Cliente HTTP de PetStore
    tests/test_pet_lifecycle.py      Prueba de las cuatro operaciones API
  e2e/
    README.md                        Explicación del módulo E2E
    pages/                           Page Objects del flujo de compra
    tests/test_purchase_flow.py      Prueba E2E completa
  reports/
    evidencias/e2e/                  Capturas PNG por checkpoint
    evidencias/api/                  Evidencias JSON por operación
    reporte_ejecucion.html           Informe consolidado de Pytest
    e2e_compra_saucedemo.webm         Video de la ejecución E2E
  conftest.py                        Integración de evidencia con pytest-html
  qa_reporting.py                    Funciones para registrar capturas y datos API
  pytest.ini                         Configuración de Pytest y marcadores
  requirements.txt                   Dependencias de Python
  README.txt                         Estas instrucciones
  README.md                          Versión para GitHub
  DOCUMENTACION_TECNICA.md           Explicación detallada del código y arquitectura
  conclusiones.txt                   Hallazgos y conclusiones
  package_submission.py               Utilería de empaquetado integrada al pipeline Jenkins
  Jenkinsfile                         Pipeline de ejemplo para CI y ejecución programada

## 4. DOCUMENTACIÓN DEL CÓDIGO FUENTE
Para revisar la implementación sin limitarse a las instrucciones de ejecución:

- `DOCUMENTACION_TECNICA.md`: arquitectura general, responsabilidad de cada módulo, secuencia E2E y API, helpers de reporte y relación entre código y evidencias.
- `e2e/README.md`: explicación de cada Page Object, sus métodos y el flujo de compra.
- `api/README.md`: explicación del cliente PetStore, las cuatro operaciones y las funciones auxiliares de validación.
- Los propios archivos `.py` incluyen docstrings en español a nivel de módulo, clase y método, además de comentarios en las secciones donde la decisión técnica lo requiere.

Orden sugerido para leer el código: `e2e/tests/test_purchase_flow.py` y luego sus Page Objects; para API, `api/tests/test_pet_lifecycle.py` y después `api/clients/petstore_client.py`. Para entender el reporte, continuar con `qa_reporting.py` y `conftest.py`.

## 5. REQUISITOS PREVIOS
- Windows 10/11 o un sistema compatible con Python y Playwright.
- Python 3.10 o superior. La ejecución documentada se realizó con Python 3.12.10.
- Conexión a Internet para acceder a SauceDemo y Swagger PetStore.
- Chromium, instalado en el paso de configuración de Playwright.

## 6. INSTALACIÓN Y EJECUCIÓN EN WINDOWS (POWERSHELL)
Los siguientes son los comandos directos utilizados en la consola de Windows para
instalar y ejecutar el proyecto. Deben ejecutarse desde la carpeta raíz, donde se
encuentran requirements.txt y pytest.ini.

Paso 1. Abrir PowerShell en la carpeta del proyecto.

Paso 2. Verificar la versión de Python:

    python --version

Paso 3. Instalar las dependencias:

    python -m pip install -r requirements.txt

Si aparece "Defaulting to user installation because normal site-packages is not
writeable", pip instala los paquetes en el directorio del usuario porque no tiene
permisos de escritura en la instalación global de Python. Es un mensaje informativo;
el resultado se confirma al finalizar el comando.

Paso 4. Instalar Chromium para Playwright:

    python -m playwright install chromium

Paso 5. Ejecutar ambos ejercicios y generar el informe HTML:

    python -m pytest -v --html=reports/reporte_ejecucion.html --self-contained-html

Paso 6. Esperar a que Pytest termine. La consola debe volver al prompt de PowerShell
y mostrar el resumen final, por ejemplo:

    2 passed

No abrir ni copiar el informe mientras la ejecución siga en curso. El comando
anterior ejecuta E2E y API porque pytest.ini declara ambas carpetas en testpaths.


Paso 7. Abrir el informe:

    Start-Process .\reports\reporte_ejecucion.html

En el informe, expandir el detalle de cada prueba para consultar la sección
"Evidencia detallada por pasos". El HTML es autocontenido: las capturas se insertan
como imágenes embebidas y no dependen de rutas locales para visualizarse. Aparte del reporte tambien se genera un video de la prueba funcional e2e: 

    \reports\e2e_compra_saucedemo.webm

## 7. EJECUCIÓN Y PROGRAMACIÓN DESDE JENKINS (Opcional, solo es una sugerencia para indicar que este proyecto puede ejecutarse rapidamente desde jenkins)

El repositorio incluye un `Jenkinsfile` declarativo para ejecutar ambos ejercicios
sobre un agente Windows o Linux que tenga Python instalado y acceso a Internet.
El pipeline crea un entorno virtual, instala las dependencias, instala Chromium,
ejecuta Pytest con salidas JUnit y HTML, empaqueta el ZIP cuando las pruebas terminan
correctamente y archiva los reportes y evidencias del build.

Para utilizarlo, crear un job de tipo **Pipeline**, seleccionar **Pipeline script from
SCM**, conectar el repositorio y elegir la rama. El agente debe disponer de Python 3,
permisos para instalar dependencias y conectividad con SauceDemo y PetStore. En agentes
Linux se deben instalar previamente las bibliotecas del sistema que requiere Chromium.

La programación no está activada por defecto en el Jenkinsfile. Puede habilitarse en
la configuración del job con **Build periodically** o descomentando el bloque `triggers`
del archivo. Por ejemplo, `H 7 * * 1-5` programa una ejecución en algún minuto de la
hora 07:00, de lunes a viernes, según la zona horaria del controlador Jenkins. También
se puede seleccionar otro horario de acuerdo con la ventana de ejecución del equipo.

El pipeline conserva el XML para tendencias de pruebas y archiva el HTML, el video,
las capturas, los JSON y el ZIP generado. Para conocer los prerrequisitos y el alcance,
consultar también `conclusiones.txt`.

## 8. QUÉ SE VALIDA EN CADA EJERCICIO
E2E – SAUCEDEMO
1) Se abre la página y se comprueba que el formulario de inicio de sesión está visible.
2) Se autentica con standard_user / secret_sauce y se valida la página Products.
3) Se agregan Sauce Labs Backpack y Sauce Labs Bike Light; el contador debe indicar 2.
4) Se abre el carrito y se comprueba que ambos productos están presentes.
5) Se completan First Name, Last Name y Zip/Postal Code.
6) Se valida el resumen con dos artículos y se finaliza la compra.
7) Se verifica el encabezado "Thank you for your order!" y el mensaje de despacho.

El video \reports\e2e_compra_saucedemo.webm incluye una portada breve, el flujo del navegador y una pausa en la pantalla
final para que la confirmación pueda revisarse. Playwright finaliza y guarda el WebM
al cerrar el contexto del navegador.

API – SWAGGER PETSTORE
1) POST /pet: crea una mascota con ID generado para la ejecución y estado available.
2) GET /pet/{petId}: consulta el recurso recién creado y valida sus datos.
3) PUT /pet: actualiza el nombre y cambia el estado a sold.
4) GET /pet/findByStatus?status=sold: busca por estado y comprueba que la respuesta
   contiene el ID y los datos actualizados de la mascota creada.

El test conserva el ID entre operaciones. Las validaciones comparan el ID, nombre y
estado de la mascota, no solamente el código HTTP.

## 9. EVIDENCIAS Y ENTREGABLES
Informe HTML:
  reports/reporte_ejecucion.html
  Resumen de Pytest y detalle de cada paso para los dos casos de prueba.

Capturas E2E:
  reports/evidencias/e2e/
  Una imagen PNG por checkpoint, además de las imágenes embebidas en el informe.

Evidencia API:
  reports/evidencias/api/
  Un archivo JSON por operación con método, URL, parámetros o payload, código HTTP,
  tiempo de respuesta, cuerpo o resumen de respuesta y aserciones registradas por el caso de prueba.

Video E2E:
  reports/e2e_compra_saucedemo.webm
  Reproducirlo con VLC, el reproductor multimedia de Windows o un navegador compatible.

Código fuente:
  e2e/ y api/

Documentación:
  README.txt, README.md, DOCUMENTACION_TECNICA.md, api/README.md,
  e2e/README.md y conclusiones.txt.

## 10. EJECUCIÓN POR SEPARADO (OPCIONAL)
Solo E2E:

    python -m pytest e2e/tests -v

Solo API:

    python -m pytest api/tests -v

Para generar un informe HTML de una ejecución consolidada, usar nuevamente el
comando del paso 5 con ambas carpetas incluidas.

## 11. VARIABLES CONFIGURABLES
SAUCEDEMO_URL       URL de SauceDemo. Valor predeterminado: https://www.saucedemo.com/
SAUCEDEMO_USER      Usuario. Valor predeterminado: standard_user
SAUCEDEMO_PASSWORD  Contraseña. Valor predeterminado: secret_sauce
HEADLESS            true (predeterminado) o false para mostrar el navegador.
PETSTORE_BASE_URL   URL base de PetStore. Valor predeterminado: https://petstore.swagger.io/v2
API_TIMEOUT         Timeout HTTP en segundos. Valor predeterminado: 30.

Ejemplo para ver el navegador en PowerShell:

    $env:HEADLESS = "false"
    python -m pytest e2e/tests -v
    Remove-Item Env:HEADLESS

## 12. ENTORNO VIRTUAL (OPCIONAL)
Para aislar las dependencias en una instalación nueva:

    python -m venv .venv
    .\.venv\Scripts\Activate.ps1
    python -m pip install -r requirements.txt
    python -m playwright install chromium

Si PowerShell bloquea la activación, se puede omitir el entorno virtual y seguir los
comandos directos del paso 5 con el Python instalado.


## 13. CONSIDERACIONES
- SauceDemo y PetStore son servicios públicos de demostración. Su disponibilidad y
  comportamiento pueden cambiar; una interrupción externa puede afectar la prueba.
- Los tiempos HTTP registrados corresponden a una sola ejecución y no son una prueba
  de rendimiento ni un SLA.
- El usuario y la contraseña de SauceDemo son credenciales públicas de demostración.
- La prueba API crea y actualiza un registro en el servicio público PetStore.
- El alcance implementado corresponde a las dos opciones seleccionadas; no pretende
  cubrir escenarios negativos, rendimiento, seguridad ni compatibilidad multi-browser.
