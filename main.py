import os
import requests
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

# Configura Selenium para usar ChromeDriver
opciones_chrome = webdriver.ChromeOptions()
driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=opciones_chrome)

# Abre la página de Yupoo
url = input("Pega la URL de la categoría de Yupoo: ").strip()
driver.get(url)

# Espera explícita para asegurar que la página inicial cargue completamente
espera = WebDriverWait(driver, 10)

def procesar_album(enlace_album):
    nombre_album = None

    try:
        # Obtiene el nombre del álbum y la URL
        nombre_album = enlace_album.get_attribute('title').replace("\\", ".").replace("/", ".")
        url_album = enlace_album.get_attribute('href')

        # Crea una carpeta con el nombre del álbum
        ruta_carpeta = 'Descargas_Yupoo/' + nombre_album
        os.makedirs(ruta_carpeta, exist_ok=True)

        # Navega a la página del álbum
        driver.get(url_album)

        # Espera a que carguen las imágenes del álbum
        espera.until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, 'div.image__imagewrap img')))

        # Hace scroll hasta abajo para cargar todas las imágenes
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")

        # Encuentra todas las imágenes dentro del álbum
        imagenes = espera.until(
            EC.presence_of_all_elements_located((By.CSS_SELECTOR, 'div.image__imagewrap img'))
        )

        for indice, imagen in enumerate(imagenes):
            try:
                # Obtiene la URL de la imagen
                url_imagen = imagen.get_attribute('src')
                url_imagen = 'https:' + url_imagen if url_imagen.startswith('//') else url_imagen

                # Cambia small por medium para intentar descargar mejor calidad
                url_imagen = url_imagen.replace('small', 'medium')

                print(f'URL de la imagen {indice + 1} del álbum "{nombre_album}": {url_imagen}')

                nombre_imagen = f'{ruta_carpeta}/image_{indice + 1}.jpg'

                # Descarga la imagen y la guarda en la carpeta del álbum
                respuesta = requests.get(url_imagen, headers={'Referer': url_album})

                if respuesta.status_code == 200:
                    with open(nombre_imagen, 'wb') as archivo:
                        archivo.write(respuesta.content)

                    print(f'Imagen {indice + 1} del álbum "{nombre_album}" descargada correctamente.')
                else:
                    print(
                        f'Error al descargar la imagen {indice + 1} del álbum "{nombre_album}". '
                        f'Código de estado: {respuesta.status_code}'
                    )

            except Exception as error_imagen:
                print(f'Error al procesar la imagen {indice + 1} del álbum "{nombre_album}": {error_imagen}')

        # Vuelve a la página inicial y espera que se carguen los álbumes
        driver.get(url)
        espera.until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, 'a.album__main')))

    except Exception as error:
        print(f'Error al procesar el álbum "{nombre_album}": {error}')


# Encuentra todos los enlaces de álbumes
def obtener_enlaces_albumes():
    try:
        enlaces_albumes = espera.until(
            EC.presence_of_all_elements_located((By.CSS_SELECTOR, 'a.album__main'))
        )
        return enlaces_albumes

    except Exception as error:
        print(f'Error al encontrar enlaces de álbumes: {error}')
        return []


# Procesa los álbumes
albumes_procesados = set()

try:
    while True:
        enlaces_albumes = obtener_enlaces_albumes()

        if not enlaces_albumes:
            break

        for enlace_album in enlaces_albumes:
            try:
                href_album = enlace_album.get_attribute('href')

                if href_album not in albumes_procesados:
                    procesar_album(enlace_album)
                    albumes_procesados.add(href_album)

            except Exception as error:
                print(f'Error al procesar el álbum: {error}')

        # Espera y recarga la lista de álbumes
        driver.refresh()
        espera.until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, 'a.album__main')))

finally:
    # Cierra el navegador
    driver.quit()

print('Todas las imágenes han sido descargadas correctamente.')