# 🕷️ Web Scraping com Selenium — Guia Completo

> Guia prático e didático de Web Scraping com Python e Selenium.
> Do zero ao projeto completo, passando por todas as etapas essenciais.

---

## Sumário

- [Visão Geral](#visão-geral)
- [Objetivo](#objetivo)
- [Arquitetura do Projeto](#arquitetura-do-projeto)
- [Estrutura de Pastas](#estrutura-de-pastas)
- [Tecnologias Utilizadas](#tecnologias-utilizadas)
- [Pré-requisitos](#pré-requisitos)
- [Como Instalar](#como-instalar)
- [Como Executar](#como-executar)
- [Módulos do Curso](#módulos-do-curso)
- [Projeto Final](#projeto-final)
- [Boas Práticas Aplicadas](#boas-práticas-aplicadas)
- [Possíveis Melhorias](#possíveis-melhorias)
- [Autor](#autor)

---

## Visão Geral

Este repositório é um **guia completo e progressivo de Web Scraping com Selenium em Python**, organizado em módulos temáticos que ensinam desde a instalação e configuração até a construção de um scraper completo, robusto e pronto para produção.

Cada módulo é um arquivo Python independente, com código **100% comentado linha a linha**, explicando o *o quê*, o *por quê* e o *como* de cada decisão técnica.

O site de prática utilizado é o [**books.toscrape.com**](https://books.toscrape.com) — um site criado especificamente para estudar scraping, sem restrições de uso.

---

## Objetivo

Ao final deste guia, você será capaz de:

- ✅ Configurar o Selenium e gerenciar o WebDriver automaticamente
- ✅ Navegar por páginas e extrair dados de elementos HTML
- ✅ Usar todos os tipos de localizadores (ID, CSS, XPath, etc.)
- ✅ Lidar com esperas implícitas e explícitas (WebDriverWait)
- ✅ Interagir com formulários, dropdowns, checkboxes e botões
- ✅ Navegar por múltiplas páginas (paginação)
- ✅ Extrair conteúdo dinâmico gerado por JavaScript
- ✅ Lidar com iFrames, Alerts e múltiplas abas
- ✅ Tirar screenshots para debug e monitoramento
- ✅ Salvar dados em CSV, JSON e SQLite
- ✅ Aplicar boas práticas: user-agents, proxies, robots.txt
- ✅ Construir um scraper completo, modular e reutilizável

---

## Arquitetura do Projeto

```
Site Alvo (books.toscrape.com)
         │
         ▼
  ┌─────────────┐
  │   Selenium  │  ← Controla o navegador Chrome
  │   WebDriver │
  └──────┬──────┘
         │
         ▼
  ┌─────────────┐    ┌─────────────────────┐
  │   Scraper   │───▶│  Extração de Dados  │
  │  (scraper.py)│    │  (títulos, preços,  │
  └──────┬──────┘    │   avaliações, etc.) │
         │           └─────────────────────┘
         ▼
  ┌─────────────────────────────────┐
  │         Armazenamento           │
  │  CSV │ JSON │ SQLite │ Excel    │
  └─────────────────────────────────┘
```

**Fluxo de execução:**
1. O `main.py` instancia o `BooksScraper` com as configurações desejadas
2. O scraper cria e configura o WebDriver do Chrome
3. Para cada página (1 até `max_paginas`):
   - Navega para a URL da página
   - Aguarda o carregamento com `WebDriverWait`
   - Extrai os dados de cada livro
   - Se `extrair_detalhes=True`, abre a página de cada livro
4. Os dados são salvos em CSV, JSON e SQLite
5. Uma análise resumida é exibida no terminal

---

## Estrutura de Pastas

```
13 - Web Scraping com Selenium/
│
├── README.md                          ← Você está aqui
├── requirements.txt                   ← Dependências Python
├── .env.example                       ← Variáveis de ambiente (modelo)
├── .gitignore                         ← Arquivos ignorados pelo Git
│
├── src/                               ← Código fonte organizado por módulo
│   ├── 01_introducao/
│   │   └── hello_selenium.py          ← Primeiro contato com o Selenium
│   ├── 02_configuracao/
│   │   └── configurar_driver.py       ← Configurações avançadas do driver
│   ├── 03_navegacao/
│   │   └── navegacao_basica.py        ← Navegar, voltar, avançar, rolar
│   ├── 04_localizadores/
│   │   └── localizadores.py           ← By.ID, CSS, XPath, CLASS_NAME, etc.
│   ├── 05_esperas/
│   │   └── esperas.py                 ← Implícita, explícita e fluente
│   ├── 06_interacao/
│   │   └── interacao_elementos.py     ← Clicar, digitar, ler atributos
│   ├── 07_formularios/
│   │   └── formularios.py             ← Select, checkbox, radio, submit
│   ├── 08_paginacao/
│   │   └── paginacao.py               ← Navegar por múltiplas páginas
│   ├── 09_conteudo_dinamico/
│   │   └── javascript_scraping.py     ← JS, AJAX, infinite scroll
│   ├── 10_iframes_alerts/
│   │   └── iframes_alerts.py          ← iFrames, alerts, confirm, prompt
│   ├── 11_multiplas_abas/
│   │   └── multiplas_abas.py          ← Gerenciar múltiplas abas
│   ├── 12_screenshots/
│   │   └── screenshots.py             ← Captura de tela e debug visual
│   ├── 13_armazenamento/
│   │   ├── salvar_csv.py              ← Salvar em CSV (nativo e pandas)
│   │   ├── salvar_json.py             ← Salvar em JSON com metadados
│   │   └── salvar_sqlite.py           ← Salvar em banco SQLite
│   ├── 14_boas_praticas/
│   │   ├── etica_scraping.py          ← robots.txt, pausas, ética
│   │   └── user_agents_proxies.py     ← Rotação de user-agents e proxies
│   └── 15_projeto_final/
│       ├── scraper.py                 ← Scraper completo e modular
│       └── main.py                    ← Ponto de entrada do projeto final
│
├── data/
│   ├── output/                        ← Dados extraídos (CSV, JSON, SQLite)
│   └── screenshots/                   ← Screenshots tiradas durante o scraping
│
├── tests/
│   └── test_scraper.py                ← Testes automatizados com pytest
│
└── docs/
    └── conceitos.md                   ← Cheat sheet de CSS, XPath e conceitos
```

---

## Tecnologias Utilizadas

| Tecnologia | Versão | Função |
|-----------|--------|--------|
| **Python** | 3.9+ | Linguagem principal |
| **Selenium** | 4.18+ | Automação do navegador Chrome |
| **WebDriver Manager** | 4.0+ | Download automático do ChromeDriver |
| **Pandas** | 2.2+ | Manipulação e exportação de dados |
| **Requests** | 2.31+ | Verificação de robots.txt |
| **BeautifulSoup4** | 4.12+ | Parsing de HTML (complemento) |
| **Fake UserAgent** | 1.4+ | Rotação de User-Agents |
| **Python-dotenv** | 1.0+ | Carregamento de variáveis de ambiente |
| **Pytest** | 8.1+ | Testes automatizados |
| **SQLite3** | built-in | Banco de dados local (sem instalação) |
| **Google Chrome** | Qualquer | Navegador controlado pelo Selenium |

---

## Pré-requisitos

Antes de começar, você precisa ter instalado:

1. **Python 3.9 ou superior**
   ```bash
   python --version
   ```

2. **Google Chrome** (qualquer versão recente)
   - O `webdriver-manager` baixa automaticamente o ChromeDriver compatível
   - Não precisa instalar o ChromeDriver manualmente!

3. **pip** (gerenciador de pacotes Python — já vem com o Python)
   ```bash
   pip --version
   ```

---

## Como Instalar

### 1. Clone o repositório

```bash
git clone https://github.com/Walterbiel/13-web-scraping-selenium.git
cd "13 - Web Scraping com Selenium"
```

### 2. Crie e ative um ambiente virtual (recomendado)

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux / macOS
python -m venv venv
source venv/bin/activate
```

> Ambiente virtual isola as dependências do projeto e evita conflitos com outros projetos Python.

### 3. Instale as dependências

```bash
pip install -r requirements.txt
```

### 4. Configure as variáveis de ambiente (opcional)

```bash
# Copia o arquivo modelo
cp .env.example .env

# Edite o .env conforme necessário
# (o projeto funciona com os valores padrão)
```

### 5. Verifique a instalação

```bash
python -c "from selenium import webdriver; print('Selenium OK')"
python -c "from webdriver_manager.chrome import ChromeDriverManager; print('WebDriverManager OK')"
```

---

## Como Executar

### Executar um módulo específico

Cada módulo pode ser executado individualmente para aprendizado:

```bash
# Módulo 01 — Primeiro contato com o Selenium
python src/01_introducao/hello_selenium.py

# Módulo 02 — Configurações do driver
python src/02_configuracao/configurar_driver.py

# Módulo 03 — Navegação básica
python src/03_navegacao/navegacao_basica.py

# Módulo 04 — Localizadores de elementos
python src/04_localizadores/localizadores.py

# Módulo 05 — Tipos de espera
python src/05_esperas/esperas.py

# Módulo 06 — Interação com elementos
python src/06_interacao/interacao_elementos.py

# Módulo 07 — Formulários e dropdowns
python src/07_formularios/formularios.py

# Módulo 08 — Paginação
python src/08_paginacao/paginacao.py

# Módulo 09 — Conteúdo dinâmico e JavaScript
python src/09_conteudo_dinamico/javascript_scraping.py

# Módulo 10 — iFrames e Alerts
python src/10_iframes_alerts/iframes_alerts.py

# Módulo 11 — Múltiplas abas
python src/11_multiplas_abas/multiplas_abas.py

# Módulo 12 — Screenshots
python src/12_screenshots/screenshots.py

# Módulo 13 — Armazenamento de dados
python src/13_armazenamento/salvar_csv.py
python src/13_armazenamento/salvar_json.py
python src/13_armazenamento/salvar_sqlite.py

# Módulo 14 — Boas práticas
python src/14_boas_praticas/etica_scraping.py
python src/14_boas_praticas/user_agents_proxies.py

# Módulo 15 — Projeto Final
python src/15_projeto_final/main.py
```

### Executar o projeto final

```bash
cd src/15_projeto_final
python main.py
```

**Saída esperada:**
```
============================================================
PROJETO FINAL — Web Scraping com Selenium
Books to Scrape — Scraper Completo
============================================================

Configuração:
  max_paginas: 3
  headless: True
  extrair_detalhes: False
  ...

14:32:05 [INFO] Iniciando scraping — 3 páginas
14:32:05 [INFO] Driver iniciado com sucesso!
14:32:07 [INFO] [1/3] https://books.toscrape.com/catalogue/page-1.html
14:32:08 [INFO]   → 20 livros extraídos da listagem
14:32:09 [INFO] [2/3] https://books.toscrape.com/catalogue/page-2.html
14:32:10 [INFO]   → 20 livros extraídos da listagem
14:32:11 [INFO] [3/3] https://books.toscrape.com/catalogue/page-3.html
14:32:12 [INFO]   → 20 livros extraídos da listagem

============================================================
ANÁLISE DOS DADOS COLETADOS
============================================================

  Total de livros: 60

  Análise de preços:
    Menor:  £10.36
    Maior:  £59.69
    Médio:  £35.12

  Distribuição por avaliação:
    ★★★★★: 12 livros
    ★★★★☆: 11 livros
    ...

  [✓] CSV salvo: data/output/livros_final.csv (60 linhas)
  [✓] JSON salvo: data/output/livros_final.json (60 registros)
  [✓] SQLite salvo: data/output/livros_final.db (60 inseridos)
```

---

## Módulos do Curso

### Módulo 01 — Introdução (`hello_selenium.py`)
Primeiro contato com o Selenium. Aprenda a:
- Criar e fechar um WebDriver
- Acessar uma URL com `driver.get()`
- Ler o título da página com `driver.title`
- Obter o HTML da página com `driver.page_source`

**Conceito chave:** O driver é o "controle remoto" do navegador.

---

### Módulo 02 — Configuração (`configurar_driver.py`)
Todas as opções de configuração do Chrome:
- Modo headless (sem interface gráfica)
- Configurações anti-detecção
- User-Agent personalizado
- Desabilitar imagens (mais rápido)
- Configuração de proxy

**Conceito chave:** Headless = mais rápido, mas mais detectável.

---

### Módulo 03 — Navegação (`navegacao_basica.py`)
Controle do navegador:
- `driver.get(url)` — navegar para URL
- `driver.back()` / `driver.forward()` — histórico
- `driver.refresh()` — recarregar página
- `driver.execute_script("window.scrollTo(...)")` — rolar página
- `driver.set_window_size()` — redimensionar janela

---

### Módulo 04 — Localizadores (`localizadores.py`)
As 7 formas de encontrar elementos HTML:

| Localizador | Exemplo | Quando usar |
|------------|---------|-------------|
| `By.ID` | `By.ID, "main"` | Quando o elemento tem id único |
| `By.CLASS_NAME` | `By.CLASS_NAME, "btn"` | Por classe CSS |
| `By.NAME` | `By.NAME, "email"` | Campos de formulário |
| `By.TAG_NAME` | `By.TAG_NAME, "h1"` | Por tag HTML |
| `By.LINK_TEXT` | `By.LINK_TEXT, "Entrar"` | Links por texto exato |
| `By.CSS_SELECTOR` | `By.CSS_SELECTOR, "div.card"` | Seletor CSS (versátil) |
| `By.XPATH` | `By.XPATH, "//div[@id='main']"` | Expressão XPath (mais poderoso) |

---

### Módulo 05 — Esperas (`esperas.py`)
Por que esperas são essenciais:

```
SEM ESPERA:          COM ESPERA EXPLÍCITA:
driver.get(url)      driver.get(url)
elemento = driver    wait = WebDriverWait(driver, 10)
  .find_element(...) elemento = wait.until(
  ↑ ERRO! Elemento      EC.presence_of_element_located(...)
  ainda carregando   )  ↑ OK! Aguarda até aparecer
```

**Regra de ouro:** Prefira sempre a **espera explícita** com `WebDriverWait`.

---

### Módulo 06 — Interação (`interacao_elementos.py`)
Como interagir com elementos:
- `.click()` — clicar em botões e links
- `.send_keys("texto")` — digitar em campos
- `.clear()` — limpar campos de texto
- `.text` — obter texto visível
- `.get_attribute("href")` — obter atributo HTML
- `ActionChains` — hover, duplo clique, drag&drop

---

### Módulo 07 — Formulários (`formularios.py`)
Elementos interativos de formulário:
- `Select` — dropdowns `<select>`
- Checkbox e radio button com `.is_selected()` e `.click()`
- Submissão com `Keys.RETURN` ou `.click()` no botão
- Leitura de placeholders e valores atuais

---

### Módulo 08 — Paginação (`paginacao.py`)
Duas estratégias para navegar entre páginas:

```python
# Estratégia 1: Clicar no botão "next"
while True:
    extrair_dados()
    try:
        botao_next = driver.find_element(By.CSS_SELECTOR, "li.next a")
        botao_next.click()
    except NoSuchElementException:
        break  # última página

# Estratégia 2: Construir URL
for pagina in range(1, max_paginas + 1):
    url = f"https://site.com/catalogue/page-{pagina}.html"
    driver.get(url)
    extrair_dados()
```

---

### Módulo 09 — Conteúdo Dinâmico (`javascript_scraping.py`)
JavaScript e conteúdo assíncrono:
- `driver.execute_script()` — executar JS no navegador
- Infinite scroll — rolar e aguardar novo conteúdo
- AJAX — aguardar resposta de requisições assíncronas
- Verificar `document.body.scrollHeight` para detectar novo conteúdo

---

### Módulo 10 — iFrames e Alerts (`iframes_alerts.py`)
Contextos alternativos do navegador:

```python
# iFrame: entrar e sair
driver.switch_to.frame(elemento_iframe)   # entra
driver.switch_to.default_content()        # sai

# Alert: lidar com popups JavaScript
alert = driver.switch_to.alert
print(alert.text)    # lê o texto
alert.accept()       # clica OK
alert.dismiss()      # clica Cancelar
alert.send_keys("x") # digita no prompt
```

---

### Módulo 11 — Múltiplas Abas (`multiplas_abas.py`)
Gerenciar várias abas:

```python
# Abre nova aba
driver.execute_script("window.open('https://...', '_blank');")

# Lista todas as abas
handles = driver.window_handles  # ['handle1', 'handle2', ...]

# Troca para outra aba
driver.switch_to.window(handles[-1])

# Fecha a aba atual
driver.close()
```

---

### Módulo 12 — Screenshots (`screenshots.py`)
Captura de tela:

```python
# Screenshot da janela visível
driver.save_screenshot("screenshot.png")

# Screenshot de elemento específico
elemento.screenshot("elemento.png")

# Screenshot como bytes (para processar na memória)
bytes_png = driver.get_screenshot_as_png()
```

**Uso para debug:** Tire screenshots antes/depois de ações problemáticas.

---

### Módulo 13 — Armazenamento (`salvar_*.py`)
Três formas de persistir dados:

```python
# CSV — simples e universal
import csv
with open("dados.csv", "w") as f:
    escritor = csv.DictWriter(f, fieldnames=campos)
    escritor.writeheader()
    escritor.writerows(lista_de_dicts)

# JSON — hierárquico e legível
import json
with open("dados.json", "w") as f:
    json.dump(dados, f, indent=4, ensure_ascii=False)

# SQLite — consultável com SQL
import sqlite3
conn = sqlite3.connect("dados.db")
conn.execute("INSERT INTO tabela VALUES (?, ?)", (valor1, valor2))
conn.commit()
```

---

### Módulo 14 — Boas Práticas (`etica_scraping.py`, `user_agents_proxies.py`)

**Checklist de scraping responsável:**
- [ ] Verificou o `robots.txt` do site?
- [ ] Leu os Termos de Uso?
- [ ] Adicionou pausas entre requisições?
- [ ] Usou um User-Agent identificável?
- [ ] Evitou sobrecarregar o servidor?
- [ ] Respeitou dados pessoais (LGPD)?

---

### Módulo 15 — Projeto Final (`scraper.py` + `main.py`)

Scraper completo com:
- ✅ Classe `BooksScraper` reutilizável
- ✅ Modelo de dados com `@dataclass`
- ✅ Tratamento de erros em cada nível
- ✅ Logging profissional
- ✅ Estatísticas de execução
- ✅ Exportação para CSV, JSON e SQLite
- ✅ Análise de dados inline

---

## Projeto Final

### Como rodar

```bash
cd src/15_projeto_final
python main.py
```

### Personalizações

```python
# Em main.py, altere o dicionário CONFIGURACAO:

CONFIGURACAO = {
    "max_paginas": 10,        # quantas páginas raspar (máx: 50)
    "headless": True,         # False = ver o navegador em ação
    "extrair_detalhes": True, # True = dados completos (mais lento)
    "pausa_min": 1.0,         # pausa mínima entre páginas
    "pausa_max": 2.5,         # pausa máxima (aleatório no intervalo)
}
```

### Arquivos gerados

Após a execução, você encontrará em `data/output/`:

| Arquivo | Formato | Conteúdo |
|---------|---------|---------|
| `livros_final.csv` | CSV | Todos os livros em planilha |
| `livros_final.json` | JSON | Livros + metadados da coleta |
| `livros_final.db` | SQLite | Banco de dados consultável via SQL |

---

## Como Testar

```bash
# Instala dependências de teste
pip install pytest

# Executa todos os testes
pytest tests/ -v

# Apenas testes rápidos (sem internet)
pytest tests/ -v -m "not integration"

# Com relatório de cobertura de código
pip install pytest-cov
pytest tests/ -v --cov=src --cov-report=term-missing
```

---

## Boas Práticas Aplicadas

| Prática | Como foi aplicada |
|---------|------------------|
| **Separação de responsabilidades** | Cada módulo tem uma função clara e única |
| **Código comentado** | Todo bloco relevante tem comentário pedagógico |
| **Tratamento de erros** | `try/except` em toda interação com o driver |
| **Esperas explícitas** | `WebDriverWait` em vez de `time.sleep()` fixo |
| **Pausa entre requisições** | `random.uniform()` simula comportamento humano |
| **Modo headless configurável** | Parâmetro `headless=True/False` |
| **Modelos de dados** | `@dataclass` para estrutura clara e tipada |
| **Logging** | `logging` em vez de `print()` no projeto final |
| **Context manager** | `try/finally` garante `driver.quit()` sempre |
| **Verificação de robots.txt** | Módulo dedicado para checagem ética |
| **.gitignore** | Dados gerados e credenciais não vão ao Git |
| **requirements.txt** | Versões pinadas para reprodutibilidade |

---

## Possíveis Melhorias

- [ ] **Scrapy Spider** — reescrever usando Scrapy para scraping em escala
- [ ] **Playwright** — migrar para Playwright (mais moderno e rápido)
- [ ] **Banco de dados externo** — PostgreSQL ou MySQL em vez de SQLite
- [ ] **Pipeline de dados** — integrar com Airflow ou Prefect
- [ ] **Docker** — containerizar para rodar em qualquer ambiente
- [ ] **Dashboard** — visualizar os dados com Streamlit ou Metabase
- [ ] **API REST** — expor os dados coletados via FastAPI
- [ ] **Testes de integração completos** — cobertura 100%
- [ ] **Notificações** — alertar via e-mail/Slack quando scraping terminar
- [ ] **Scraping agendado** — rodar automaticamente com cron ou APScheduler
- [ ] **Retry automático** — retentar falhas com backoff exponencial
- [ ] **Múltiplos sites** — tornar o scraper genérico para diferentes fontes

---

## Autor

**Walter Gonzaga**

| Canal | Link |
|-------|------|
| YouTube | [@gonzagadosdados](https://www.youtube.com/@gonzagadosdados) |
| Instagram | [@walter.codadados](https://www.instagram.com/walter.codadados) |
| LinkedIn | [walter-gonzaga](https://www.linkedin.com/in/walter-gonzaga) |
| GitHub | [Walterbiel](https://github.com/Walterbiel) |

---

> Feito com dedicação para a comunidade de dados brasileira.
> Se este projeto te ajudou, deixa uma ⭐ no repositório!
