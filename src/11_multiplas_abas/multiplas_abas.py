# ==============================================================
# Módulo 11 — multiplas_abas.py
# Objetivo: Demonstrar como abrir, gerenciar e trocar entre
#           múltiplas abas (tabs) e janelas do navegador.
#
# Cada aba/janela tem um "window handle" (identificador único).
# O Selenium usa esses handles para saber qual aba controlar.
#
# Execute: python src/11_multiplas_abas/multiplas_abas.py
# ==============================================================

import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager


def criar_driver():
    opcoes = Options()
    opcoes.add_argument("--window-size=1280,800")
    servico = Service(ChromeDriverManager().install())
    return webdriver.Chrome(service=servico, options=opcoes)


def demonstrar_multiplas_abas():
    """
    Demonstra o gerenciamento de múltiplas abas/janelas.

    Conceitos principais:
    - driver.window_handles       → lista de todos os handles abertos
    - driver.current_window_handle → handle da aba/janela atual
    - driver.switch_to.window(handle) → troca para outra aba/janela
    - driver.switch_to.new_window('tab') → abre nova aba
    - driver.switch_to.new_window('window') → abre nova janela
    - driver.close()              → fecha a aba atual (NÃO o driver!)
    - driver.quit()               → fecha o navegador inteiro
    """
    print("\n--- MÚLTIPLAS ABAS ---")
    driver = criar_driver()

    try:
        # Abre a primeira página
        driver.get("https://books.toscrape.com")
        espera = WebDriverWait(driver, 10)
        espera.until(EC.presence_of_element_located((By.CLASS_NAME, "product_pod")))

        # Salva o handle da aba original (primeira aba)
        aba_original = driver.current_window_handle
        print(f"  Aba original: {aba_original}")
        print(f"  Total de abas abertas: {len(driver.window_handles)}")

        # ============================================================
        # ABRIR NOVA ABA — Método 1: JavaScript
        # ============================================================
        print("\n  Método 1: Abrindo nova aba via JavaScript")

        # window.open() abre uma nova aba no navegador
        driver.execute_script("window.open('https://www.python.org', '_blank');")

        # Aguarda a nova aba abrir
        espera.until(EC.number_of_windows_to_be(2))
        print(f"  Total de abas agora: {len(driver.window_handles)}")

        # window_handles é uma lista de todos os handles
        # O novo handle é o que está no final da lista
        handles = driver.window_handles
        aba_nova = handles[-1]  # última aba aberta

        # Troca o foco para a nova aba
        driver.switch_to.window(aba_nova)
        print(f"  Trocou para nova aba: {driver.current_window_handle}")
        print(f"  URL da nova aba: {driver.current_url}")
        print(f"  Título: {driver.title}")

        # Volta para a aba original
        driver.switch_to.window(aba_original)
        print(f"\n  Voltou para aba original: {driver.current_url}")

        # ============================================================
        # ABRIR NOVA ABA — Método 2: Selenium nativo (v4+)
        # ============================================================
        print("\n  Método 2: Abrindo nova aba via Selenium 4")

        # switch_to.new_window('tab') abre nova aba vazia e já troca para ela
        driver.switch_to.new_window("tab")
        print(f"  Nova aba aberta. Total: {len(driver.window_handles)}")

        # Navega para uma URL na nova aba
        driver.get("https://docs.python.org/3/")
        print(f"  URL da nova aba: {driver.current_url}")

        # ============================================================
        # ITERAR SOBRE TODAS AS ABAS
        # ============================================================
        print("\n  Iterando sobre todas as abas:")
        for i, handle in enumerate(driver.window_handles):
            driver.switch_to.window(handle)
            print(f"  Aba {i+1}: {driver.title[:50]} — {driver.current_url[:60]}")

        # ============================================================
        # FECHAR UMA ABA ESPECÍFICA
        # ============================================================
        print("\n  Fechando abas extras...")

        # Fecha as abas extras, mantendo apenas a original
        for handle in driver.window_handles[:]:
            if handle != aba_original:
                driver.switch_to.window(handle)
                driver.close()  # fecha a aba atual (não o navegador!)
                print(f"  Aba {handle[:20]}... fechada")

        # Volta para a aba original após fechar as outras
        driver.switch_to.window(aba_original)
        print(f"\n  Aba final: {driver.current_url}")
        print(f"  Total de abas restantes: {len(driver.window_handles)}")

        print("\n  [✓] Múltiplas abas demonstradas!")

    finally:
        driver.quit()


def scraping_com_multiplas_abas():
    """
    Exemplo prático: abrir página de cada livro em uma nova aba,
    extrair dados detalhados e fechar a aba.

    Padrão útil quando:
    - Você quer manter a página de listagem aberta
    - E abrir cada item em nova aba para extrair detalhes
    """
    print("\n--- SCRAPING COM MÚLTIPLAS ABAS ---")
    driver = criar_driver(  )

    try:
        driver.get("https://books.toscrape.com")
        espera = WebDriverWait(driver, 10)

        # Pega os primeiros 3 livros para demonstrar
        livros = espera.until(
            EC.presence_of_all_elements_located(
                (By.CSS_SELECTOR, "article.product_pod h3 a")
            )
        )[:3]

        aba_listagem = driver.current_window_handle
        dados_livros = []

        for livro_link in livros:
            href = livro_link.get_attribute("href")

            # Abre o link do livro em nova aba
            driver.execute_script(f"window.open('{href}', '_blank');")

            # Espera a nova aba abrir e troca para ela
            espera.until(EC.number_of_windows_to_be(len(driver.window_handles)))
            nova_aba = [h for h in driver.window_handles if h != aba_listagem][-1]
            driver.switch_to.window(nova_aba)

            # Aguarda a página do livro carregar
            espera.until(EC.presence_of_element_located((By.CLASS_NAME, "product_main")))

            # Extrai dados da página de detalhes
            try:
                titulo = driver.find_element(By.CSS_SELECTOR, "div.product_main h1").text
                preco = driver.find_element(By.CSS_SELECTOR, "p.price_color").text
                estoque = driver.find_element(By.CSS_SELECTOR, "p.availability").text.strip()
                descricao = driver.find_elements(By.CSS_SELECTOR, "#product_description ~ p")
                desc_texto = descricao[0].text[:100] if descricao else "Sem descrição"

                dados_livros.append({
                    "titulo": titulo,
                    "preco": preco,
                    "estoque": estoque,
                    "descricao": desc_texto + "...",
                })
                print(f"  [✓] Extraído: {titulo[:40]}...")

            except Exception as e:
                print(f"  [!] Erro ao extrair: {e}")

            # Fecha a aba atual e volta para a listagem
            driver.close()
            driver.switch_to.window(aba_listagem)

        # Exibe os dados coletados
        print("\n  Dados dos livros extraídos:")
        for livro in dados_livros:
            print(f"\n  Título: {livro['titulo']}")
            print(f"  Preço:  {livro['preco']}")
            print(f"  Estoque: {livro['estoque']}")

    finally:
        driver.quit()


def main():
    print("=" * 60)
    print("MÓDULO 11 — Múltiplas Abas e Janelas")
    print("=" * 60)

    demonstrar_multiplas_abas()
    scraping_com_multiplas_abas()

    print("\n[✓] Módulo de múltiplas abas concluído!")


if __name__ == "__main__":
    main()
