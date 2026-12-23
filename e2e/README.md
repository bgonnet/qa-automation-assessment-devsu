# Documentación del módulo E2E – SauceDemo

## Propósito

Este módulo automatiza un flujo de compra completo en SauceDemo, correspondiente a la opción 2 del ejercicio E2E. El caso utiliza Playwright con la API síncrona de Python y está organizado con el patrón Page Object Model (POM).

El test describe el recorrido funcional; las clases de `e2e/pages/` encapsulan los selectores y las acciones de cada pantalla. Esta separación evita que el caso principal se convierta en una secuencia extensa de localizadores y clics.

## Organización de archivos

| Archivo | Responsabilidad |
|---|---|
| `e2e/tests/test_purchase_flow.py` | Coordina el flujo, las aserciones, las capturas y la grabación de video. |
| `e2e/pages/login_page.py` | Selectores y acciones de autenticación. |
| `e2e/pages/inventory_page.py` | Validación del catálogo y selección de productos. |
| `e2e/pages/cart_page.py` | Comprobación de los productos en el carrito y navegación al checkout. |
| `e2e/pages/checkout_page.py` | Datos del comprador, resumen y confirmación. |

## Patrón Page Object Model

Cada clase recibe el objeto `Page` de Playwright en su constructor. De esa forma, no crea navegadores por su cuenta: trabaja sobre la página que administra el test principal.

### `LoginPage`

- `__init__`: define los localizadores del usuario, contraseña y botón Login mediante atributos `data-test`.
- `open(base_url)`: navega a la URL configurada.
- `login(username, password)`: completa las credenciales y envía el formulario.

### `InventoryPage`

- `assert_loaded()`: verifica que la URL corresponda al inventario y que el título sea `Products`.
- `add_product(product_slug)`: pulsa el botón asociado al identificador del producto.
- `assert_cart_count(expected_count)`: valida el contador visible del carrito.
- `open_cart()`: accede al carrito desde el catálogo.

### `CartPage`

- `assert_contains_products(product_names)`: verifica que cada nombre esperado esté visible. Complementa la validación del contador porque comprueba el contenido real del carrito.
- `continue_to_checkout()`: pulsa Checkout para abrir el formulario de compra.

### `CheckoutPage`

- `fill_customer_information(...)`: completa nombre, apellido y código postal.
- `continue_to_overview()`: envía el formulario para mostrar el resumen.
- `assert_order_overview()`: valida el título del resumen y la presencia de dos artículos.
- `finish_order()`: vuelve a comprobar el resumen antes de finalizar la orden.
- `assert_order_confirmation()`: valida el encabezado `Thank you for your order!` y el texto de despacho.

## Secuencia implementada en el test

1. Se inicia Playwright, se lanza Chromium y se crea un contexto con viewport 1280 × 720 y grabación habilitada.
2. Se presenta una portada breve en la pestaña para identificar el video y evitar que comience con una página vacía.
3. Se abre SauceDemo, se comprueba que el formulario de acceso esté visible y se guarda `00_pantalla_login.png`.
4. Se inicia sesión con el usuario de demostración, se valida el catálogo y se guarda `01_login_catalogo.png`.
5. Se agregan Sauce Labs Backpack y Sauce Labs Bike Light, se valida el contador 2 y se guarda `02_dos_productos_agregados.png`.
6. Se abre el carrito, se comprueba la presencia de ambos productos y se guarda `03_carrito_validado.png`.
7. Se completa el formulario del comprador y se guarda `04_checkout_datos_comprador.png`.
8. Se revisa el resumen con dos artículos y se guarda `05_resumen_checkout.png`.
9. Se finaliza la orden, se comprueba el mensaje de confirmación y se guarda `06_confirmacion_compra.png`.
10. Se mantiene la pantalla final visible unos segundos. En el bloque `finally`, se cierra el contexto para que Playwright complete el WebM y se copia a `reports/e2e_compra_saucedemo.webm`.

Las pausas breves se utilizan para que los estados importantes sean legibles en la grabación. Las validaciones funcionales se realizan con las aserciones de Playwright (`expect`), no dependen de esas pausas.

## Manejo de errores y video

Si una acción o aserción falla, el test intenta capturar el estado actual en `reports/e2e_failure.png`, registra el punto de fallo en el informe y propaga la excepción para que Pytest marque la prueba como fallida.

El archivo de video se completa cuando se cierra el contexto del navegador. Por eso el cierre está en `finally`: se ejecuta tanto si el caso termina correctamente como si ocurre una excepción. El nombre de destino es estable para facilitar su referencia desde la documentación y el script de empaquetado.

## Configuración

| Variable | Valor predeterminado | Uso |
|---|---|---|
| `SAUCEDEMO_URL` | `https://www.saucedemo.com/` | URL de la aplicación. |
| `SAUCEDEMO_USER` | `standard_user` | Usuario de demostración. |
| `SAUCEDEMO_PASSWORD` | `secret_sauce` | Contraseña de demostración. |
| `HEADLESS` | `true` | `false` muestra el navegador durante la ejecución. |

## Evidencia generada

- Capturas: `reports/evidencias/e2e/`.
- Video: `reports/e2e_compra_saucedemo.webm`.
- Informe: `reports/reporte_ejecucion.html`.

Las capturas se registran en los pasos del test y se insertan en el HTML como imágenes embebidas. El video se conserva como archivo independiente para reproducir el recorrido.

## Ejecución independiente

Desde la raíz del proyecto:

```powershell
python -m playwright install chromium
python -m pytest e2e/tests -v
```

Para generar el informe HTML consolidado de E2E y API, usar el comando general de `README.txt`.
