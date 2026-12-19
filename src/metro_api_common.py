import time
from os import getenv
from config import config
import gc


class MetroApiOnFireException(Exception):
    pass


class MetroApiHttpException(Exception):
    """The API answered with a status other than 200.

    The connection works, so retrying straight away or resetting wifi won't help.
    Callers skip the data for this cycle; the next refresh asks again.
    """

    def __init__(self, status_code):
        super().__init__(f"Server error: {status_code}")
        self.status_code = status_code


class MetroApiUtils:
    @staticmethod
    def maybe_retry(attempt, max_retries, error_msg):
        refresh_interval = config["refresh_interval"] * (attempt + 1)
        print(f"Attempt {attempt + 1}/{max_retries + 1} failed: {error_msg}")
        if attempt < max_retries:
            print(f"Reattempting in {refresh_interval} seconds...")
            time.sleep(refresh_interval)
        else:
            print("Max retries reached.")
            raise MetroApiOnFireException()

    @staticmethod
    def query_api(wifi, api_url):
        api_key = getenv("wmata_api_key")
        gc.collect()
        try:
            with wifi.get(
                api_url, headers={"api_key": api_key}, timeout=10
            ) as response:
                status_code = response.status_code
                if status_code == 200:
                    return response.json()
        except MemoryError:
            raise
        except Exception as e:
            raise Exception(f"Network/Wifi error: {e}")
        # Raised outside the try so it isn't reported as a network error.
        raise MetroApiHttpException(status_code)
