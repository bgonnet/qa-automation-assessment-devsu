"""Escenario E2E de compra completa en SauceDemo con dos productos.

El test coordina los Page Objects de Login, Inventory, Cart y Checkout.
Además de validar cada transición, guarda una captura por hito y graba
el recorrido del navegador en WebM para facilitar la revisión manual.
"""

import os
import shutil

import pytest
from playwright.sync_api import expect, sync_playwright

from e2e.pages.login_page import LoginPage
from e2e.pages.inventory_page import InventoryPage
from e2e.pages.cart_page import CartPage
from e2e.pages.checkout_page import CheckoutPage
from qa_reporting import add_step, capture_screenshot

# Configuración externa: permite cambiar URL, credenciales o modo de navegador
# sin modificar la lógica del test. Los valores predeterminados son los usuarios
# de demostración publicados por SauceDemo y utilizados en la consigna.
BASE_URL = os.getenv("SAUCEDEMO_URL", "https://www.saucedemo.com/")
USERNAME = os.getenv("SAUCEDEMO_USER", "standard_user")
PASSWORD = os.getenv("SAUCEDEMO_PASSWORD", "secret_sauce")
HEADLESS = os.getenv("HEADLESS", "true").lower() != "false"
VIDEO_DIR = os.path.join("reports", "videos")
VIDEO_FILE = os.path.join("reports", "e2e_compra_saucedemo.webm")


# La portada identifica el ejercicio cuando alguien reproduce el WebM. Se muestra
# dentro de la misma pestaña antes de navegar al sitio real; no es parte de SauceDemo.
INTRO_HTML = """<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Evaluación QA | Automatización E2E</title>
  <style>
    * { box-sizing: border-box; }
    body {
      margin: 0; min-height: 100vh; display: grid; place-items: center;
      background: #101827; color: #f8fafc;
      font-family: "Segoe UI", Arial, sans-serif;
    }
    main {
      width: min(900px, 88vw); padding: 56px 64px;
      border: 1px solid #334155; border-radius: 18px;
      background: #172235; box-shadow: 0 24px 70px #0006;
    }
    .eyebrow { color: #67e8c2; font-size: 15px; letter-spacing: 2px;
      font-weight: 700; text-transform: uppercase; }
    h1 { margin: 18px 0 10px; font-size: 38px; }
    p { color: #cbd5e1; font-size: 21px; line-height: 1.55; }
    .flow { margin-top: 32px; padding-top: 22px; border-top: 1px solid #475569;
      color: #e2e8f0; font-size: 17px; }
  </style>
</head>
<body>
  <main>
    <div class="eyebrow">Evaluación técnica · QA Automation</div>
    <h1>Prueba E2E de compra</h1>
    <p>Automatización del flujo de compra en SauceDemo con Python, Pytest y Playwright.</p>
    <div class="flow">Inicio de sesión → Selección de productos → Carrito → Checkout → Confirmación</div>
  </main>
</body>
</html>"""


def _video_pause(page, milliseconds: int = 800) -> None:
    """Mantiene visible el estado actual durante la grabación.

    Esta pausa solo mejora la legibilidad del video; las verificaciones de
    sincronización funcional se realizan mediante las aserciones de Playwright.
    No se utiliza como sustituto de una espera por condición del elemento.
    """
    page.wait_for_timeout(milliseconds)


@pytest.mark.e2e
def test_complete_purchase_with_two_products(request):
    """Ejecuta y evidencia el recorrido de compra solicitado en la consigna.

    Secuencia:
      1. Abrir SauceDemo y comprobar el formulario de acceso.
      2. Autenticarse y validar el catálogo.
      3. Agregar Backpack y Bike Light y comprobar el contador.
      4. Revisar que ambos productos estén en el carrito.
      5. Completar los datos del comprador.
      6. Validar el resumen de la orden y finalizarla.
      7. Comprobar el mensaje de confirmación.

    El test crea su propio navegador y contexto para habilitar la grabación.
    El contexto se cierra en ``finally`` porque Playwright finaliza el archivo
    WebM al cerrar dicho contexto. Si ocurre una excepción, se intenta guardar
    una captura del punto de fallo y el error se propaga a Pytest.
    """
    # Se crean las carpetas antes de iniciar el navegador para evitar que una
    # ruta inexistente impida la grabación o el almacenamiento de las evidencias.
    # request es una fixture integrada de Pytest que identifica el test actual;
    # qa_reporting la utiliza para asociar capturas y datos al detalle del HTML.
    os.makedirs(VIDEO_DIR, exist_ok=True)
    os.makedirs(os.path.dirname(VIDEO_FILE), exist_ok=True)

    with sync_playwright() as playwright:
        # El navegador se inicia en modo headless por defecto, adecuado para CI.
        # HEADLESS=false permite mostrar la ventana durante una revisión manual.
        browser = playwright.chromium.launch(headless=HEADLESS)

        # Playwright graba por contexto, no por test. Se define el mismo viewport
        # para que video y capturas tengan dimensiones consistentes.
        context = browser.new_context(
            record_video_dir=VIDEO_DIR,
            record_video_size={"width": 1280, "height": 720},
            viewport={"width": 1280, "height": 720},
        )
        page = context.new_page()
        video = page.video

        try:
            # Evita que la grabación comience mostrando una pestaña about:blank.
            # La tarjeta es una introducción del video, no una pantalla de la aplicación.
            page.set_content(INTRO_HTML, wait_until="load")
            _video_pause(page, 1200)

            # A partir de este punto, el test describe el caso de uso y delega
            # las acciones de cada pantalla en su Page Object correspondiente.
            # LoginPage encapsula los campos y el botón de autenticación; la
            # aserción siguiente confirma que la navegación terminó en el login.
            login = LoginPage(page)
            login.open(BASE_URL)
            expect(page.locator('[data-test="username"]')).to_be_visible()
            _video_pause(page, 600)
            capture_screenshot(
                page, request, "00_pantalla_login.png", "Pantalla de autenticación",
                "Se abrió SauceDemo y se verificó que el formulario de acceso está visible.",
            )

            # Después de autenticar, InventoryPage comprueba que el usuario llegó
            # al catálogo; un clic exitoso por sí solo no prueba que el login pasó.
            login.login(USERNAME, PASSWORD)
            inventory = InventoryPage(page)
            inventory.assert_loaded()
            _video_pause(page, 900)
            capture_screenshot(
                page, request, "01_login_catalogo.png", "Autenticación exitosa",
                "Se inició sesión con standard_user y se verificó que la página Products está cargada.",
            )

            # Se seleccionan los dos artículos indicados en el escenario. Se
            # valida el contador aquí y los nombres concretos al entrar al carrito.
            inventory.add_product("sauce-labs-backpack")
            inventory.add_product("sauce-labs-bike-light")
            inventory.assert_cart_count("2")
            _video_pause(page, 900)
            capture_screenshot(
                page, request, "02_dos_productos_agregados.png", "Dos productos agregados",
                "Se agregaron Sauce Labs Backpack y Sauce Labs Bike Light; el indicador del carrito muestra 2.",
            )

            # La comprobación del carrito busca ambos nombres para descartar que
            # el contador sea 2 pero corresponda a productos distintos.
            inventory.open_cart()
            cart = CartPage(page)
            cart.assert_contains_products(["Sauce Labs Backpack", "Sauce Labs Bike Light"])
            _video_pause(page, 900)
            capture_screenshot(
                page, request, "03_carrito_validado.png", "Carrito de compras validado",
                "El carrito muestra los dos productos requeridos antes de continuar al checkout.",
            )
            cart.continue_to_checkout()

            # Los datos son valores de prueba. CheckoutPage contiene los selectores
            # de los tres campos y evita mezclar detalles de la UI con el escenario.
            checkout = CheckoutPage(page)
            checkout.fill_customer_information("QA", "Automation", "170150")
            _video_pause(page, 900)
            capture_screenshot(
                page, request, "04_checkout_datos_comprador.png", "Formulario de compra completado",
                "Se completaron First Name, Last Name y Zip/Postal Code antes de continuar.",
            )

            # Antes de enviar la compra, se valida que el resumen corresponde a
            # una orden con los dos artículos seleccionados en pasos anteriores.
            checkout.continue_to_overview()
            checkout.assert_order_overview()
            _video_pause(page, 1000)
            capture_screenshot(
                page, request, "05_resumen_checkout.png", "Resumen de compra",
                "Se verificó que el resumen del checkout mantiene los dos artículos antes de finalizar.",
            )

            # La confirmación se valida antes de tomar la última captura y de
            # mantener la pantalla visible durante la pausa final del video.
            checkout.finish_order()
            checkout.assert_order_confirmation()
            _video_pause(page, 3000)
            capture_screenshot(
                page, request, "06_confirmacion_compra.png", "Compra finalizada",
                "La pantalla confirma 'Thank you for your order!' y muestra el mensaje de despacho.",
            )
        except Exception as exc:
            # Si cualquier acción o aserción falla, se conserva el estado visible
            # del navegador. La excepción se vuelve a lanzar para que Pytest
            # registre el caso como FAILED y no oculte el defecto.
            os.makedirs("reports", exist_ok=True)
            failure_path = "reports/e2e_failure.png"
            screenshot_error = None
            try:
                page.screenshot(path=failure_path, full_page=True)
            except Exception as capture_exc:
                screenshot_error = f" No fue posible guardar la captura: {capture_exc}"
                failure_path = None
            add_step(
                request,
                "Punto de fallo de la prueba E2E",
                f"La ejecución se interrumpió: {type(exc).__name__}: {exc}.{screenshot_error or ''}",
                status="ERROR",
                screenshot=failure_path,
            )
            raise
        finally:
            # El WebM solo queda completo cuando Playwright cierra el contexto.
            # Se copia a un nombre estable para que README y empaquetado apunten
            # siempre al mismo archivo, sin depender del nombre temporal creado
            # por Playwright.
            try:
                context.close()
                if video is not None:
                    # video.path() devuelve la ubicación temporal administrada
                    # por Playwright; se copia a la ruta estable que usa README.
                    recorded_path = video.path()
                    shutil.copy2(recorded_path, VIDEO_FILE)
                    if os.path.exists(recorded_path) and os.path.abspath(recorded_path) != os.path.abspath(VIDEO_FILE):
                        os.remove(recorded_path)
                    if os.path.exists(VIDEO_FILE) and os.path.getsize(VIDEO_FILE) > 10_000:
                        add_step(
                            request, "Video de ejecución generado",
                            "La grabación WebM se guardó después de cerrar el contexto del navegador.",
                            status="GENERADO", artifact=VIDEO_FILE,
                        )
            finally:
                browser.close()
