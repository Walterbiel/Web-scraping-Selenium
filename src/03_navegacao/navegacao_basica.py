# ==============================================================
# Módulo 03 — navegacao_basica.py
# Objetivo: Demonstrar os comandos de navegação do Selenium:
#           avançar, voltar, recarregar, rolar a página e
#           obter informações sobre a página atual.
# Execute: python src/03_navegacao/navegacao_basica.py
# ==============================================================

import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager


def criar_driver() -> webdriver.Chrome:
    """Cria driver com configurações básicas para os exemplos."""
    opcoes = Options()
    opcoes.add_argument("--window-size=1280,800")
    servico = Service(ChromeDriverManager().install())
    return webdriver.Chrome(service=servico, options=opcoes)


def demonstrar_navegacao():
    """
    Demonstra os principais comandos de navegação do Selenium.
    """
    print("=" * 60)
    print("MÓDULO 03 — Navegação Básica")
    print("=" * 60)

    driver = criar_driver()

    try:
        # ============================================================
        # 1. ACESSAR UMA URL
        # ============================================================
        print("\n--- [1] Acessando primeira página ---")

        # driver.get(url) é o comando mais básico: navega para a URL
        # É equivalente a digitar a URL na barra de endereços
        driver.get("https://books.toscrape.com")
        print(f"URL atual: {driver.current_url}")
        print(f"Título:    {driver.title}")
        time.sleep(1)  # Pequena pausa para visualizar (não use em produção!)

        # ============================================================
        # 2. NAVEGAR PARA OUTRA PÁGINA
        # ============================================================
        print("\n--- [2] Navegando para segunda página ---")

        # Vamos para a segunda página da listagem de livros
        driver.get("https://books.toscrape.com/catalogue/page-2.html")
        print(f"URL atual: {driver.current_url}")
        time.sleep(1)

        # ============================================================
        # 3. VOLTAR (como o botão "←" do navegador)
        # ============================================================
        print("\n--- [3] Voltando para a página anterior ---")

        # driver.back() simula o clique no botão "Voltar" do navegador
        # Navega para a URL anterior no histórico do navegador
        driver.back()
        print(f"URL após voltar: {driver.current_url}")
        time.sleep(1)

        # ============================================================
        # 4. AVANÇAR (como o botão "→" do navegador)
        # ============================================================
        print("\n--- [4] Avançando para a próxima página ---")

        # driver.forward() simula o clique no botão "Avançar"
        # Só funciona se você voltou antes (tem histórico para avançar)
        driver.forward()
        print(f"URL após avançar: {driver.current_url}")
        time.sleep(1)

        # ============================================================
        # 5. RECARREGAR A PÁGINA
        # ============================================================
        print("\n--- [5] Recarregando a página ---")

        # driver.refresh() recarrega a página atual
        # Equivalente ao F5 ou Ctrl+R no navegador
        driver.refresh()
        print(f"Página recarregada: {driver.current_url}")
        time.sleep(1)

        # ============================================================
        # 6. OBTER INFORMAÇÕES DA PÁGINA
        # ============================================================
        print("\n--- [6] Informações da página atual ---")

        # Volta para a página inicial para os exemplos seguintes
        driver.get("https://books.toscrape.com")

        print(f"Título da página:  {driver.title}")
        print(f"URL atual:         {driver.current_url}")

        # Obtém o HTML completo da página
        # Útil para debug ou para passar para o BeautifulSoup
        tamanho_html = len(driver.page_source)
        print(f"Tamanho do HTML:   {tamanho_html} caracteres")

        # ============================================================
        # 7. ROLAR A PÁGINA (scroll)
        # ============================================================
        print("\n--- [7] Rolando a página ---")

        # execute_script() executa código JavaScript diretamente no navegador
        # window.scrollTo(x, y) rola a página para a posição (x, y) em pixels
        driver.execute_script("window.scrollTo(0, 500);")
        print("Rolou 500px para baixo")
        time.sleep(0.5)

        # Rolar até o final da página
        # document.body.scrollHeight é a altura total da página
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        print("Rolou até o final da página")
        time.sleep(0.5)

        # Rolar de volta para o topo
        driver.execute_script("window.scrollTo(0, 0);")
        print("Voltou para o topo")
        time.sleep(0.5)

        # ============================================================
        # 8. MAXIMIZAR E REDIMENSIONAR JANELA
        # ============================================================
        print("\n--- [8] Manipulando a janela ---")

        # Maximiza o navegador
        driver.maximize_window()
        print("Janela maximizada")
        time.sleep(0.5)

        # Define um tamanho específico para a janela
        driver.set_window_size(1280, 720)
        print("Janela redimensionada para 1280x720")

        # Obtém o tamanho atual da janela
        tamanho = driver.get_window_size()
        print(f"Tamanho atual: {tamanho['width']}x{tamanho['height']}")

        print("\n[✓] Demonstração de navegação concluída!")

    finally:
        driver.quit()


if __name__ == "__main__":
    demonstrar_navegacao()
