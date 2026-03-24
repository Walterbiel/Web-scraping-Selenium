# ==============================================================
# Módulo 09 — javascript_scraping.py
# Objetivo: Demonstrar como lidar com conteúdo carregado
#           dinamicamente via JavaScript (AJAX, lazy loading,
#           infinite scroll) e como executar JS no navegador.
#
# PROBLEMA: Muitos sites modernos carregam dados dinamicamente
# após a página inicial. Ferramentas como requests+BeautifulSoup
# não conseguem esse conteúdo — só o Selenium consegue!
#
# Execute: python src/09_conteudo_dinamico/javascript_scraping.py
# ==============================================================

import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager


def criar_driver(headless: bool = False):
    opcoes = Options()
    opcoes.add_argument("--window-size=1280,900")
    if headless:
        opcoes.add_argument("--headless=new")
        opcoes.add_argument("--no-sandbox")
    servico = Service(ChromeDriverManager().install())
    return webdriver.Chrome(service=servico, options=opcoes)


# ============================================================
# 1. EXECUTAR JAVASCRIPT DIRETAMENTE
# ============================================================
def demonstrar_execute_script():
    """
    driver.execute_script() — executa código JavaScript no contexto
    do navegador atual.

    Usos comuns:
    - Rolar a página
    - Clicar em elementos problemáticos
    - Obter valores do DOM que o Selenium não acessa facilmente
    - Aguardar eventos personalizados
    - Modificar elementos na página
    """
    print("\n--- [1] EXECUTAR JAVASCRIPT ---")
    driver = criar_driver()

    try:
        driver.get("https://books.toscrape.com")
        espera = WebDriverWait(driver, 10)
        espera.until(EC.presence_of_element_located((By.CLASS_NAME, "product_pod")))

        # --- Retornar valor do JavaScript ---
        # O script pode retornar qualquer valor para o Python via "return"
        titulo_js = driver.execute_script("return document.title;")
        print(f"  Título via JS: {titulo_js}")

        # Retorna a URL atual
        url_js = driver.execute_script("return window.location.href;")
        print(f"  URL via JS:    {url_js}")

        # Conta elementos via JS (às vezes mais rápido que find_elements)
        qtd_livros = driver.execute_script(
            "return document.querySelectorAll('article.product_pod').length;"
        )
        print(f"  Livros via JS: {qtd_livros}")

        # --- Rolar a página ---
        # window.scrollTo(x, y): rola para uma posição absoluta
        driver.execute_script("window.scrollTo(0, 500);")
        print("  Rolou 500px para baixo")
        time.sleep(0.3)

        # Rola até um elemento específico ficar visível
        elemento = driver.find_element(By.CSS_SELECTOR, "li.next a")
        driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth'});", elemento)
        print("  Rolou até o botão 'next'")
        time.sleep(0.3)

        # --- Modificar estilo de um elemento (útil para debug) ---
        # Destaca um elemento visualmente para verificar se é o correto
        driver.execute_script(
            "arguments[0].style.border = '3px solid red';", elemento
        )
        print("  Destaque vermelho aplicado ao botão 'next' (debug visual)")
        time.sleep(0.5)

        # --- Passar múltiplos argumentos ---
        # arguments[0], arguments[1], etc. recebem os parâmetros
        resultado = driver.execute_script(
            "return arguments[0] + arguments[1];", "Hello, ", "World!"
        )
        print(f"  JS com múltiplos argumentos: {resultado}")

        print("  [✓] execute_script demonstrado!")

    finally:
        driver.quit()


# ============================================================
# 2. INFINITE SCROLL (carregamento ao rolar)
# ============================================================
def demonstrar_infinite_scroll():
    """
    Infinite Scroll: muitos sites carregam mais conteúdo conforme
    o usuário rola a página (Instagram, Twitter/X, LinkedIn, etc.)

    Estratégia:
    1. Rola até o final da página
    2. Aguarda novo conteúdo carregar
    3. Verifica se a altura da página aumentou (= novo conteúdo)
    4. Repete até não haver mais conteúdo ou atingir o limite

    NOTA: books.toscrape.com não tem infinite scroll, mas o padrão
    abaixo funciona em sites que usam essa técnica.
    """
    print("\n--- [2] INFINITE SCROLL (demonstração do padrão) ---")
    driver = criar_driver()

    try:
        # Usamos um site com scroll infinito como exemplo
        # Para fins didáticos, demonstramos a técnica
        driver.get("https://books.toscrape.com")
        espera = WebDriverWait(driver, 10)
        espera.until(EC.presence_of_element_located((By.CLASS_NAME, "product_pod")))

        print("  Demonstração do padrão de infinite scroll:")
        print("  (Este site usa paginação, mas o código funciona para infinite scroll)")

        # Obtém a altura atual do documento
        altura_anterior = driver.execute_script("return document.body.scrollHeight")
        print(f"  Altura inicial da página: {altura_anterior}px")

        max_tentativas = 3
        tentativas = 0

        while tentativas < max_tentativas:
            # Rola até o final da página
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            print(f"  Rolando... tentativa {tentativas + 1}")

            # Aguarda um momento para o conteúdo carregar
            time.sleep(1.5)

            # Obtém a nova altura após rolar
            altura_nova = driver.execute_script("return document.body.scrollHeight")

            if altura_nova == altura_anterior:
                # Altura não mudou = não há mais conteúdo novo
                print("  → Sem novo conteúdo. Fim do scroll.")
                break
            else:
                # Altura aumentou = novo conteúdo foi carregado
                print(f"  → Nova altura: {altura_nova}px (+{altura_nova - altura_anterior}px)")
                altura_anterior = altura_nova
                tentativas += 1

        # Conta o total de itens após o scroll
        itens = driver.find_elements(By.CSS_SELECTOR, "article.product_pod")
        print(f"  Total de itens na página após scroll: {len(itens)}")

        print("  [✓] Padrão de infinite scroll demonstrado!")

    finally:
        driver.quit()


# ============================================================
# 3. AGUARDAR CARREGAMENTO DE AJAX
# ============================================================
def demonstrar_espera_ajax():
    """
    Aguardar requisições AJAX: conteúdo que carrega após interação
    do usuário (clique em botão, busca, filtro, etc.)

    Estratégia: usar WebDriverWait com condições específicas para
    aguardar que o novo conteúdo apareça no DOM.
    """
    print("\n--- [3] AGUARDAR CONTEÚDO AJAX ---")
    driver = criar_driver()

    try:
        driver.get("https://books.toscrape.com")
        espera = WebDriverWait(driver, 10)

        # Conta os livros na página inicial
        livros_inicial = espera.until(
            EC.presence_of_all_elements_located((By.CSS_SELECTOR, "article.product_pod"))
        )
        print(f"  Livros na página inicial: {len(livros_inicial)}")

        # Navega para uma categoria específica clicando no menu lateral
        # Isso é similar a filtrar resultados via AJAX em outros sites
        categoria = espera.until(
            EC.element_to_be_clickable((By.PARTIAL_LINK_TEXT, "Mystery"))
        )
        categoria.click()

        # Aguarda a URL mudar (indica que a navegação ocorreu)
        espera.until(EC.url_contains("mystery"))

        # Aguarda os novos livros carregarem
        livros_filtrados = espera.until(
            EC.presence_of_all_elements_located((By.CSS_SELECTOR, "article.product_pod"))
        )
        print(f"  Livros na categoria Mystery: {len(livros_filtrados)}")
        print(f"  URL atual: {driver.current_url}")

        # Obtém os títulos dos livros da categoria
        print("\n  Livros de Mystery encontrados:")
        for livro in livros_filtrados[:5]:
            titulo = livro.find_element(By.CSS_SELECTOR, "h3 a").get_attribute("title")
            preco = livro.find_element(By.CLASS_NAME, "price_color").text
            print(f"    - {titulo[:50]}: {preco}")

        print("\n  [✓] Espera de AJAX demonstrada!")

    finally:
        driver.quit()


def main():
    print("=" * 60)
    print("MÓDULO 09 — Conteúdo Dinâmico e JavaScript")
    print("=" * 60)

    demonstrar_execute_script()
    demonstrar_infinite_scroll()
    demonstrar_espera_ajax()

    print("\n[✓] Módulo de conteúdo dinâmico concluído!")


if __name__ == "__main__":
    main()
