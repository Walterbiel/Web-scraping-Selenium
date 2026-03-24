# ==============================================================
# Módulo 07 — formularios.py
# Objetivo: Demonstrar como interagir com elementos de formulário:
#           inputs de texto, dropdowns (Select), checkboxes,
#           radio buttons e submissão de formulários.
# Execute: python src/07_formularios/formularios.py
# ==============================================================

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait, Select  # Select para dropdowns
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import time


def criar_driver():
    opcoes = Options()
    opcoes.add_argument("--window-size=1280,800")
    servico = Service(ChromeDriverManager().install())
    return webdriver.Chrome(service=servico, options=opcoes)


def demonstrar_select_dropdown():
    """
    Demonstra como interagir com elementos <select> (dropdown).

    A classe Select do Selenium facilita a seleção de opções
    em elementos <select> do HTML.

    Métodos disponíveis:
    - select_by_index(n)        → seleciona pela posição (começa em 0)
    - select_by_value('valor')  → seleciona pelo atributo value
    - select_by_visible_text('texto') → seleciona pelo texto visível
    - deselect_all()            → desmarca todas (para multiselect)
    - options                   → lista de todas as opções
    - first_selected_option     → opção atualmente selecionada
    """
    print("\n--- [1] DROPDOWN (Select) ---")

    # Usamos o site de formulário de demonstração
    driver = criar_driver()

    try:
        # W3Schools tem uma página com exemplos de formulários
        driver.get("https://www.w3schools.com/tags/tryit.asp?filename=tryhtml_select")
        espera = WebDriverWait(driver, 10)

        # O site tem um iframe — precisamos entrar nele
        # (veremos iframes com mais detalhes no módulo 10)
        try:
            iframe = espera.until(EC.presence_of_element_located((By.ID, "iframeResult")))
            driver.switch_to.frame(iframe)

            # Encontra o elemento <select>
            elemento_select = driver.find_element(By.TAG_NAME, "select")

            # Cria o objeto Select a partir do elemento
            dropdown = Select(elemento_select)

            # Lista todas as opções disponíveis
            print("  Opções disponíveis:")
            for opcao in dropdown.options:
                print(f"    - '{opcao.text}' (value='{opcao.get_attribute('value')}')")

            # Seleciona pelo texto visível
            dropdown.select_by_visible_text("Saab")
            print(f"  [✓] Selecionado por texto: '{dropdown.first_selected_option.text}'")
            time.sleep(0.5)

            # Seleciona pelo índice (posição na lista, começa em 0)
            dropdown.select_by_index(2)
            print(f"  [✓] Selecionado por índice 2: '{dropdown.first_selected_option.text}'")
            time.sleep(0.5)

            # Seleciona pelo valor do atributo value
            dropdown.select_by_value("audi")
            print(f"  [✓] Selecionado por value 'audi': '{dropdown.first_selected_option.text}'")

            # Volta ao contexto principal
            driver.switch_to.default_content()

        except Exception as e:
            print(f"  [!] Exemplo W3Schools: {e}")
            print("  [!] O site pode ter mudado a estrutura. Veja o exemplo de código acima.")

    finally:
        driver.quit()


def demonstrar_campo_texto():
    """
    Demonstra manipulação completa de campos de texto:
    - Preenchimento
    - Limpeza
    - Leitura do valor atual
    - Verificação de estado
    """
    print("\n--- [2] CAMPO DE TEXTO ---")
    driver = criar_driver()

    try:
        driver.get("https://www.python.org")
        espera = WebDriverWait(driver, 10)

        # Encontra o campo de busca
        campo = espera.until(EC.presence_of_element_located((By.NAME, "q")))

        # Lê o placeholder (texto de dica exibido quando vazio)
        placeholder = campo.get_attribute("placeholder")
        print(f"  Placeholder: '{placeholder}'")

        # Lê o valor atual (deve estar vazio)
        valor_atual = campo.get_attribute("value")
        print(f"  Valor atual: '{valor_atual}'")

        # Digita texto
        campo.send_keys("selenium python tutorial")
        valor_digitado = campo.get_attribute("value")
        print(f"  Após digitar: '{valor_digitado}'")

        # Limpa o campo
        campo.clear()
        valor_apos_limpar = campo.get_attribute("value")
        print(f"  Após limpar: '{valor_apos_limpar}'")

        # Seleciona tudo e substitui (alternativa ao clear)
        campo.send_keys("novo texto")
        campo.send_keys(Keys.CONTROL + "a")  # Ctrl+A = selecionar tudo
        campo.send_keys("texto substituído")  # Digitar substitui a seleção
        print(f"  Após substituir: '{campo.get_attribute('value')}'")

        print("  [✓] Manipulação de campo de texto demonstrada!")

    finally:
        driver.quit()


def demonstrar_checkbox_radio():
    """
    Demonstra como interagir com checkboxes e radio buttons.

    Checkbox: permite selecionar múltiplas opções
    Radio: permite selecionar apenas uma opção do grupo

    Para marcar/desmarcar: use .click()
    Para verificar estado: use .is_selected()
    """
    print("\n--- [3] CHECKBOX E RADIO BUTTON ---")
    driver = criar_driver()

    try:
        # Página de demonstração com checkboxes
        driver.get("https://www.w3schools.com/html/tryit.asp?filename=tryhtml_input_checkbox")
        espera = WebDriverWait(driver, 10)

        try:
            iframe = espera.until(EC.presence_of_element_located((By.ID, "iframeResult")))
            driver.switch_to.frame(iframe)

            # Encontra todos os checkboxes
            checkboxes = driver.find_elements(By.CSS_SELECTOR, "input[type='checkbox']")
            print(f"  Checkboxes encontrados: {len(checkboxes)}")

            for cb in checkboxes:
                nome = cb.get_attribute("value") or cb.get_attribute("name") or "sem-nome"
                estado = "marcado" if cb.is_selected() else "desmarcado"
                print(f"    - {nome}: {estado}")

                # Marca se estiver desmarcado
                if not cb.is_selected():
                    cb.click()
                    print(f"      → Agora: {'marcado' if cb.is_selected() else 'desmarcado'}")

            driver.switch_to.default_content()

        except Exception as e:
            print(f"  [!] Exemplo: {type(e).__name__} — {e}")

        print("  [✓] Exemplo de checkbox demonstrado!")

    finally:
        driver.quit()


def demonstrar_submissao_formulario():
    """
    Demonstra diferentes formas de submeter um formulário:
    1. Clicar no botão de submit
    2. Pressionar Enter no campo
    3. Chamar .submit() no formulário
    """
    print("\n--- [4] SUBMISSÃO DE FORMULÁRIO ---")
    driver = criar_driver()

    try:
        driver.get("https://www.python.org")
        espera = WebDriverWait(driver, 10)

        campo = espera.until(EC.presence_of_element_located((By.NAME, "q")))
        campo.send_keys("selenium")

        # Método 1: Pressionar Enter (mais comum)
        campo.send_keys(Keys.RETURN)
        print("  [✓] Formulário enviado com Enter")

        espera.until(EC.url_contains("q=selenium"))
        print(f"  URL após busca: {driver.current_url}")

    finally:
        driver.quit()


def main():
    print("=" * 60)
    print("MÓDULO 07 — Formulários e Elementos Interativos")
    print("=" * 60)

    demonstrar_campo_texto()
    demonstrar_submissao_formulario()
    demonstrar_select_dropdown()
    demonstrar_checkbox_radio()

    print("\n[✓] Módulo de formulários concluído!")


if __name__ == "__main__":
    main()
