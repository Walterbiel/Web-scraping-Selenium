# ==============================================================
# Módulo 13a — salvar_csv.py
# Objetivo: Demonstrar como salvar dados de scraping em CSV.
#
# CSV (Comma-Separated Values) é o formato mais simples e
# universal para dados tabulares. Abre em Excel, Google Sheets
# e qualquer linguagem de programação.
#
# Execute: python src/13_armazenamento/salvar_csv.py
# ==============================================================

import csv
import pandas as pd
from pathlib import Path
from typing import List, Dict
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

# Diretório de saída dos dados
OUTPUT_DIR = Path("data/output")


def criar_driver():
    opcoes = Options()
    opcoes.add_argument("--headless=new")
    opcoes.add_argument("--no-sandbox")
    opcoes.add_argument("--window-size=1280,800")
    servico = Service(ChromeDriverManager().install())
    return webdriver.Chrome(service=servico, options=opcoes)


def extrair_livros(driver: webdriver.Chrome, max_paginas: int = 3) -> List[Dict]:
    """
    Extrai livros do site de exemplo (3 páginas).
    Retorna lista de dicionários com dados dos livros.
    """
    todos_livros = []
    espera = WebDriverWait(driver, 10)

    for num_pagina in range(1, max_paginas + 1):
        url = f"https://books.toscrape.com/catalogue/page-{num_pagina}.html"
        driver.get(url)

        espera.until(EC.presence_of_all_elements_located(
            (By.CSS_SELECTOR, "article.product_pod")
        ))

        artigos = driver.find_elements(By.CSS_SELECTOR, "article.product_pod")

        for artigo in artigos:
            titulo = artigo.find_element(By.CSS_SELECTOR, "h3 a").get_attribute("title")
            preco = artigo.find_element(By.CLASS_NAME, "price_color").text
            estrelas_classe = artigo.find_element(By.CSS_SELECTOR, "p.star-rating").get_attribute("class")
            palavra = estrelas_classe.split()[-1]
            mapa = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}
            avaliacao = mapa.get(palavra, 0)
            disponibilidade = artigo.find_element(By.CLASS_NAME, "availability").text.strip()

            todos_livros.append({
                "titulo": titulo,
                "preco": preco,
                "avaliacao_estrelas": avaliacao,
                "disponibilidade": disponibilidade,
                "pagina": num_pagina,
            })

        print(f"  Página {num_pagina}: {len(artigos)} livros extraídos")

    return todos_livros


def salvar_csv_nativo(livros: List[Dict], nome_arquivo: str = "livros_csv_nativo.csv"):
    """
    Salva dados em CSV usando o módulo csv nativo do Python.

    Quando usar:
    - Quando não quer dependência do pandas
    - Para scripts simples e leves
    - Quando tem controle total sobre o formato

    Parâmetros:
        livros: lista de dicionários com os dados
        nome_arquivo: nome do arquivo de saída
    """
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    caminho = OUTPUT_DIR / nome_arquivo

    # Obtém as colunas a partir das chaves do primeiro dicionário
    # (assume que todos os dicionários têm as mesmas chaves)
    colunas = livros[0].keys() if livros else []

    # Abre o arquivo para escrita
    # newline='' evita linhas em branco extras no Windows
    # encoding='utf-8-sig' adiciona BOM para compatibilidade com Excel
    with open(caminho, "w", newline="", encoding="utf-8-sig") as arquivo:

        # DictWriter escreve dicionários como linhas CSV
        # fieldnames: define a ordem das colunas
        escritor = csv.DictWriter(arquivo, fieldnames=colunas)

        # writeheader() escreve a linha do cabeçalho (nomes das colunas)
        escritor.writeheader()

        # writerows() escreve todos os dicionários de uma vez
        escritor.writerows(livros)

    print(f"  [✓] CSV nativo salvo: {caminho}")
    print(f"  Linhas: {len(livros)} | Colunas: {list(colunas)}")


def salvar_csv_pandas(livros: List[Dict], nome_arquivo: str = "livros_pandas.csv"):
    """
    Salva dados em CSV usando pandas DataFrame.

    Quando usar:
    - Quando já está usando pandas para manipular dados
    - Quando quer mais opções de formatação
    - Quando quer fazer transformações antes de salvar

    Parâmetros:
        livros: lista de dicionários com os dados
        nome_arquivo: nome do arquivo de saída
    """
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    caminho = OUTPUT_DIR / nome_arquivo

    # Cria um DataFrame a partir da lista de dicionários
    # Cada dicionário vira uma linha, as chaves viram colunas
    df = pd.DataFrame(livros)

    # --- Transformações opcionais antes de salvar ---

    # Remove o símbolo de libra (£) do preço e converte para float
    df["preco_numerico"] = (
        df["preco"]
        .str.replace("£", "", regex=False)  # remove o £
        .astype(float)                        # converte para número
    )

    # Ordena pelo preço (do mais barato ao mais caro)
    df = df.sort_values("preco_numerico")

    # Exibe informações do DataFrame
    print(f"\n  DataFrame criado:")
    print(f"  Shape: {df.shape} (linhas x colunas)")
    print(f"  Colunas: {list(df.columns)}")
    print(f"\n  Estatísticas dos preços:")
    print(f"  Menor preço:  £{df['preco_numerico'].min():.2f}")
    print(f"  Maior preço:  £{df['preco_numerico'].max():.2f}")
    print(f"  Preço médio:  £{df['preco_numerico'].mean():.2f}")

    # to_csv(): salva o DataFrame como CSV
    # index=False: não salva o índice numérico (0, 1, 2...) como coluna
    # encoding='utf-8-sig': compatível com Excel
    df.to_csv(caminho, index=False, encoding="utf-8-sig")

    print(f"\n  [✓] CSV pandas salvo: {caminho}")

    # Salva também como Excel (bônus!)
    caminho_excel = OUTPUT_DIR / nome_arquivo.replace(".csv", ".xlsx")
    df.to_excel(caminho_excel, index=False, sheet_name="Livros")
    print(f"  [✓] Excel salvo: {caminho_excel}")


def carregar_e_verificar_csv(nome_arquivo: str):
    """Carrega um CSV salvo e exibe as primeiras linhas para verificação."""
    caminho = OUTPUT_DIR / nome_arquivo

    if not caminho.exists():
        print(f"  [!] Arquivo não encontrado: {caminho}")
        return

    df = pd.read_csv(caminho, encoding="utf-8-sig")
    print(f"\n  Verificando: {nome_arquivo}")
    print(f"  Shape: {df.shape}")
    print(df.head(3).to_string())


def main():
    print("=" * 60)
    print("MÓDULO 13a — Salvar em CSV")
    print("=" * 60)

    print("\n[1] Extraindo dados do site...")
    driver = criar_driver()
    try:
        livros = extrair_livros(driver, max_paginas=2)
    finally:
        driver.quit()

    print(f"\nTotal extraído: {len(livros)} livros")

    print("\n[2] Salvando com CSV nativo...")
    salvar_csv_nativo(livros)

    print("\n[3] Salvando com pandas...")
    salvar_csv_pandas(livros)

    print("\n[4] Verificando arquivos salvos...")
    carregar_e_verificar_csv("livros_csv_nativo.csv")

    print("\n[✓] Módulo CSV concluído!")


if __name__ == "__main__":
    main()
