# ==============================================================
# Módulo 05 — esperas.py
# Objetivo: Ensinar as 3 formas de espera do Selenium e quando
#           usar cada uma delas.
#
# PROBLEMA: Páginas web modernas carregam conteúdo de forma
# assíncrona (JavaScript). Se tentarmos encontrar um elemento
# antes dele aparecer na página, o Selenium lança um erro.
#
# SOLUÇÃO: Esperas — instruímos o Selenium a aguardar até que
# o elemento esteja disponível antes de interagir com ele.
#
# Execute: python src/05_esperas/esperas.py
# ==============================================================

import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By

# WebDriverWait: classe que implementa a espera explícita
from selenium.webdriver.support.ui import WebDriverWait

# expected_conditions: condições pré-definidas para esperar
# EC é o alias convencional para esse módulo
from selenium.webdriver.support import expected_conditions as EC

# Exceções comuns que podem ocorrer durante esperas
from selenium.common.exceptions import TimeoutException, NoSuchElementException

from webdriver_manager.chrome import ChromeDriverManager


def criar_driver():
    opcoes = Options()
    opcoes.add_argument("--window-size=1280,800")
    servico = Service(ChromeDriverManager().install())
    return webdriver.Chrome(service=servico, options=opcoes)


# ============================================================
# TIPO 1: ESPERA IMPLÍCITA (Implicit Wait)
# ============================================================
def demonstrar_espera_implicita():
    """
    Espera Implícita: configura um tempo máximo de espera GLOBAL
    para o driver.

    Como funciona:
    - Você define uma vez: driver.implicitly_wait(10)
    - A partir daí, TODA busca por elemento espera até 10 segundos
      antes de lançar NoSuchElementException
    - Se o elemento aparecer antes, o código continua imediatamente

    Quando usar:
    - Sites com carregamento simples
    - Quando quiser uma configuração rápida e global

    Desvantagem:
    - Não é preciso: espera o elemento existir no DOM, mas não
      garante que está visível ou clicável
    - Conflita com esperas explícitas (evite misturar!)
    """
    print("\n--- ESPERA IMPLÍCITA ---")

    driver = criar_driver()

    try:
        # Define espera implícita de 10 segundos GLOBALMENTE
        # Isso vale para TODAS as buscas a partir daqui
        driver.implicitly_wait(10)

        driver.get("https://books.toscrape.com")

        # O Selenium espera até 10s para encontrar o elemento
        titulo = driver.find_element(By.TAG_NAME, "h1")
        print(f"  Título encontrado: {titulo.text}")
        print("  [✓] Espera implícita funcionou!")

    finally:
        driver.quit()


# ============================================================
# TIPO 2: ESPERA EXPLÍCITA (Explicit Wait) — RECOMENDADA
# ============================================================
def demonstrar_espera_explicita():
    """
    Espera Explícita: espera por uma CONDIÇÃO ESPECÍFICA antes de prosseguir.

    Como funciona:
    - Você cria um objeto WebDriverWait com timeout máximo
    - Define qual condição aguardar (elemento visível, clicável, etc.)
    - O Selenium verifica a condição a cada 500ms (por padrão)
    - Se a condição for satisfeita antes do timeout, continua
    - Se o timeout esgotar sem satisfazer a condição, lança TimeoutException

    Quando usar:
    - Páginas com JavaScript assíncrono
    - Quando precisa aguardar elementos específicos
    - RECOMENDADO na maioria dos casos

    Vantagem:
    - Mais preciso e confiável que a espera implícita
    - Cada espera tem seu próprio timeout
    - Pode esperar por condições específicas (visível, clicável, etc.)
    """
    print("\n--- ESPERA EXPLÍCITA ---")

    driver = criar_driver()

    try:
        driver.get("https://books.toscrape.com")

        # Criamos o objeto de espera com timeout máximo de 10 segundos
        # driver = o driver que vai monitorar
        # 10 = tempo máximo de espera em segundos
        espera = WebDriverWait(driver, 10)

        # --- Condições disponíveis em expected_conditions (EC) ---

        # 1. presence_of_element_located: elemento existe no DOM (pode estar oculto)
        print("  Aguardando elemento estar presente no DOM...")
        elemento = espera.until(
            EC.presence_of_element_located((By.CLASS_NAME, "product_pod"))
        )
        print(f"  [✓] Elemento presente no DOM")

        # 2. visibility_of_element_located: elemento visível na tela
        print("  Aguardando elemento ser visível...")
        elemento_visivel = espera.until(
            EC.visibility_of_element_located((By.TAG_NAME, "h1"))
        )
        print(f"  [✓] Elemento visível: '{elemento_visivel.text}'")

        # 3. element_to_be_clickable: elemento visível E habilitado para clique
        print("  Aguardando link de próxima página ser clicável...")
        # O link "next" pode não existir em todas as páginas — tratamos o erro
        try:
            link_next = espera.until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "li.next a"))
            )
            print(f"  [✓] Link clicável: '{link_next.text}'")
        except TimeoutException:
            print("  [!] Link 'next' não encontrado dentro do timeout")

        # 4. presence_of_all_elements_located: todos os elementos que correspondem
        print("  Aguardando todos os livros carregarem...")
        livros = espera.until(
            EC.presence_of_all_elements_located(
                (By.CSS_SELECTOR, "article.product_pod")
            )
        )
        print(f"  [✓] {len(livros)} livros carregados na página")

        # 5. text_to_be_present_in_element: aguarda texto específico aparecer
        print("  Verificando texto na página...")
        resultado = espera.until(
            EC.text_to_be_present_in_element(
                (By.TAG_NAME, "body"), "Books to Scrape"
            )
        )
        print(f"  [✓] Texto encontrado na página: {resultado}")

        print("  [✓] Espera explícita demonstrada com sucesso!")

    finally:
        driver.quit()


# ============================================================
# TIPO 3: ESPERA FLUENTE (Fluent Wait)
# ============================================================
def demonstrar_espera_fluente():
    """
    Espera Fluente: versão avançada da espera explícita com mais controle.

    Diferença da explícita:
    - Você pode definir o INTERVALO de verificação (polling)
    - Você pode ignorar tipos específicos de exceções durante a espera

    Quando usar:
    - Quando quiser controle fino sobre frequência de verificação
    - Quando elementos demoram muito para carregar (ajax pesado)
    - Quando quer ignorar exceções específicas durante a espera
    """
    print("\n--- ESPERA FLUENTE ---")

    driver = criar_driver()

    try:
        driver.get("https://books.toscrape.com")

        # WebDriverWait com parâmetros extras:
        # driver      = o driver a monitorar
        # timeout     = 15 segundos de espera máxima
        # poll_frequency = verifica a condição a cada 0.5 segundos (padrão: 0.5)
        # ignored_exceptions = lista de exceções a ignorar durante a espera
        espera_fluente = WebDriverWait(
            driver,
            timeout=15,
            poll_frequency=0.5,            # verifica a cada 500ms
            ignored_exceptions=[NoSuchElementException]  # ignora esse erro durante espera
        )

        # Usa exatamente como WebDriverWait normal
        livros = espera_fluente.until(
            EC.presence_of_all_elements_located((By.CLASS_NAME, "product_pod"))
        )
        print(f"  [✓] {len(livros)} livros encontrados com espera fluente!")

    finally:
        driver.quit()


# ============================================================
# TRATAMENTO DE TIMEOUT
# ============================================================
def demonstrar_tratamento_timeout():
    """
    Mostra como tratar corretamente um TimeoutException.

    TimeoutException é lançada quando o elemento não aparece
    dentro do tempo limite definido.
    """
    print("\n--- TRATAMENTO DE TIMEOUT ---")

    driver = criar_driver()

    try:
        driver.get("https://books.toscrape.com")

        espera = WebDriverWait(driver, 5)  # timeout curto para demonstrar

        try:
            # Tenta encontrar um elemento que não existe
            elemento_inexistente = espera.until(
                EC.presence_of_element_located((By.ID, "elemento-que-nao-existe"))
            )
        except TimeoutException:
            # TimeoutException: timeout esgotou sem encontrar o elemento
            print("  [!] Elemento não encontrado — TimeoutException capturada")
            print("  [!] Continuando o script sem travar...")

        # O script continua normalmente após tratar a exceção
        titulo = driver.find_element(By.TAG_NAME, "h1")
        print(f"  [✓] Script continuou normalmente. Título: {titulo.text}")

    finally:
        driver.quit()


def main():
    print("=" * 60)
    print("MÓDULO 05 — Tipos de Espera no Selenium")
    print("=" * 60)
    print("""
    Tipos de espera:
    1. Implícita  — configuração global simples
    2. Explícita  — espera por condição específica (RECOMENDADA)
    3. Fluente    — explícita com controle de intervalo
    """)

    demonstrar_espera_implicita()
    demonstrar_espera_explicita()
    demonstrar_espera_fluente()
    demonstrar_tratamento_timeout()

    print("\n[✓] Módulo de esperas concluído!")


if __name__ == "__main__":
    main()
