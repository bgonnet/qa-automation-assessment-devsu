"""Page Object del carrito de compras de SauceDemo."""

from playwright.sync_api import Page, expect


class CartPage:
    """Contiene las verificaciones del contenido del carrito y su navegación."""

    def __init__(self, page: Page):
        """Recibe la página que ya se encuentra en la vista del carrito."""
        self.page = page

    def assert_contains_products(self, product_names: list[str]) -> None:
        """Verifica que cada producto esperado esté visible en el carrito."""
        # Se valida por nombre y no solo por cantidad. Así se comprueba que los
        # dos artículos correctos fueron agregados, no cualquier par de artículos.
        for product_name in product_names:
            expect(
                self.page.locator(".inventory_item_name").filter(has_text=product_name)
            ).to_be_visible()

    def continue_to_checkout(self) -> None:
        """Selecciona Checkout para avanzar al formulario de compra."""
        self.page.locator('[data-test="checkout"]').click()
