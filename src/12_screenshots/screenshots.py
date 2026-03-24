# ==============================================================
# Módulo 12 — screenshots.py
# Objetivo: Demonstrar como tirar screenshots da página inteira,
#           de elementos específicos e como usar screenshots
#           para debug durante o scraping.
# Execute: python src/12_screenshots/screenshots.py
# ==============================================================

import os
from datetime import datetime
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager


# Diretório onde as screenshots serão salvas
DIRETORIO_SCREENSHOTS = Path("data/screenshots")


def criar_driver(headless: bool = True):
    opcoes = Options()
    opcoes.add_argument("--window-size=1280,800")
    if headless:
        opcoes.add_argument("--headless=new")
        opcoes.add_argument("--no-sandbox")
    servico = Service(ChromeDriverManager().install())
    return webdriver.Chrome(service=servico, options=opcoes)


def garantir_diretorio():
    """Garante que o diretório de screenshots existe."""
    DIRETORIO_SCREENSHOTS.mkdir(parents=True, exist_ok=True)


def gerar_nome_arquivo(prefixo: str = "screenshot") -> str:
    """
    Gera um nome de arquivo único com timestamp.

    Parâmetros:
        prefixo: texto inicial do nome do arquivo

    Retorna:
        Nome completo do arquivo, ex: screenshot_20240324_143052.png
    """
    # Formata a data/hora atual como string
    # %Y = ano 4 dígitos, %m = mês, %d = dia, %H = hora, %M = minuto, %S = segundo
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"{prefixo}_{timestamp}.png"


def demonstrar_screenshot_pagina():
    """
    Captura screenshot da janela visível do navegador.
    Esta é a forma mais simples de screenshot.
    """
    print("\n--- [1] SCREENSHOT DA PÁGINA ---")
    garantir_diretorio()

    driver = criar_driver(headless=True)

    try:
        driver.get("https://books.toscrape.com")
        espera = WebDriverWait(driver, 10)
        espera.until(EC.presence_of_element_located((By.CLASS_NAME, "product_pod")))

        # Método 1: save_screenshot() — salva direto em arquivo
        nome_arquivo = gerar_nome_arquivo("pagina_completa")
        caminho_completo = DIRETORIO_SCREENSHOTS / nome_arquivo

        # Tira o screenshot e salva no caminho especificado
        driver.save_screenshot(str(caminho_completo))
        print(f"  [✓] Screenshot salvo em: {caminho_completo}")

        # Verifica o tamanho do arquivo
        tamanho = os.path.getsize(caminho_completo)
        print(f"  Tamanho do arquivo: {tamanho / 1024:.1f} KB")

        # Método 2: get_screenshot_as_png() — retorna bytes (útil para processar)
        # bytes_png = driver.get_screenshot_as_png()
        # with open("outro_screenshot.png", "wb") as f:
        #     f.write(bytes_png)

        # Método 3: get_screenshot_as_base64() — retorna string base64
        # Útil para enviar screenshot via API ou embutir em HTML
        # base64_str = driver.get_screenshot_as_base64()

    finally:
        driver.quit()


def demonstrar_screenshot_elemento():
    """
    Captura screenshot de um elemento específico da página.
    Útil para verificar visualmente se o elemento correto foi localizado.
    """
    print("\n--- [2] SCREENSHOT DE ELEMENTO ESPECÍFICO ---")
    garantir_diretorio()

    driver = criar_driver(headless=True)

    try:
        driver.get("https://books.toscrape.com")
        espera = WebDriverWait(driver, 10)

        # Aguarda os livros aparecerem
        livros = espera.until(
            EC.presence_of_all_elements_located((By.CSS_SELECTOR, "article.product_pod"))
        )

        # Tira screenshot apenas do primeiro livro
        primeiro_livro = livros[0]

        # screenshot_as_png() no ELEMENTO (não no driver) captura só o elemento
        nome_arquivo = gerar_nome_arquivo("elemento_livro")
        caminho = DIRETORIO_SCREENSHOTS / nome_arquivo

        # Este método captura apenas a área do elemento
        primeiro_livro.screenshot(str(caminho))
        print(f"  [✓] Screenshot do elemento salvo em: {caminho}")

        # Tira screenshot do cabeçalho da página
        header = driver.find_element(By.TAG_NAME, "header")
        nome_header = gerar_nome_arquivo("header")
        header.screenshot(str(DIRETORIO_SCREENSHOTS / nome_header))
        print(f"  [✓] Screenshot do header salvo")

    finally:
        driver.quit()


def demonstrar_screenshot_pagina_inteira():
    """
    Captura a página INTEIRA (incluindo parte fora da área visível).
    Requer expandir o tamanho da janela para a altura total da página.
    """
    print("\n--- [3] SCREENSHOT DA PÁGINA INTEIRA ---")
    garantir_diretorio()

    # Para capturar a página inteira, usamos headless com dimensão grande
    driver = criar_driver(headless=True)

    try:
        driver.get("https://books.toscrape.com")
        espera = WebDriverWait(driver, 10)
        espera.until(EC.presence_of_element_located((By.CLASS_NAME, "product_pod")))

        # Obtém a altura total do documento (incluindo parte "abaixo do dobra")
        altura_total = driver.execute_script("return document.body.scrollHeight")
        largura_total = driver.execute_script("return document.body.scrollWidth")

        print(f"  Dimensões da página: {largura_total}x{altura_total}px")

        # Redimensiona a janela para caber toda a página
        driver.set_window_size(largura_total, altura_total)

        # Aguarda um momento para a janela redimensionar
        import time; time.sleep(0.5)

        # Tira o screenshot da página inteira
        nome_arquivo = gerar_nome_arquivo("pagina_inteira")
        caminho = DIRETORIO_SCREENSHOTS / nome_arquivo
        driver.save_screenshot(str(caminho))

        tamanho = os.path.getsize(caminho)
        print(f"  [✓] Screenshot completo: {caminho}")
        print(f"  Tamanho: {tamanho / 1024:.1f} KB")

    finally:
        driver.quit()


def screenshot_para_debug(driver: webdriver.Chrome, nome: str = "debug"):
    """
    Função utilitária para tirar screenshots durante o desenvolvimento.
    Útil para entender o que está acontecendo quando o scraping falha.

    Parâmetros:
        driver: instância ativa do WebDriver
        nome: prefixo descritivo para o arquivo

    Uso:
        screenshot_para_debug(driver, "antes_do_clique")
        elemento.click()
        screenshot_para_debug(driver, "depois_do_clique")
    """
    garantir_diretorio()
    caminho = DIRETORIO_SCREENSHOTS / gerar_nome_arquivo(f"debug_{nome}")
    driver.save_screenshot(str(caminho))
    print(f"  [DEBUG] Screenshot: {caminho}")
    return caminho


def demonstrar_debug_com_screenshots():
    """
    Exemplo prático de como usar screenshots para debug:
    tirar screenshot antes e depois de cada ação importante.
    """
    print("\n--- [4] SCREENSHOTS PARA DEBUG ---")
    garantir_diretorio()

    driver = criar_driver(headless=True)

    try:
        # Screenshot antes de navegar
        driver.get("https://books.toscrape.com")
        espera = WebDriverWait(driver, 10)
        espera.until(EC.presence_of_element_located((By.CLASS_NAME, "product_pod")))

        screenshot_para_debug(driver, "01_pagina_inicial")

        # Screenshot após clicar em uma categoria
        cat = espera.until(EC.element_to_be_clickable((By.PARTIAL_LINK_TEXT, "Mystery")))
        cat.click()
        espera.until(EC.url_contains("mystery"))

        screenshot_para_debug(driver, "02_categoria_mystery")
        print(f"  [✓] Debug screenshots criados em {DIRETORIO_SCREENSHOTS}/")

    finally:
        driver.quit()


def main():
    print("=" * 60)
    print("MÓDULO 12 — Screenshots")
    print("=" * 60)

    demonstrar_screenshot_pagina()
    demonstrar_screenshot_elemento()
    demonstrar_screenshot_pagina_inteira()
    demonstrar_debug_com_screenshots()

    # Lista todos os screenshots criados
    print("\n  Screenshots criados:")
    for arquivo in sorted(DIRETORIO_SCREENSHOTS.glob("*.png")):
        tamanho = arquivo.stat().st_size / 1024
        print(f"    - {arquivo.name} ({tamanho:.1f} KB)")

    print("\n[✓] Módulo de screenshots concluído!")


if __name__ == "__main__":
    main()
