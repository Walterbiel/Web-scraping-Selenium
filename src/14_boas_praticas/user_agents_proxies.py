# ==============================================================
# Módulo 14b — user_agents_proxies.py
# Objetivo: Demonstrar como usar User-Agents variados e proxies
#           para tornar o scraping mais robusto e menos detectável.
#
# User-Agent: texto que identifica o cliente HTTP
#             (navegador, versão, sistema operacional)
# Proxy:      servidor intermediário que mascara o IP de origem
#
# ATENÇÃO: Use estas técnicas apenas de forma ética e legal.
# Não use para contornar proteções de sites que proíbem scraping.
#
# Execute: python src/14_boas_praticas/user_agents_proxies.py
# ==============================================================

import random
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager


# ============================================================
# USER-AGENTS
# ============================================================

# Lista de User-Agents realistas (diferentes navegadores e SOs)
# Numa aplicação real, use a biblioteca fake-useragent para uma
# lista muito maior e atualizada
LISTA_USER_AGENTS = [
    # Chrome no Windows
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
    # Chrome no macOS
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
    # Firefox no Windows
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:123.0) Gecko/20100101 Firefox/123.0",
    # Firefox no Linux
    "Mozilla/5.0 (X11; Linux x86_64; rv:123.0) Gecko/20100101 Firefox/123.0",
    # Safari no macOS
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_3_1) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.3.1 Safari/605.1.15",
    # Edge no Windows
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36 Edg/122.0.0.0",
]


def obter_user_agent_aleatorio() -> str:
    """
    Retorna um User-Agent aleatório da lista.

    Usar User-Agents variados ajuda a não ser identificado como bot,
    pois simula múltiplos usuários com diferentes navegadores.

    Retorna:
        String com o User-Agent
    """
    return random.choice(LISTA_USER_AGENTS)


def obter_user_agent_fake_useragent():
    """
    Usa a biblioteca fake-useragent para obter User-Agents
    reais e atualizados automaticamente.

    Precisa: pip install fake-useragent

    Retorna:
        String com User-Agent real de um navegador comum
    """
    try:
        from fake_useragent import UserAgent
        ua = UserAgent()

        # .chrome: User-Agent de Chrome real
        # .firefox: User-Agent de Firefox real
        # .random: qualquer navegador aleatório
        return ua.chrome
    except ImportError:
        print("  [!] fake-useragent não instalado. Usando lista manual.")
        return obter_user_agent_aleatorio()


def criar_driver_com_user_agent(user_agent: str = None) -> webdriver.Chrome:
    """
    Cria um driver com User-Agent personalizado.

    Parâmetros:
        user_agent: string do User-Agent (None = aleatório da lista)

    Retorna:
        WebDriver configurado com o User-Agent especificado
    """
    if user_agent is None:
        user_agent = obter_user_agent_aleatorio()

    opcoes = Options()
    opcoes.add_argument("--window-size=1280,800")

    # Define o User-Agent do navegador
    opcoes.add_argument(f"user-agent={user_agent}")

    # Remove indicadores de automação
    opcoes.add_experimental_option("excludeSwitches", ["enable-automation"])
    opcoes.add_experimental_option("useAutomationExtension", False)

    servico = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=servico, options=opcoes)

    # Remove navigator.webdriver via CDP
    driver.execute_cdp_cmd(
        "Page.addScriptToEvaluateOnNewDocument",
        {"source": "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"}
    )

    return driver


def demonstrar_rotacao_user_agents():
    """
    Demonstra a rotação de User-Agents entre requisições.

    Em scraping de múltiplas páginas, crie um novo driver
    com User-Agent diferente a cada N requisições.
    """
    print("\n--- ROTAÇÃO DE USER-AGENTS ---")

    paginas = [
        "https://books.toscrape.com/catalogue/page-1.html",
        "https://books.toscrape.com/catalogue/page-2.html",
    ]

    for i, url in enumerate(paginas):
        # Escolhe um User-Agent diferente para cada "sessão"
        ua = obter_user_agent_aleatorio()
        print(f"\n  Sessão {i+1}:")
        print(f"  User-Agent: {ua[:80]}...")

        driver = criar_driver_com_user_agent(ua)

        try:
            driver.get(url)
            espera = WebDriverWait(driver, 10)
            espera.until(EC.presence_of_element_located((By.CLASS_NAME, "product_pod")))

            # Verifica o User-Agent que o navegador está usando
            ua_real = driver.execute_script("return navigator.userAgent;")
            print(f"  UA verificado: {ua_real[:80]}...")

            livros = driver.find_elements(By.CSS_SELECTOR, "article.product_pod")
            print(f"  [✓] {len(livros)} livros coletados nesta sessão")

        finally:
            driver.quit()


def demonstrar_configuracao_proxy():
    """
    Demonstra como configurar um proxy no Selenium.

    NOTA: Este exemplo usa um proxy fictício para fins didáticos.
    Em produção, você precisaria de um proxy real e válido.

    Tipos de proxy:
    - HTTP:   http://ip:porta
    - HTTPS:  https://ip:porta
    - SOCKS5: socks5://ip:porta
    - Com autenticação: http://usuario:senha@ip:porta
    """
    print("\n--- CONFIGURAÇÃO DE PROXY ---")
    print("""
  Como configurar proxy no Selenium:

  1. PROXY SIMPLES:
     opcoes = Options()
     opcoes.add_argument("--proxy-server=http://IP:PORTA")
     driver = webdriver.Chrome(options=opcoes)

  2. PROXY COM AUTENTICAÇÃO:
     # Selenium não suporta nativo — usar extensão Chrome ou CDP
     # Ou use seleniumwire (biblioteca alternativa):

     from seleniumwire import webdriver

     opcoes_proxy = {
         'proxy': {
             'http':  'http://usuario:senha@ip:porta',
             'https': 'https://usuario:senha@ip:porta',
             'no_proxy': 'localhost,127.0.0.1'
         }
     }
     driver = webdriver.Chrome(seleniumwire_options=opcoes_proxy)

  3. ROTAÇÃO DE PROXIES:
     # Crie uma lista de proxies e alterne entre elas
     proxies = [
         "http://proxy1:8080",
         "http://proxy2:8080",
         "http://proxy3:8080",
     ]

     for proxy in proxies:
         opcoes = Options()
         opcoes.add_argument(f"--proxy-server={proxy}")
         driver = webdriver.Chrome(options=opcoes)
         # ... faz scraping ...
         driver.quit()

  ONDE ENCONTRAR PROXIES:
  - Proxies gratuitos (baixa confiabilidade): free-proxy-list.net
  - Proxies pagos (alta confiabilidade): brightdata.com, oxylabs.io
  - Para testes: seu próprio VPN ou proxy local
    """)


def main():
    print("=" * 60)
    print("MÓDULO 14b — User-Agents e Proxies")
    print("=" * 60)

    print("\n[1] User-Agents disponíveis:")
    for i, ua in enumerate(LISTA_USER_AGENTS, 1):
        print(f"  {i}. {ua[:70]}...")

    print(f"\n  User-Agent aleatório selecionado:")
    print(f"  → {obter_user_agent_aleatorio()[:80]}...")

    print("\n[2] Demonstrando rotação de User-Agents...")
    demonstrar_rotacao_user_agents()

    print("\n[3] Guia de configuração de proxies:")
    demonstrar_configuracao_proxy()

    print("\n[✓] Módulo de User-Agents e Proxies concluído!")


if __name__ == "__main__":
    main()
