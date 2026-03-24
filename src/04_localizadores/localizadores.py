# ==============================================================
# Módulo 04 — localizadores.py
# Objetivo: Ensinar todas as formas de localizar elementos HTML
#           na página usando o Selenium (find_element e find_elements).
#
# Analogia: Pense nos localizadores como formas de descrever
# "onde está o elemento na página" para o Selenium encontrá-lo.
# É como dar um endereço preciso: "o botão vermelho no canto superior direito".
#
# Execute: python src/04_localizadores/localizadores.py
# ==============================================================

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By  # ← importação essencial para localizadores
from webdriver_manager.chrome import ChromeDriverManager


def criar_driver():
    opcoes = Options()
    opcoes.add_argument("--window-size=1280,800")
    servico = Service(ChromeDriverManager().install())
    return webdriver.Chrome(service=servico, options=opcoes)


def demonstrar_localizadores():
    """
    Demonstra todos os tipos de localizadores do Selenium:

    By.ID             — localiza pelo atributo id
    By.CLASS_NAME     — localiza pela classe CSS
    By.NAME           — localiza pelo atributo name
    By.TAG_NAME       — localiza pela tag HTML (h1, a, div, etc.)
    By.LINK_TEXT      — localiza link pelo texto exato
    By.PARTIAL_LINK_TEXT — localiza link por parte do texto
    By.CSS_SELECTOR   — localiza por seletor CSS (muito flexível)
    By.XPATH          — localiza por expressão XPath (mais poderoso)
    """

    print("=" * 60)
    print("MÓDULO 04 — Localizadores de Elementos")
    print("=" * 60)

    driver = criar_driver()

    try:
        # Acessa o site de livros de exemplo
        driver.get("https://books.toscrape.com")

        # ============================================================
        # find_element vs find_elements
        # ============================================================
        # find_element(By.X, valor)   → retorna UM elemento (o primeiro encontrado)
        #                               Se não encontrar, lança NoSuchElementException
        # find_elements(By.X, valor)  → retorna UMA LISTA de elementos (pode ser vazia)
        #                               Se não encontrar nada, retorna lista vazia []

        print("\n--- [1] By.TAG_NAME — pela tag HTML ---")
        # Encontra o elemento <h1> da página (apenas o primeiro)
        h1 = driver.find_element(By.TAG_NAME, "h1")
        print(f"  Texto do h1: {h1.text}")

        # Encontra TODOS os links <a> da página
        todos_links = driver.find_elements(By.TAG_NAME, "a")
        print(f"  Total de links na página: {len(todos_links)}")

        print("\n--- [2] By.CLASS_NAME — pela classe CSS ---")
        # Encontra elementos com a classe "price_color"
        # No HTML: <p class="price_color">£51.77</p>
        precos = driver.find_elements(By.CLASS_NAME, "price_color")
        print(f"  Total de preços encontrados: {len(precos)}")
        if precos:
            print(f"  Primeiro preço: {precos[0].text}")

        print("\n--- [3] By.CSS_SELECTOR — seletor CSS ---")
        # CSS Selector é muito flexível e segue a sintaxe do CSS
        # Exemplos de seletores:
        #   "h1"              → pela tag
        #   ".price_color"    → pela classe (ponto antes = classe)
        #   "#id_do_elemento" → pelo id (sustenido = id)
        #   "article.product_pod h3 a"  → encadeamento (article > h3 > a)
        #   "p[class='price_color']"    → por atributo

        # Pega todos os títulos de livros (links dentro de h3 dentro de article)
        titulos = driver.find_elements(By.CSS_SELECTOR, "article.product_pod h3 a")
        print(f"  Total de títulos encontrados: {len(titulos)}")
        if titulos:
            # O título completo está no atributo 'title', não no texto visível
            # (o texto visível é truncado)
            print(f"  Primeiro título: {titulos[0].get_attribute('title')}")

        print("\n--- [4] By.XPATH — expressão XPath ---")
        # XPath é uma linguagem para navegar em documentos XML/HTML
        # É o localizador mais poderoso, mas também mais verboso
        #
        # Sintaxe básica:
        #   //tag           → qualquer elemento <tag> em qualquer nível
        #   //tag[@atrib]   → <tag> com o atributo especificado
        #   //tag[@atrib='valor'] → <tag> com atributo = valor
        #   //tag[contains(@atrib, 'parte')] → contém o texto
        #   //tag/following-sibling::tag2    → irmão seguinte
        #   (//tag)[1]      → primeiro elemento (XPath começa em 1, não 0!)

        # Encontra todos os artigos de livros
        livros = driver.find_elements(By.XPATH, "//article[@class='product_pod']")
        print(f"  Total de livros (XPath): {len(livros)}")

        # Encontra avaliações com estrelas usando XPath com contains
        # O atributo "class" contém "star-rating" em todas as avaliações
        avaliacoes = driver.find_elements(
            By.XPATH, "//p[contains(@class, 'star-rating')]"
        )
        print(f"  Total de avaliações encontradas: {len(avaliacoes)}")

        print("\n--- [5] By.LINK_TEXT e PARTIAL_LINK_TEXT ---")
        # LINK_TEXT: encontra links (<a>) pelo texto EXATO visível
        # PARTIAL_LINK_TEXT: encontra links pelo texto PARCIAL

        # Exemplos com links reais da página
        todos_links_texto = driver.find_elements(By.PARTIAL_LINK_TEXT, "next")
        print(f"  Links com 'next' no texto: {len(todos_links_texto)}")

        print("\n--- [6] Encadeamento — busca dentro de elemento ---")
        # Você pode buscar dentro de um elemento já encontrado!
        # Isso é útil para limitar a busca a uma seção específica

        # Primeiro pega o primeiro livro
        primeiro_livro = driver.find_elements(By.CSS_SELECTOR, "article.product_pod")[0]

        # Agora busca elementos DENTRO desse livro
        titulo_livro = primeiro_livro.find_element(By.TAG_NAME, "h3")
        preco_livro = primeiro_livro.find_element(By.CLASS_NAME, "price_color")

        print(f"  Título do primeiro livro: {titulo_livro.text}")
        print(f"  Preço do primeiro livro:  {preco_livro.text}")

        print("\n--- [7] Atributos dos elementos ---")
        # Depois de encontrar um elemento, você pode obter seus atributos
        # elemento.get_attribute('nome_do_atributo')

        primeiro_link = driver.find_element(By.CSS_SELECTOR, "article.product_pod h3 a")
        print(f"  Texto visível:     {primeiro_link.text}")
        print(f"  Atributo 'title':  {primeiro_link.get_attribute('title')}")
        print(f"  Atributo 'href':   {primeiro_link.get_attribute('href')}")

        print("\n[✓] Demonstração de localizadores concluída!")

    finally:
        driver.quit()


if __name__ == "__main__":
    demonstrar_localizadores()
