"""Page Object del catálogo de productos de SauceDemo."""

import re

from playwright.sync_api import Page, expect


class InventoryPage:
    """Representa la pantalla Products y las acciones del catálogo."""

    def __init__(self, page: Page):
        """Conserva la página Playwright sobre la que se realizan las acciones."""
        self.page = page

    def assert_loaded(self) -> None:
        """Verifica URL y título para confirmar que el catálogo terminó de cargar."""
        # Se comprueban dos señales: la ruta inventory.html y el título Products.
        # Esto evita considerar exitoso el login si la aplicación muestra otra pantalla.
        expect(self.page).to_have_url(re.compile(r".*inventory\.html"))
        expect(self.page.locator(".title")).to_have_text("Products")

    def add_product(self, product_slug: str) -> None:
        """Agrega al carrito el producto identificado por su slug de SauceDemo.

        El slug corresponde a la parte variable del atributo data-test, por
        ejemplo ``sauce-labs-backpack``. De esta manera el mismo método sirve
        para distintos productos sin duplicar la acción de clic.
        """
        self.page.locator(f'[data-test="add-to-cart-{product_slug}"]').click()

    def assert_cart_count(self, expected_count: str) -> None:
        """Comprueba el número que muestra el indicador del carrito."""
        # Esta validación confirma la cantidad; el contenido se verifica luego
        # en CartPage para evitar depender únicamente del contador visual.
        expect(self.page.locator(".shopping_cart_badge")).to_have_text(expected_count)

    def open_cart(self) -> None:
        """Abre el carrito desde el icono de navegación del catálogo."""
        self.page.locator(".shopping_cart_link").click()
