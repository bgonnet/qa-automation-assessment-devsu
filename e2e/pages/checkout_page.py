"""Page Object de las pantallas de checkout de SauceDemo."""

from playwright.sync_api import Page, expect


class CheckoutPage:
    """Agrupa la captura de datos, revisión y confirmación de la compra."""

    def __init__(self, page: Page):
        """Conserva la página Playwright durante las etapas de checkout."""
        self.page = page

    def fill_customer_information(
        self, first_name: str, last_name: str, postal_code: str
    ) -> None:
        """Completa los datos solicitados al comprador.

        Los valores se reciben como argumentos para separar los datos de prueba
        de las acciones de interfaz y permitir reutilizar el Page Object.
        """
        # Cada data-test identifica un campo del formulario de información de envío.
        self.page.locator('[data-test="firstName"]').fill(first_name)
        self.page.locator('[data-test="lastName"]').fill(last_name)
        self.page.locator('[data-test="postalCode"]').fill(postal_code)

    def continue_to_overview(self) -> None:
        """Envía el formulario y avanza al resumen de la orden."""
        self.page.locator('[data-test="continue"]').click()

    def assert_order_overview(self) -> None:
        """Verifica que el resumen esté cargado y conserve los dos artículos."""
        # El título confirma la transición al paso Overview; el conteo confirma
        # que los productos del carrito siguen presentes antes de finalizar.
        expect(self.page.locator(".title")).to_have_text("Checkout: Overview")
        expect(self.page.locator(".cart_item")).to_have_count(2)

    def finish_order(self) -> None:
        """Valida el resumen antes de presionar Finish y enviar la orden."""
        # Se repite la validación inmediatamente antes de la acción irreversible
        # del flujo para no finalizar si el resumen dejó de cumplir el escenario.
        self.assert_order_overview()
        self.page.locator('[data-test="finish"]').click()

    def assert_order_confirmation(self) -> None:
        """Comprueba el mensaje final y la notificación de despacho."""
        # La cabecera confirma la compra y el texto secundario comprueba que
        # SauceDemo presentó también el mensaje de preparación/despacho.
        expect(self.page.locator(".complete-header")).to_have_text(
            "Thank you for your order!"
        )
        expect(self.page.locator(".complete-text")).to_contain_text("dispatched")
