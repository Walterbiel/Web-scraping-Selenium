# ==============================================================
# Módulo 10 — iframes_alerts.py
# Objetivo: Demonstrar como lidar com iFrames e Alerts (popups).
#
# iFrame: "janela dentro de uma janela" no HTML. O conteúdo
# dentro de um iframe é um documento HTML separado.
# Para interagir com ele, precisa "entrar" no contexto do iframe.
#
# Alerts: popups nativos do JavaScript (alert, confirm, prompt).
# O Selenium tem métodos específicos para lidar com eles.
#
# Execute: python src/10_iframes_alerts/iframes_alerts.py
# ==============================================================

import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoAlertPresentException, TimeoutException
from webdriver_manager.chrome import ChromeDriverManager


def criar_driver():
    opcoes = Options()
    opcoes.add_argument("--window-size=1280,800")
    servico = Service(ChromeDriverManager().install())
    return webdriver.Chrome(service=servico, options=opcoes)


# ============================================================
# IFRAMES
# ============================================================
def demonstrar_iframes():
    """
    iFrames: elementos HTML que embarcam outro documento web
    dentro da página principal.

    Estrutura do HTML:
    <html>
      <body>
        <iframe id="meu-frame" src="outra-pagina.html">
          <html> ← documento separado dentro do iframe
            <body>
              <p>Conteúdo do iframe</p>
            </body>
          </html>
        </iframe>
      </body>
    </html>

    Para acessar elementos DENTRO do iframe, você precisa:
    1. Localizar o iframe
    2. Entrar no contexto do iframe: driver.switch_to.frame()
    3. Interagir com os elementos
    4. Sair do iframe: driver.switch_to.default_content()
    """
    print("\n--- IFRAMES ---")
    driver = criar_driver()

    try:
        # W3Schools tem páginas com iframes para demonstração
        driver.get("https://www.w3schools.com/html/tryit.asp?filename=tryhtml_intro")
        espera = WebDriverWait(driver, 10)

        print("  Contexto atual: PÁGINA PRINCIPAL")

        # ----- MÉTODO 1: Entrar no iframe pelo ID -----
        print("\n  Método 1: Entrar no iframe pelo ID")
        try:
            # Aguarda o iframe estar presente
            iframe_por_id = espera.until(
                EC.presence_of_element_located((By.ID, "iframeResult"))
            )

            # switch_to.frame(): entra no contexto do iframe
            # A partir daqui, TODOS os comandos do driver
            # serão executados dentro do iframe
            driver.switch_to.frame(iframe_por_id)
            print("  → Entrou no iframe pelo elemento (ID)")

            # Agora pode interagir com elementos do iframe
            try:
                h1_iframe = driver.find_element(By.TAG_NAME, "h1")
                print(f"  → H1 dentro do iframe: '{h1_iframe.text}'")
            except Exception:
                corpo = driver.find_element(By.TAG_NAME, "body")
                print(f"  → Conteúdo do iframe (primeiros 100 chars): '{corpo.text[:100]}'")

            # switch_to.default_content(): volta para a página principal
            driver.switch_to.default_content()
            print("  → Voltou para a página principal")

        except TimeoutException:
            print("  [!] iframe não encontrado (site pode ter mudado)")

        # ----- MÉTODO 2: Entrar no iframe pelo índice -----
        print("\n  Método 2: Entrar no iframe pelo índice")
        try:
            # O índice começa em 0 (primeiro iframe = índice 0)
            driver.switch_to.frame(0)
            print("  → Entrou no iframe pelo índice 0")
            driver.switch_to.default_content()
            print("  → Voltou para a página principal")
        except Exception as e:
            print(f"  [!] Erro: {e}")

        # ----- MÉTODO 3: Entrar no iframe pelo nome -----
        print("\n  Método 3: Entrar no iframe pelo nome")
        # Se o iframe tem atributo name: <iframe name="meu-frame">
        # driver.switch_to.frame("meu-frame")
        print("  → driver.switch_to.frame('nome-do-iframe')")
        print("  → (exemplo conceitual — funciona com atributo name)")

        # ----- iFrames aninhados -----
        print("\n  iFrames aninhados:")
        print("  → Para iframes dentro de iframes, entre em cada um sequencialmente:")
        print("  → driver.switch_to.frame(iframe_externo)")
        print("  → driver.switch_to.frame(iframe_interno)")
        print("  → driver.switch_to.default_content()  # volta para o topo")
        print("  → driver.switch_to.parent_frame()     # volta apenas um nível")

    finally:
        driver.quit()


# ============================================================
# ALERTS (Popups JavaScript)
# ============================================================
def demonstrar_alerts():
    """
    Alerts JavaScript: popups nativos do browser.
    Existem 3 tipos:
    1. Alert:   apenas exibe uma mensagem (OK)
    2. Confirm: pergunta sim/não (OK / Cancel)
    3. Prompt:  pede entrada de texto

    Quando um alert está aberto, o Selenium NÃO pode interagir
    com a página — precisa lidar com o alert primeiro.

    Métodos:
    - driver.switch_to.alert        → obtém o alert atual
    - alert.text                    → lê o texto do alert
    - alert.accept()                → clica em OK / Aceitar
    - alert.dismiss()               → clica em Cancelar / Fechar
    - alert.send_keys("texto")      → digita no prompt
    """
    print("\n--- ALERTS ---")

    # Usamos uma página HTML que cria alerts via JavaScript
    # Como não podemos hospedar um servidor local aqui,
    # demonstramos com uma página que tem alerts reais

    driver = criar_driver()

    try:
        # Criamos uma página HTML local com alerts para demonstrar
        # (injetamos HTML diretamente via data: URI)
        html_com_alerts = """
        data:text/html,
        <html>
          <body>
            <h2>Demonstração de Alerts</h2>
            <button id="btn-alert" onclick="alert('Este é um alert simples!')">
              Abrir Alert
            </button>
            <button id="btn-confirm" onclick="confirm('Você confirma?')">
              Abrir Confirm
            </button>
            <button id="btn-prompt" onclick="prompt('Digite seu nome:')">
              Abrir Prompt
            </button>
          </body>
        </html>
        """

        # Carrega a página HTML inline (sem precisar de servidor)
        driver.get(html_com_alerts)
        espera = WebDriverWait(driver, 10)

        # ----- Tipo 1: Alert simples -----
        print("\n  Tipo 1: Alert simples")
        btn_alert = espera.until(EC.element_to_be_clickable((By.ID, "btn-alert")))
        btn_alert.click()

        # Aguarda o alert aparecer
        espera.until(EC.alert_is_present())

        # Muda o foco para o alert
        alert = driver.switch_to.alert

        # Lê o texto do alert
        texto_alert = alert.text
        print(f"  → Texto do alert: '{texto_alert}'")

        # Aceita o alert (clica em OK)
        alert.accept()
        print("  → Alert fechado com accept()")

        # ----- Tipo 2: Confirm -----
        print("\n  Tipo 2: Confirm (OK / Cancelar)")
        btn_confirm = driver.find_element(By.ID, "btn-confirm")
        btn_confirm.click()

        espera.until(EC.alert_is_present())
        confirm = driver.switch_to.alert

        texto_confirm = confirm.text
        print(f"  → Texto do confirm: '{texto_confirm}'")

        # accept() = OK (confirmar)
        # dismiss() = Cancel (negar/fechar)
        confirm.accept()  # ou confirm.dismiss() para cancelar
        print("  → Confirm aceito com accept()")

        # ----- Tipo 3: Prompt -----
        print("\n  Tipo 3: Prompt (entrada de texto)")
        btn_prompt = driver.find_element(By.ID, "btn-prompt")
        btn_prompt.click()

        espera.until(EC.alert_is_present())
        prompt = driver.switch_to.alert

        texto_prompt = prompt.text
        print(f"  → Mensagem do prompt: '{texto_prompt}'")

        # Digita no campo de texto do prompt
        prompt.send_keys("Walter Gonzaga")
        print("  → Digitou 'Walter Gonzaga' no prompt")

        # Confirma o prompt
        prompt.accept()
        print("  → Prompt aceito")

        # ----- Verificar se alert está presente -----
        print("\n  Verificando se alert está presente:")
        try:
            alert_presente = driver.switch_to.alert
            print(f"  → Alert presente: '{alert_presente.text}'")
        except NoAlertPresentException:
            print("  → Nenhum alert ativo no momento")

        print("\n  [✓] Alerts demonstrados!")

    finally:
        driver.quit()


def main():
    print("=" * 60)
    print("MÓDULO 10 — iFrames e Alerts")
    print("=" * 60)

    demonstrar_alerts()
    demonstrar_iframes()

    print("\n[✓] Módulo de iFrames e Alerts concluído!")


if __name__ == "__main__":
    main()
