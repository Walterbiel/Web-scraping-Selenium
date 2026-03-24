# ==============================================================
# Módulo 14a — etica_scraping.py
# Objetivo: Demonstrar as boas práticas e princípios éticos
#           do web scraping responsável.
#
# O web scraping é uma ferramenta poderosa — com grande poder
# vem grande responsabilidade. Use com cuidado e respeito.
#
# Execute: python src/14_boas_praticas/etica_scraping.py
# ==============================================================

import time
import random
import requests
from urllib.parse import urljoin, urlparse
from urllib.robotparser import RobotFileParser


# ============================================================
# 1. VERIFICAR ROBOTS.TXT
# ============================================================
def verificar_robots_txt(url_site: str, url_pagina: str, user_agent: str = "*") -> bool:
    """
    Verifica se o robots.txt do site permite scraping de uma URL.

    O robots.txt é um arquivo que os sites usam para informar
    quais URLs podem e quais NÃO podem ser acessadas por bots.

    REGRA DE OURO: sempre verifique o robots.txt antes de fazer scraping!

    Parâmetros:
        url_site:    URL base do site (ex: "https://books.toscrape.com")
        url_pagina:  URL específica a verificar
        user_agent:  nome do seu bot (padrão: "*" = qualquer bot)

    Retorna:
        True se permitido, False se proibido
    """
    # Monta a URL do robots.txt (sempre fica na raiz do site)
    url_robots = urljoin(url_site, "/robots.txt")

    print(f"  Verificando robots.txt: {url_robots}")

    # RobotFileParser: parser nativo do Python para robots.txt
    rp = RobotFileParser()
    rp.set_url(url_robots)

    try:
        # Faz o download e parse do robots.txt
        rp.read()

        # Verifica se a URL específica é permitida
        permitido = rp.can_fetch(user_agent, url_pagina)
        status = "✓ PERMITIDO" if permitido else "✗ BLOQUEADO"
        print(f"  {status}: {url_pagina}")

        # Mostra o crawl-delay se definido
        delay = rp.crawl_delay(user_agent)
        if delay:
            print(f"  Crawl-delay recomendado: {delay} segundos")

        return permitido

    except Exception as e:
        print(f"  [!] Erro ao ler robots.txt: {e}")
        # Em caso de erro, por segurança assume que não é permitido
        return False


def ler_conteudo_robots_txt(url_site: str):
    """Exibe o conteúdo completo do robots.txt para análise."""
    url_robots = urljoin(url_site, "/robots.txt")
    print(f"\n  Conteúdo de {url_robots}:")
    print("  " + "-" * 50)

    try:
        resposta = requests.get(url_robots, timeout=5)
        if resposta.status_code == 200:
            for linha in resposta.text.split("\n"):
                if linha.strip():
                    print(f"  {linha}")
        else:
            print(f"  robots.txt não encontrado (status {resposta.status_code})")
    except Exception as e:
        print(f"  Erro: {e}")

    print("  " + "-" * 50)


# ============================================================
# 2. VERIFICAR TERMOS DE USO
# ============================================================
def verificar_termos_de_uso():
    """
    Guia sobre como verificar os Termos de Serviço (ToS) de um site.

    Antes de fazer scraping, SEMPRE verifique:
    1. O arquivo robots.txt
    2. Os Termos de Uso/Serviço do site
    3. Se há uma API oficial disponível (preferível ao scraping!)
    """
    print("""
  ============================================================
  BOAS PRÁTICAS — Antes de começar o scraping:
  ============================================================

  1. LEIA O ROBOTS.TXT
     └── Localização: https://site.com/robots.txt
     └── Respeite as diretivas Disallow
     └── Respeite o Crawl-delay

  2. LEIA OS TERMOS DE USO
     └── Muitos sites proíbem scraping explicitamente
     └── Verifique direitos de propriedade dos dados
     └── Entenda as limitações legais (LGPD, GDPR, etc.)

  3. USE A API OFICIAL SE DISPONÍVEL
     └── Mais estável e confiável que scraping
     └── Respeita limites de rate-limit formalizados
     └── Dados estruturados prontos para uso

  4. NÃO SOBRECARREGUE O SERVIDOR
     └── Adicione pausas entre requisições (1-3 segundos)
     └── Não faça requisições paralelas agressivas
     └── Scrape em horários de baixo tráfego (madrugada)

  5. IDENTIFIQUE-SE ADEQUADAMENTE
     └── Use um User-Agent descritivo com contato
     └── Ex: "MeuBot/1.0 (contato@email.com)"

  6. RESPEITE DADOS PESSOAIS
     └── Não colete dados pessoais sem consentimento
     └── Aplique LGPD/GDPR quando aplicável
     └── Não armazene dados sensíveis desnecessariamente
  ============================================================
    """)


# ============================================================
# 3. PAUSAS ENTRE REQUISIÇÕES
# ============================================================
def pausa_respeitosa(minimo: float = 1.0, maximo: float = 3.0):
    """
    Adiciona uma pausa aleatória entre requisições.

    Por que aleatória?
    - Pausas fixas são mais fáceis de detectar como bot
    - Pausas aleatórias imitam o comportamento humano

    Parâmetros:
        minimo: tempo mínimo de pausa em segundos
        maximo: tempo máximo de pausa em segundos
    """
    # random.uniform gera um float aleatório entre min e max
    tempo = random.uniform(minimo, maximo)
    print(f"  Aguardando {tempo:.1f}s...")
    time.sleep(tempo)


def demonstrar_scraping_respeitoso():
    """
    Demonstra como fazer scraping de forma respeitosa
    com pausas adequadas entre as requisições.
    """
    print("\n  Simulação de scraping respeitoso:")
    print("  (pausas aleatórias entre requisições)")

    paginas = ["pagina-1", "pagina-2", "pagina-3"]

    for pagina in paginas:
        print(f"\n  Processando: {pagina}")
        # Simula o processamento da página
        # Em código real, aqui estaria o driver.get() e extração
        print(f"  → Dados extraídos de {pagina}")

        # Pausa respeitosa antes da próxima requisição
        if pagina != paginas[-1]:  # não pausa após o último
            pausa_respeitosa(minimo=1.0, maximo=2.5)


def main():
    print("=" * 60)
    print("MÓDULO 14a — Ética e Boas Práticas no Web Scraping")
    print("=" * 60)

    # 1. Verifica o robots.txt do site de exemplo
    print("\n[1] Verificando robots.txt...")
    ler_conteudo_robots_txt("https://books.toscrape.com")
    verificar_robots_txt(
        "https://books.toscrape.com",
        "https://books.toscrape.com/catalogue/page-1.html"
    )

    # 2. Exibe guia de boas práticas
    print("\n[2] Guia de boas práticas:")
    verificar_termos_de_uso()

    # 3. Demonstra scraping respeitoso
    print("[3] Demonstração de pausas respeitosas:")
    demonstrar_scraping_respeitoso()

    print("\n[✓] Módulo de ética e boas práticas concluído!")


if __name__ == "__main__":
    main()
