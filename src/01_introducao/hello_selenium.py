# ==============================================================
# Módulo 01 — hello_selenium.py
# Objetivo: Primeiro contato com o Selenium.
#           Abre um navegador, acessa uma página e extrai o título.
# Execute: python src/01_introducao/hello_selenium.py
# ==============================================================

# --- Importações principais ---

# webdriver: é o "controle remoto" do navegador
from selenium import webdriver

# Chrome: classe que representa o navegador Google Chrome
from selenium.webdriver.chrome.webdriver import WebDriver

# ChromeDriverManager: baixa automaticamente a versão correta do ChromeDriver
# Ele verifica qual versão do Chrome está instalada e baixa o driver compatível
from webdriver_manager.chrome import ChromeDriverManager

# Service: configura como o ChromeDriver será iniciado
from selenium.webdriver.chrome.service import Service

# Options: permite configurar opções do navegador (headless, tamanho, etc.)
from selenium.webdriver.chrome.options import Options


def criar_driver(headless: bool = False) -> WebDriver:
    """
    Cria e retorna uma instância do WebDriver (navegador controlado pelo Selenium).

    Parâmetros:
        headless (bool): Se True, o navegador roda sem interface gráfica.
                         Útil em servidores ou automações silenciosas.
                         Se False, você verá o navegador abrindo na tela.

    Retorna:
        WebDriver: instância do Chrome pronta para uso.
    """

    # Criamos um objeto de opções para personalizar o navegador
    opcoes = Options()

    if headless:
        # Modo headless: o navegador roda "invisível", sem janela
        # Útil para produção, CI/CD ou quando não precisa ver o navegador
        opcoes.add_argument("--headless=new")  # nova sintaxe do Chrome headless

    # Evita erros em alguns ambientes (especialmente Docker/Linux)
    opcoes.add_argument("--no-sandbox")

    # Desativa o uso de memória compartilhada (evita crashes em containers)
    opcoes.add_argument("--disable-dev-shm-usage")

    # Define o tamanho da janela do navegador
    opcoes.add_argument("--window-size=1920,1080")

    # ChromeDriverManager().install() retorna o caminho do ChromeDriver instalado
    # Service recebe esse caminho e sabe como iniciar o driver
    servico = Service(ChromeDriverManager().install())

    # Criamos o driver do Chrome passando o serviço e as opções configuradas
    driver = webdriver.Chrome(service=servico, options=opcoes)

    return driver


def primeiro_exemplo():
    """
    Exemplo básico de uso do Selenium:
    1. Abre o navegador
    2. Acessa uma URL
    3. Lê o título da página
    4. Fecha o navegador
    """

    print("=" * 60)
    print("MÓDULO 01 — Primeiro exemplo com Selenium")
    print("=" * 60)

    # Criamos o driver (abre o navegador)
    driver = criar_driver(headless=False)

    try:
        # ----- PASSO 1: Acessar uma URL -----
        # driver.get() é como digitar um endereço na barra do navegador
        url = "https://books.toscrape.com"
        print(f"\n[1] Acessando: {url}")
        driver.get(url)

        # ----- PASSO 2: Ler o título da página -----
        # driver.title retorna o conteúdo da tag <title> da página HTML
        titulo = driver.title
        print(f"[2] Título da página: {titulo}")

        # ----- PASSO 3: Ler a URL atual -----
        # driver.current_url retorna a URL em que o navegador está agora
        url_atual = driver.current_url
        print(f"[3] URL atual: {url_atual}")

        # ----- PASSO 4: Mostrar o código fonte da página -----
        # driver.page_source retorna o HTML completo da página
        # Exibimos apenas os primeiros 300 caracteres para não poluir o terminal
        html_resumido = driver.page_source[:300]
        print(f"\n[4] Trecho do HTML da página:\n{html_resumido}...")

    finally:
        # SEMPRE feche o driver ao final!
        # Se não fechar, o navegador fica aberto em segundo plano consumindo memória
        print("\n[5] Fechando o navegador...")
        driver.quit()  # quit() fecha o navegador e encerra o processo do driver
        print("[✓] Navegador fechado com sucesso!")


# ----- Ponto de entrada do script -----
# Este bloco só executa quando rodamos o arquivo diretamente
# Não executa quando importamos o módulo em outro arquivo
if __name__ == "__main__":
    primeiro_exemplo()
