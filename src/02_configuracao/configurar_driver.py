# ==============================================================
# Módulo 02 — configurar_driver.py
# Objetivo: Mostrar as principais opções de configuração do
#           WebDriver do Chrome para diferentes cenários de uso.
# Execute: python src/02_configuracao/configurar_driver.py
# ==============================================================

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager


def driver_basico():
    """
    Configuração mínima necessária para rodar o Selenium.
    Ideal para começar e entender o funcionamento básico.
    """
    servico = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=servico)
    return driver


def driver_headless():
    """
    Modo headless: navegador roda sem interface gráfica (invisível).

    Quando usar:
    - Em servidores sem interface gráfica (Linux sem GUI)
    - Em pipelines de CI/CD (GitHub Actions, Jenkins, etc.)
    - Quando quer scraping rápido sem ver o navegador

    Cuidado: alguns sites detectam modo headless e bloqueiam o acesso.
    """
    opcoes = Options()

    # '--headless=new' é a nova forma recomendada (Chrome 112+)
    opcoes.add_argument("--headless=new")

    # Necessário para evitar erros em ambientes sem GPU
    opcoes.add_argument("--disable-gpu")

    # Define resolução da tela virtual
    opcoes.add_argument("--window-size=1920,1080")

    servico = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=servico, options=opcoes)
    return driver


def driver_completo(headless: bool = False, proxy: str = None):
    """
    Configuração completa com todas as opções importantes para scraping
    profissional e menos detectável.

    Parâmetros:
        headless (bool): Se True, roda sem janela visível.
        proxy (str): Endereço do proxy, ex: "http://192.168.1.1:8080"

    Retorna:
        WebDriver configurado e pronto para uso.
    """
    opcoes = Options()

    # ---------- Configurações de ambiente ----------

    if headless:
        opcoes.add_argument("--headless=new")

    # Sem sandbox: necessário em containers Docker e alguns ambientes Linux
    opcoes.add_argument("--no-sandbox")

    # Evita erros de memória compartilhada em Docker/VMs
    opcoes.add_argument("--disable-dev-shm-usage")

    # Define o tamanho da janela: importante para páginas responsivas
    opcoes.add_argument("--window-size=1920,1080")

    # ---------- Configurações anti-detecção ----------

    # Remove o banner "Chrome está sendo controlado por software automatizado"
    opcoes.add_experimental_option("excludeSwitches", ["enable-automation"])

    # Desabilita a flag que indica que o navegador é controlado por automação
    opcoes.add_experimental_option("useAutomationExtension", False)

    # Define um User-Agent realista (simula um usuário humano)
    # O User-Agent padrão do Selenium pode ser bloqueado por alguns sites
    opcoes.add_argument(
        "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/122.0.0.0 Safari/537.36"
    )

    # ---------- Configurações de performance ----------

    # Desativa extensões para carregar mais rápido
    opcoes.add_argument("--disable-extensions")

    # Desativa imagens (economiza banda e acelera o carregamento)
    # Útil quando o conteúdo que você quer é apenas texto
    prefs = {"profile.managed_default_content_settings.images": 2}
    opcoes.add_experimental_option("prefs", prefs)

    # ---------- Configurações de proxy (opcional) ----------

    if proxy:
        # Configura um servidor proxy para rotear o tráfego
        # Útil para evitar bloqueio por IP
        opcoes.add_argument(f"--proxy-server={proxy}")
        print(f"[Proxy] Usando: {proxy}")

    # ---------- Criação do driver ----------

    servico = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=servico, options=opcoes)

    # Implanta um script para esconder que o navegador é controlado por automação
    # Isso evita detecção via JavaScript (navigator.webdriver)
    driver.execute_cdp_cmd(
        "Page.addScriptToEvaluateOnNewDocument",
        {
            "source": """
                Object.defineProperty(navigator, 'webdriver', {
                    get: () => undefined
                });
            """
        },
    )

    return driver


def demonstrar_configuracoes():
    """Demonstra as diferentes configurações disponíveis."""

    print("=" * 60)
    print("MÓDULO 02 — Configurações do WebDriver")
    print("=" * 60)

    # Testamos o driver completo em modo não-headless (com janela)
    print("\n[1] Criando driver completo...")
    driver = driver_completo(headless=False)

    print("[2] Acessando página de teste...")
    driver.get("https://books.toscrape.com")

    # Verificando informações do driver
    print(f"[3] Título: {driver.title}")
    print(f"[4] URL:    {driver.current_url}")

    # Verificando o User-Agent configurado
    # Executamos JavaScript no navegador para obter o User-Agent
    user_agent = driver.execute_script("return navigator.userAgent;")
    print(f"[5] User-Agent: {user_agent}")

    # Verificando se navigator.webdriver está escondido
    webdriver_flag = driver.execute_script("return navigator.webdriver;")
    print(f"[6] navigator.webdriver: {webdriver_flag}")  # Deve ser None/undefined

    print("\n[✓] Configurações aplicadas com sucesso!")

    driver.quit()


if __name__ == "__main__":
    demonstrar_configuracoes()
