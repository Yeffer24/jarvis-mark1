from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import time
import threading

def reproducir_en_youtube(busqueda):
    """Abre Chrome, busca en YouTube y da clic al primer video automáticamente"""
    def _run():
        try:
            opciones = webdriver.ChromeOptions()
            opciones.add_argument("--start-maximized")
            opciones.add_experimental_option("excludeSwitches", ["enable-logging"])

            driver = webdriver.Chrome(
                service=Service(ChromeDriverManager().install()),
                options=opciones
            )

            # Abrir YouTube con la búsqueda
            url = f"https://www.youtube.com/results?search_query={busqueda.replace(' ', '+')}"
            driver.get(url)

            # Esperar que carguen los resultados y dar clic al primer video
            wait = WebDriverWait(driver, 10)
            primer_video = wait.until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "ytd-video-renderer #video-title"))
            )
            primer_video.click()
            print(f"[youtube] Reproduciendo: {busqueda}")

        except Exception as e:
            print(f"[youtube] Error: {e}")

    threading.Thread(target=_run, daemon=True).start()