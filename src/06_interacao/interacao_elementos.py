# ==============================================================
# Módulo 06 — interacao_elementos.py
# Objetivo: Demonstrar como interagir com elementos da página:
#           clicar, digitar texto, limpar campos, pressionar teclas,
#           ler atributos, CSS, posição e ActionChains avançadas.
# Execute: python src/06_interacao/interacao_elementos.py
# ==============================================================

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys       # Teclas do teclado
from selenium.webdriver.common.action_chains import ActionChains  # Ações avançadas
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import time


def criar_driver():
    opcoes = Options()
    opcoes.add_argument("--window-size=1280,800")
    servico = Service(ChromeDriverManager().install())
    return webdriver.Chrome(service=servico, options=opcoes)


def demonstrar_cliques():
    """
    Demonstra diferentes formas de clicar em elementos.
    """
    print("\n--- [1] CLIQUES ---")
    driver = criar_driver()

    try:
        driver.get("https://books.toscrape.com")
        espera = WebDriverWait(driver, 10)

        # --- Clique simples ---
        # Encontra o primeiro livro e clica nele para abrir a página de detalhes
        livro = espera.until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "article.product_pod h3 a"))
        )
        titulo = livro.get_attribute("title")
        print(f"  Clicando no livro: {titulo}")
        livro.click()  # Simula clique do mouse

        # Verifica se navegou para a página do livro
        espera.until(EC.presence_of_element_located((By.CLASS_NAME, "product_main")))
        print(f"  [✓] Navegou para: {driver.current_url}")

        # Volta para a página inicial
        driver.back()

        # --- Clique via JavaScript ---
        # Útil quando o clique normal é bloqueado por elementos sobrepostos
        # ou quando o elemento está fora da área visível
        livro2 = espera.until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "article.product_pod h3 a"))
        )
        # execute_script executa JS no contexto do navegador
        # arguments[0] é o elemento passado como parâmetro
        driver.execute_script("arguments[0].click();", livro2)
        print(f"  [✓] Clique via JavaScript realizado")

    finally:
        driver.quit()


def demonstrar_digitacao():
    """
    Demonstra como digitar em campos de texto e usar teclas especiais.
    """
    print("\n--- [2] DIGITAÇÃO ---")

    # Usamos o site de exemplo para demonstrar digitação
    # (books.toscrape não tem campo de busca, então usamos python.org como exemplo)
    driver = criar_driver()

    try:
        driver.get("https://www.python.org")
        espera = WebDriverWait(driver, 10)

        # Encontra o campo de busca da página
        campo_busca = espera.until(
            EC.presence_of_element_located((By.NAME, "q"))
        )

        # --- Limpar o campo antes de digitar ---
        # Se o campo já tem texto, limpe antes de digitar o novo
        campo_busca.clear()
        print("  Campo limpo")

        # --- Digitar texto ---
        # send_keys() envia texto para o elemento (como se digitasse no teclado)
        campo_busca.send_keys("web scraping selenium")
        print("  Texto digitado: 'web scraping selenium'")

        # --- Teclas especiais ---
        # A classe Keys contém constantes para teclas especiais do teclado
        # Keys.RETURN / Keys.ENTER  → tecla Enter
        # Keys.TAB                  → tecla Tab
        # Keys.ESCAPE               → tecla Escape
        # Keys.BACKSPACE            → tecla Backspace
        # Keys.CONTROL + 'a'        → Ctrl+A (selecionar tudo)
        # Keys.CONTROL + 'c'        → Ctrl+C (copiar)

        # Pressiona Enter para submeter a busca
        campo_busca.send_keys(Keys.RETURN)
        print("  Tecla Enter pressionada")

        # Aguarda os resultados
        espera.until(EC.presence_of_element_located((By.CLASS_NAME, "list-recent-events")))
        print(f"  [✓] Resultados carregados. URL: {driver.current_url}")

        # --- Digitar caractere por caractere com pausa (mais humano) ---
        # Em alguns sites, digitar tudo de uma vez é suspeito
        driver.get("https://www.python.org")
        campo = espera.until(EC.presence_of_element_located((By.NAME, "q")))
        campo.clear()

        texto = "selenium"
        for caractere in texto:
            campo.send_keys(caractere)
            time.sleep(0.05)  # pausa de 50ms entre cada caractere
        print(f"  [✓] Texto digitado caractere a caractere: '{texto}'")

    finally:
        driver.quit()


def demonstrar_leitura_atributos():
    """
    Demonstra como ler diferentes propriedades de elementos:
    - texto visível
    - atributos HTML
    - propriedades CSS
    - localização e tamanho
    """
    print("\n--- [3] LEITURA DE ATRIBUTOS ---")
    driver = criar_driver()

    try:
        driver.get("https://books.toscrape.com")
        espera = WebDriverWait(driver, 10)

        livros = espera.until(
            EC.presence_of_all_elements_located((By.CSS_SELECTOR, "article.product_pod"))
        )
        primeiro_livro = livros[0]

        # --- Texto visível ---
        # .text retorna o texto visível do elemento (sem tags HTML)
        preco = primeiro_livro.find_element(By.CLASS_NAME, "price_color")
        print(f"  Texto (price_color): {preco.text}")

        # --- Atributo HTML ---
        # .get_attribute('nome') retorna o valor de qualquer atributo HTML
        link = primeiro_livro.find_element(By.TAG_NAME, "a")
        print(f"  Atributo href:  {link.get_attribute('href')}")
        print(f"  Atributo title: {link.get_attribute('title')}")

        # --- Propriedade CSS ---
        # .value_of_css_property('propriedade') retorna valor CSS computado
        cor_texto = preco.value_of_css_property("color")
        print(f"  Cor CSS do preço: {cor_texto}")

        # --- Localização e tamanho do elemento ---
        # .location retorna {'x': int, 'y': int} — posição na página
        # .size retorna {'width': int, 'height': int} — dimensões
        localizacao = preco.location
        tamanho = preco.size
        print(f"  Posição: x={localizacao['x']}, y={localizacao['y']}")
        print(f"  Tamanho: {tamanho['width']}x{tamanho['height']}")

        # --- Verificar estado do elemento ---
        # .is_displayed() → True se o elemento está visível na tela
        # .is_enabled()   → True se o elemento está habilitado (não desabilitado)
        # .is_selected()  → True se o elemento está selecionado (checkboxes/radio)
        print(f"  Está visível?    {preco.is_displayed()}")
        print(f"  Está habilitado? {preco.is_enabled()}")

        print("  [✓] Leitura de atributos demonstrada!")

    finally:
        driver.quit()


def demonstrar_action_chains():
    """
    ActionChains: permite simular ações complexas do mouse e teclado.

    Útil para:
    - Hover (passar o mouse sobre um elemento)
    - Drag and Drop (arrastar e soltar)
    - Duplo clique
    - Clique com botão direito
    - Combinações de teclas (Ctrl+Click, etc.)
    """
    print("\n--- [4] ACTION CHAINS ---")
    driver = criar_driver()

    try:
        driver.get("https://books.toscrape.com")
        espera = WebDriverWait(driver, 10)

        # Cria o objeto ActionChains
        # Ele acumula uma sequência de ações para executar em cadeia
        acoes = ActionChains(driver)

        # --- Hover (passar o mouse sobre um elemento) ---
        # Útil para ativar menus dropdown ou tooltips que aparecem no hover
        livro = espera.until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "article.product_pod"))
        )

        # move_to_element: move o mouse até o elemento
        # perform(): executa todas as ações acumuladas
        acoes.move_to_element(livro).perform()
        print("  [✓] Hover realizado no primeiro livro")

        # --- Duplo clique ---
        # double_click(): simula duplo clique
        link = espera.until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "article.product_pod h3 a"))
        )
        acoes.double_click(link).perform()
        print("  [✓] Duplo clique realizado")
        driver.back()

        # --- Rolar até elemento específico ---
        # scroll_to_element: rola a página até o elemento ficar visível
        rodape = driver.find_element(By.CLASS_NAME, "floor-group")
        driver.execute_script("arguments[0].scrollIntoView();", rodape)
        print("  [✓] Rolou até o rodapé")

        print("  [✓] ActionChains demonstrado!")

    finally:
        driver.quit()


def main():
    print("=" * 60)
    print("MÓDULO 06 — Interação com Elementos")
    print("=" * 60)

    demonstrar_cliques()
    demonstrar_digitacao()
    demonstrar_leitura_atributos()
    demonstrar_action_chains()

    print("\n[✓] Módulo de interação concluído!")


if __name__ == "__main__":
    main()
