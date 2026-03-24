# ==============================================================
# Módulo 15 — scraper.py
# Projeto Final: Scraper completo do site Books to Scrape
#
# Este scraper aplica TUDO que foi ensinado nos módulos anteriores:
# ✓ Configuração do driver com opções avançadas
# ✓ Esperas explícitas com WebDriverWait
# ✓ Paginação automática
# ✓ Extração de dados da listagem E dos detalhes de cada livro
# ✓ Tratamento de erros robusto
# ✓ Pausas respeitosas entre requisições
# ✓ Salvamento em CSV, JSON e SQLite
# ✓ Log detalhado de progresso
# ✓ Boas práticas aplicadas
#
# Execute: python src/15_projeto_final/main.py
# ==============================================================

import time
import random
import logging
from dataclasses import dataclass, field, asdict
from typing import List, Optional
from pathlib import Path

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import (
    TimeoutException,
    NoSuchElementException,
    WebDriverException,
)
from webdriver_manager.chrome import ChromeDriverManager


# ============================================================
# CONFIGURAÇÃO DO LOGGING
# ============================================================
# Logging: sistema de registro de eventos do programa
# Mais profissional que print() — permite filtrar por nível,
# salvar em arquivo e desativar facilmente

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
    handlers=[
        logging.StreamHandler(),  # exibe no terminal
        # Para salvar em arquivo, adicione:
        # logging.FileHandler("data/output/scraper.log")
    ]
)
logger = logging.getLogger(__name__)


# ============================================================
# MODELO DE DADOS
# ============================================================
@dataclass
class Livro:
    """
    Representa os dados de um livro extraído do site.

    @dataclass: decorator que gera automaticamente __init__, __repr__, etc.
    field(default=...): define valor padrão para campos opcionais
    """
    # Dados da listagem (página principal)
    titulo: str = ""
    preco: str = ""
    preco_numerico: float = 0.0
    avaliacao_estrelas: int = 0
    disponibilidade: str = ""
    url_livro: str = ""

    # Dados dos detalhes (página individual do livro)
    descricao: str = ""
    isbn: str = ""
    tipo: str = ""
    preco_sem_impostos: str = ""
    preco_com_impostos: str = ""
    quantidade_estoque: str = ""
    num_avaliacoes: str = ""

    # Metadados da coleta
    pagina_origem: int = 0
    categoria: str = ""

    def to_dict(self) -> dict:
        """Converte o livro para dicionário (para salvar em CSV/JSON)."""
        return asdict(self)


# ============================================================
# CLASSE PRINCIPAL DO SCRAPER
# ============================================================
class BooksScraper:
    """
    Scraper completo para o site books.toscrape.com.

    Uso básico:
        scraper = BooksScraper(max_paginas=5, headless=True)
        livros = scraper.executar()
        scraper.salvar_csv(livros)
    """

    URL_BASE = "https://books.toscrape.com"
    URL_CATALOGO = "https://books.toscrape.com/catalogue/page-{}.html"

    def __init__(
        self,
        max_paginas: int = 3,
        headless: bool = True,
        timeout: int = 10,
        pausa_min: float = 0.5,
        pausa_max: float = 1.5,
        extrair_detalhes: bool = False,
    ):
        """
        Inicializa o scraper com as configurações desejadas.

        Parâmetros:
            max_paginas:       número máximo de páginas a raspar
            headless:          True = sem interface gráfica
            timeout:           timeout em segundos para esperas
            pausa_min:         pausa mínima entre páginas (segundos)
            pausa_max:         pausa máxima entre páginas (segundos)
            extrair_detalhes:  True = abre cada livro para mais dados
                               (mais lento, mas dados mais completos)
        """
        self.max_paginas = max_paginas
        self.headless = headless
        self.timeout = timeout
        self.pausa_min = pausa_min
        self.pausa_max = pausa_max
        self.extrair_detalhes = extrair_detalhes

        # Driver será criado quando o scraper iniciar
        self.driver: Optional[webdriver.Chrome] = None
        self.espera: Optional[WebDriverWait] = None

        # Estatísticas de execução
        self.stats = {
            "paginas_processadas": 0,
            "livros_extraidos": 0,
            "erros": 0,
        }

    # --------------------------------------------------------
    # SETUP E TEARDOWN
    # --------------------------------------------------------
    def _criar_driver(self) -> webdriver.Chrome:
        """Cria e configura o WebDriver."""
        opcoes = Options()

        if self.headless:
            opcoes.add_argument("--headless=new")
            opcoes.add_argument("--no-sandbox")
            opcoes.add_argument("--disable-dev-shm-usage")

        opcoes.add_argument("--window-size=1280,900")
        opcoes.add_argument(
            "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
        )
        opcoes.add_experimental_option("excludeSwitches", ["enable-automation"])
        opcoes.add_experimental_option("useAutomationExtension", False)

        servico = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=servico, options=opcoes)
        return driver

    def iniciar(self):
        """Inicia o driver e configura o WebDriverWait."""
        logger.info("Iniciando driver do navegador...")
        self.driver = self._criar_driver()
        self.espera = WebDriverWait(self.driver, self.timeout)
        logger.info("Driver iniciado com sucesso!")

    def encerrar(self):
        """Fecha o driver e libera recursos."""
        if self.driver:
            self.driver.quit()
            logger.info("Driver encerrado.")

    # --------------------------------------------------------
    # EXTRAÇÃO DE DADOS
    # --------------------------------------------------------
    def _pausa(self):
        """Pausa aleatória respeitosa entre requisições."""
        tempo = random.uniform(self.pausa_min, self.pausa_max)
        time.sleep(tempo)

    def _extrair_avaliacao(self, artigo) -> int:
        """Converte a classe CSS da avaliação para número (1-5)."""
        mapa = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}
        try:
            classe = artigo.find_element(
                By.CSS_SELECTOR, "p.star-rating"
            ).get_attribute("class")
            palavra = classe.split()[-1]
            return mapa.get(palavra, 0)
        except NoSuchElementException:
            return 0

    def _extrair_preco_numerico(self, preco_str: str) -> float:
        """Converte string de preço para float."""
        try:
            return float(preco_str.replace("£", "").strip())
        except ValueError:
            return 0.0

    def extrair_livros_da_pagina(self, num_pagina: int) -> List[Livro]:
        """
        Extrai todos os livros de uma única página da listagem.

        Parâmetros:
            num_pagina: número da página atual (para metadados)

        Retorna:
            Lista de objetos Livro com dados básicos da listagem
        """
        livros = []

        try:
            # Aguarda os artigos de livros aparecerem
            artigos = self.espera.until(
                EC.presence_of_all_elements_located(
                    (By.CSS_SELECTOR, "article.product_pod")
                )
            )
        except TimeoutException:
            logger.error(f"Timeout na página {num_pagina}")
            self.stats["erros"] += 1
            return []

        for artigo in artigos:
            try:
                livro = Livro()

                # Título (atributo title do link, pois texto é truncado)
                livro.titulo = artigo.find_element(
                    By.CSS_SELECTOR, "h3 a"
                ).get_attribute("title")

                # Preço como texto
                livro.preco = artigo.find_element(
                    By.CLASS_NAME, "price_color"
                ).text

                # Preço como número (para ordenação/filtragem)
                livro.preco_numerico = self._extrair_preco_numerico(livro.preco)

                # Avaliação em estrelas (1-5)
                livro.avaliacao_estrelas = self._extrair_avaliacao(artigo)

                # Disponibilidade (In stock / Out of stock)
                livro.disponibilidade = artigo.find_element(
                    By.CLASS_NAME, "availability"
                ).text.strip()

                # URL da página de detalhes do livro
                href = artigo.find_element(
                    By.CSS_SELECTOR, "h3 a"
                ).get_attribute("href")
                livro.url_livro = href

                # Metadados
                livro.pagina_origem = num_pagina

                livros.append(livro)

            except NoSuchElementException as e:
                logger.warning(f"Elemento não encontrado: {e}")
                self.stats["erros"] += 1
                continue

        return livros

    def extrair_detalhes_livro(self, livro: Livro) -> Livro:
        """
        Acessa a página de detalhes de um livro e extrai dados adicionais.

        Abre a URL do livro, extrai descrição, ISBN, tipo, preços e
        número de avaliações, depois volta para a página anterior.

        Parâmetros:
            livro: objeto Livro com url_livro preenchido

        Retorna:
            O mesmo objeto Livro com campos extras preenchidos
        """
        if not livro.url_livro:
            return livro

        try:
            self.driver.get(livro.url_livro)
            self.espera.until(
                EC.presence_of_element_located((By.CLASS_NAME, "product_main"))
            )

            # Descrição do livro
            try:
                desc_elementos = self.driver.find_elements(
                    By.CSS_SELECTOR, "#product_description ~ p"
                )
                if desc_elementos:
                    livro.descricao = desc_elementos[0].text
            except NoSuchElementException:
                pass

            # Tabela de informações do produto
            try:
                linhas_tabela = self.driver.find_elements(
                    By.CSS_SELECTOR, "table.table tr"
                )
                for linha in linhas_tabela:
                    celulas = linha.find_elements(By.TAG_NAME, "td")
                    cabecalho = linha.find_elements(By.TAG_NAME, "th")
                    if len(celulas) >= 1 and cabecalho:
                        chave = cabecalho[0].text.strip()
                        valor = celulas[0].text.strip()
                        # Mapeia as chaves da tabela para atributos do objeto
                        if chave == "UPC":
                            livro.isbn = valor
                        elif chave == "Product Type":
                            livro.tipo = valor
                        elif chave == "Price (excl. tax)":
                            livro.preco_sem_impostos = valor
                        elif chave == "Price (incl. tax)":
                            livro.preco_com_impostos = valor
                        elif chave == "Availability":
                            livro.quantidade_estoque = valor
                        elif chave == "Number of reviews":
                            livro.num_avaliacoes = valor
            except Exception:
                pass

            self._pausa()

        except (TimeoutException, WebDriverException) as e:
            logger.warning(f"Erro ao extrair detalhes de '{livro.titulo}': {e}")
            self.stats["erros"] += 1

        return livro

    # --------------------------------------------------------
    # EXECUÇÃO PRINCIPAL
    # --------------------------------------------------------
    def executar(self) -> List[Livro]:
        """
        Executa o scraping completo.

        Fluxo:
        1. Para cada página (1 até max_paginas)
        2. Extrai livros da listagem
        3. Se extrair_detalhes=True, acessa cada livro individualmente
        4. Aguarda entre as páginas
        5. Para se não encontrar botão "next"

        Retorna:
            Lista completa de objetos Livro com todos os dados
        """
        todos_os_livros: List[Livro] = []

        logger.info(f"Iniciando scraping — {self.max_paginas} páginas")
        logger.info(f"Modo headless: {self.headless}")
        logger.info(f"Detalhes: {self.extrair_detalhes}")
        logger.info("-" * 50)

        try:
            self.iniciar()

            for num_pagina in range(1, self.max_paginas + 1):
                url = self.URL_CATALOGO.format(num_pagina)
                logger.info(f"[{num_pagina}/{self.max_paginas}] {url}")

                # Navega para a página
                try:
                    self.driver.get(url)
                except WebDriverException as e:
                    logger.error(f"Erro ao acessar página {num_pagina}: {e}")
                    self.stats["erros"] += 1
                    continue

                # Extrai livros da listagem
                livros_pagina = self.extrair_livros_da_pagina(num_pagina)
                logger.info(f"  → {len(livros_pagina)} livros extraídos da listagem")

                # Extrai detalhes de cada livro (opcional)
                if self.extrair_detalhes:
                    logger.info(f"  → Extraindo detalhes de {len(livros_pagina)} livros...")
                    for i, livro in enumerate(livros_pagina):
                        livro = self.extrair_detalhes_livro(livro)
                        if (i + 1) % 5 == 0:
                            logger.info(f"     Detalhes: {i+1}/{len(livros_pagina)}")

                    # Volta para a página de listagem após extrair detalhes
                    self.driver.get(url)
                    self.espera.until(
                        EC.presence_of_element_located((By.CLASS_NAME, "product_pod"))
                    )

                # Adiciona os livros desta página ao total
                todos_os_livros.extend(livros_pagina)
                self.stats["paginas_processadas"] += 1
                self.stats["livros_extraidos"] += len(livros_pagina)

                # Verifica se existe próxima página
                try:
                    self.driver.find_element(By.CSS_SELECTOR, "li.next a")
                except NoSuchElementException:
                    logger.info("  → Última página alcançada.")
                    break

                # Pausa respeitosa antes da próxima página
                self._pausa()

        finally:
            self.encerrar()

        # Exibe estatísticas finais
        logger.info("=" * 50)
        logger.info("SCRAPING CONCLUÍDO!")
        logger.info(f"  Páginas processadas: {self.stats['paginas_processadas']}")
        logger.info(f"  Livros extraídos:    {self.stats['livros_extraidos']}")
        logger.info(f"  Erros encontrados:   {self.stats['erros']}")
        logger.info("=" * 50)

        return todos_os_livros
