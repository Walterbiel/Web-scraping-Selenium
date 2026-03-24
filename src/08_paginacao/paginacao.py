# ==============================================================
# Módulo 08 — paginacao.py
# Objetivo: Demonstrar como navegar por múltiplas páginas
#           (paginação) durante o scraping, coletando dados
#           de todas as páginas automaticamente.
#
# O site books.toscrape.com tem 50 páginas de livros.
# Cada página tem 20 livros = 1000 livros no total.
# Vamos raspar as 3 primeiras páginas como exemplo.
#
# Execute: python src/08_paginacao/paginacao.py
# ==============================================================

import time
from typing import List, Dict
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException, TimeoutException
from webdriver_manager.chrome import ChromeDriverManager


def criar_driver():
    opcoes = Options()
    opcoes.add_argument("--window-size=1280,800")
    # Headless para rodar mais rápido neste exemplo
    opcoes.add_argument("--headless=new")
    opcoes.add_argument("--no-sandbox")
    servico = Service(ChromeDriverManager().install())
    return webdriver.Chrome(service=servico, options=opcoes)


def extrair_livros_da_pagina(driver: webdriver.Chrome) -> List[Dict]:
    """
    Extrai os dados de todos os livros da página atual.

    Retorna uma lista de dicionários, onde cada dict representa um livro:
    {
        "titulo": "...",
        "preco": "...",
        "avaliacao": "...",
        "disponibilidade": "..."
    }
    """
    livros = []

    # Pega todos os artigos de livros na página atual
    artigos = driver.find_elements(By.CSS_SELECTOR, "article.product_pod")

    for artigo in artigos:
        # Título do livro (está no atributo 'title', pois o texto é truncado)
        titulo = artigo.find_element(By.CSS_SELECTOR, "h3 a").get_attribute("title")

        # Preço (texto do elemento com classe price_color)
        preco = artigo.find_element(By.CLASS_NAME, "price_color").text

        # Avaliação em estrelas (vem como classe CSS: "One", "Two", "Three", etc.)
        # Precisamos converter para número
        classe_avaliacao = artigo.find_element(
            By.CSS_SELECTOR, "p.star-rating"
        ).get_attribute("class")

        # A classe é algo como "star-rating Three"
        # Dividimos e pegamos a última palavra
        palavras_classe = classe_avaliacao.split()
        palavra_estrelas = palavras_classe[-1] if len(palavras_classe) > 1 else "Zero"

        # Mapa de palavras para números
        mapa_estrelas = {
            "Zero": 0, "One": 1, "Two": 2,
            "Three": 3, "Four": 4, "Five": 5
        }
        estrelas = mapa_estrelas.get(palavra_estrelas, 0)

        # Disponibilidade (In stock / Out of stock)
        disponibilidade = artigo.find_element(
            By.CLASS_NAME, "availability"
        ).text.strip()

        livros.append({
            "titulo": titulo,
            "preco": preco,
            "avaliacao": estrelas,
            "disponibilidade": disponibilidade,
        })

    return livros


# ============================================================
# ESTRATÉGIA 1: Paginação clicando no botão "next"
# ============================================================
def raspar_com_botao_next(max_paginas: int = 3) -> List[Dict]:
    """
    Estratégia mais comum: clicar no botão "próxima página".

    Funciona para sites onde cada página tem um botão "next" ou "→".
    Continuamos até:
    - Atingir o número máximo de páginas desejadas
    - Ou não encontrar mais o botão "next" (última página)

    Parâmetros:
        max_paginas: quantas páginas raspar (padrão: 3)

    Retorna:
        Lista com todos os livros de todas as páginas
    """
    print("\n--- Estratégia 1: Clicando no botão 'next' ---")

    driver = criar_driver()
    todos_os_livros = []
    pagina_atual = 1

    try:
        # Acessa a primeira página
        driver.get("https://books.toscrape.com")
        espera = WebDriverWait(driver, 10)

        while pagina_atual <= max_paginas:
            # Aguarda os livros carregarem
            espera.until(
                EC.presence_of_all_elements_located(
                    (By.CSS_SELECTOR, "article.product_pod")
                )
            )

            print(f"  Raspando página {pagina_atual}... URL: {driver.current_url}")

            # Extrai os livros da página atual
            livros = extrair_livros_da_pagina(driver)
            todos_os_livros.extend(livros)  # extend: adiciona todos à lista principal

            print(f"  → {len(livros)} livros extraídos. Total acumulado: {len(todos_os_livros)}")

            # Verifica se existe o botão "next" para continuar
            try:
                botao_next = driver.find_element(By.CSS_SELECTOR, "li.next a")
                botao_next.click()  # Clica para ir para a próxima página
                pagina_atual += 1
                time.sleep(0.5)  # Pequena pausa entre páginas (boa prática!)
            except NoSuchElementException:
                # Não encontrou o botão next → chegamos na última página
                print("  → Botão 'next' não encontrado. Fim da paginação.")
                break

    finally:
        driver.quit()

    return todos_os_livros


# ============================================================
# ESTRATÉGIA 2: Construindo URL por número de página
# ============================================================
def raspar_por_url(max_paginas: int = 3) -> List[Dict]:
    """
    Estratégia alternativa: construir a URL de cada página diretamente.

    Funciona quando o site tem URLs previsíveis como:
    - /catalogue/page-1.html
    - /catalogue/page-2.html
    - etc.

    Vantagem: mais rápido e mais simples
    Desvantagem: depende de URLs previsíveis (nem sempre é o caso)

    Parâmetros:
        max_paginas: quantas páginas raspar

    Retorna:
        Lista com todos os livros de todas as páginas
    """
    print("\n--- Estratégia 2: Construindo URL por número de página ---")

    driver = criar_driver()
    todos_os_livros = []

    try:
        espera = WebDriverWait(driver, 10)
        url_base = "https://books.toscrape.com/catalogue/page-{}.html"

        for num_pagina in range(1, max_paginas + 1):
            # Constrói a URL da página
            url = url_base.format(num_pagina)
            print(f"  Acessando página {num_pagina}: {url}")

            driver.get(url)

            # Aguarda os livros carregarem
            espera.until(
                EC.presence_of_all_elements_located(
                    (By.CSS_SELECTOR, "article.product_pod")
                )
            )

            livros = extrair_livros_da_pagina(driver)
            todos_os_livros.extend(livros)

            print(f"  → {len(livros)} livros. Total: {len(todos_os_livros)}")

            # Pausa entre requisições (respeitando o servidor)
            time.sleep(0.3)

    finally:
        driver.quit()

    return todos_os_livros


def exibir_resumo(livros: List[Dict]):
    """Exibe um resumo dos livros coletados."""
    print(f"\n  Total de livros coletados: {len(livros)}")

    if livros:
        print("\n  Primeiros 5 livros:")
        for i, livro in enumerate(livros[:5], 1):
            print(f"  {i}. {livro['titulo'][:50]}...")
            print(f"     Preço: {livro['preco']} | Avaliação: {'★' * livro['avaliacao']} | {livro['disponibilidade']}")


def main():
    print("=" * 60)
    print("MÓDULO 08 — Paginação")
    print("=" * 60)

    # Estratégia 1: Clicando no botão next
    livros_estrategia1 = raspar_com_botao_next(max_paginas=3)
    exibir_resumo(livros_estrategia1)

    print("\n" + "-" * 40)

    # Estratégia 2: Construindo URLs
    livros_estrategia2 = raspar_por_url(max_paginas=3)
    exibir_resumo(livros_estrategia2)

    print("\n[✓] Módulo de paginação concluído!")


if __name__ == "__main__":
    main()
