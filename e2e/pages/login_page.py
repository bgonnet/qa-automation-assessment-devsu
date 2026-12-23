"""Page Object de la pantalla de autenticación de SauceDemo."""

from playwright.sync_api import Page


class LoginPage:
    """Agrupa los localizadores y acciones del formulario de inicio de sesión."""

    def __init__(self, page: Page):
        """Recibe la página Playwright que administra el test principal."""
        self.page = page

        # Se prefieren los atributos data-test porque describen el propósito
        # del control y son menos frágiles que selectores por posición o CSS visual.
        self.username = page.locator('[data-test="username"]')
        self.password = page.locator('[data-test="password"]')
        self.login_button = page.locator('[data-test="login-button"]')

    def open(self, base_url: str) -> None:
        """Abre la URL configurada y espera a que el DOM inicial esté disponible."""
        # La validación de que el formulario realmente apareció se hace en el test
        # mediante expect; aquí solamente se realiza la navegación.
        self.page.goto(base_url, wait_until="domcontentloaded")

    def login(self, username: str, password: str) -> None:
        """Completa las credenciales y envía el formulario de acceso."""
        # fill() reemplaza el valor del campo, por lo que no depende de su
        # contenido previo ni requiere limpiar el control manualmente.
        self.username.fill(username)
        self.password.fill(password)
        self.login_button.click()
