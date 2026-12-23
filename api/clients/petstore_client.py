"""Cliente HTTP reutilizable para los endpoints de Swagger PetStore.

Este módulo concentra la configuración de conexión y las cuatro operaciones
REST utilizadas por el ejercicio. La prueba de negocio permanece en
``api/tests/test_pet_lifecycle.py``; aquí solo se construyen y envían las
solicitudes HTTP.
"""

import os

import requests


class PetStoreClient:
    """Encapsula una sesión HTTP para interactuar con PetStore."""

    def __init__(self) -> None:
        """Prepara la conexión con la URL, timeout y encabezados comunes."""
        # Se permite cambiar el endpoint sin tocar el código, por ejemplo para
        # apuntar a un entorno de pruebas distinto del PetStore público.
        self.base_url = os.getenv(
            "PETSTORE_BASE_URL", "https://petstore.swagger.io/v2"
        ).rstrip("/")

        # El timeout evita que una API sin respuesta deje el proceso esperando
        # indefinidamente. Se configura en segundos mediante variable de entorno.
        self.timeout = float(os.getenv("API_TIMEOUT", "30"))

        # Una única Session reutiliza conexiones TCP y mantiene los encabezados
        # comunes entre POST, GET y PUT durante el ciclo de vida de la mascota.
        self.session = requests.Session()
        self.session.headers.update({
            "Accept": "application/json",
            "Content-Type": "application/json",
        })

    def create_pet(self, payload: dict) -> requests.Response:
        """Crea una mascota con ``POST /pet`` y devuelve la respuesta original.

        La validación del código HTTP y del JSON se realiza en el test, no aquí.
        Así el cliente se limita al transporte y la prueba conserva el control
        de las reglas que determinan si el resultado es correcto.
        """
        return self.session.post(
            f"{self.base_url}/pet", json=payload, timeout=self.timeout
        )

    def get_pet(self, pet_id: int) -> requests.Response:
        """Consulta una mascota por ID con ``GET /pet/{id}``."""
        # El ID se incorpora a la ruta porque el endpoint de PetStore identifica
        # el recurso como un segmento de URL, no como un parámetro de consulta.
        return self.session.get(
            f"{self.base_url}/pet/{pet_id}", timeout=self.timeout
        )

    def update_pet(self, payload: dict) -> requests.Response:
        """Actualiza la representación de una mascota con ``PUT /pet``.

        El test construye el payload a partir del objeto recuperado por ID y
        cambia el nombre y el estado, conservando el resto de sus propiedades.
        """
        return self.session.put(
            f"{self.base_url}/pet", json=payload, timeout=self.timeout
        )

    def find_pets_by_status(self, status: str) -> requests.Response:
        """Busca mascotas con ``GET /pet/findByStatus?status=...``."""
        # requests codifica el diccionario como query string. Esto evita
        # concatenar manualmente parámetros y manejar caracteres especiales.
        return self.session.get(
            f"{self.base_url}/pet/findByStatus",
            params={"status": status},
            timeout=self.timeout,
        )

    def close(self) -> None:
        """Cierra la sesión HTTP y libera las conexiones que mantiene abiertas."""
        self.session.close()
