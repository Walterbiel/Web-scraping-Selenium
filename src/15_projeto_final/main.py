# ==============================================================
# Módulo 15 — main.py
# Ponto de entrada do projeto final.
# Orquestra o scraping, salvamento e exibição dos dados.
#
# Execute: python src/15_projeto_final/main.py
# ==============================================================

import csv
import json
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import List

from scraper import BooksScraper, Livro

# Diretório de saída
OUTPUT_DIR = Path("data/output")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# ============================================================
# FUNÇÕES DE SALVAMENTO
# ============================================================

def salvar_csv(livros: List[Livro], nome: str = "livros_final.csv"):
    """Salva lista de livros em CSV."""
    caminho = OUTPUT_DIR / nome
    if not livros:
        print("  [!] Nenhum dado para salvar em CSV")
        return

    campos = list(livros[0].to_dict().keys())

    with open(caminho, "w", newline="", encoding="utf-8-sig") as f:
        escritor = csv.DictWriter(f, fieldnames=campos)
        escritor.writeheader()
        for livro in livros:
            escritor.writerow(livro.to_dict())

    print(f"  [✓] CSV salvo: {caminho} ({len(livros)} linhas)")


def salvar_json(livros: List[Livro], nome: str = "livros_final.json"):
    """Salva lista de livros em JSON com metadados."""
    caminho = OUTPUT_DIR / nome

    dados = {
        "metadata": {
            "coletado_em": datetime.now().isoformat(),
            "total": len(livros),
            "fonte": "https://books.toscrape.com",
        },
        "livros": [livro.to_dict() for livro in livros],
    }

    with open(caminho, "w", encoding="utf-8") as f:
        json.dump(dados, f, indent=2, ensure_ascii=False)

    print(f"  [✓] JSON salvo: {caminho} ({len(livros)} registros)")


def salvar_sqlite(livros: List[Livro], nome: str = "livros_final.db"):
    """Salva lista de livros em SQLite."""
    caminho = OUTPUT_DIR / nome
    conn = sqlite3.connect(str(caminho))
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS livros (
            id                 INTEGER PRIMARY KEY AUTOINCREMENT,
            titulo             TEXT,
            preco              TEXT,
            preco_numerico     REAL,
            avaliacao_estrelas INTEGER,
            disponibilidade    TEXT,
            url_livro          TEXT,
            descricao          TEXT,
            isbn               TEXT,
            tipo               TEXT,
            pagina_origem      INTEGER,
            coletado_em        TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(titulo)
        )
    """)

    inseridos = 0
    for livro in livros:
        d = livro.to_dict()
        try:
            cursor.execute("""
                INSERT OR IGNORE INTO livros
                    (titulo, preco, preco_numerico, avaliacao_estrelas,
                     disponibilidade, url_livro, descricao, isbn, tipo, pagina_origem)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                d["titulo"], d["preco"], d["preco_numerico"],
                d["avaliacao_estrelas"], d["disponibilidade"], d["url_livro"],
                d["descricao"], d["isbn"], d["tipo"], d["pagina_origem"],
            ))
            if cursor.rowcount > 0:
                inseridos += 1
        except sqlite3.Error:
            pass

    conn.commit()
    conn.close()
    print(f"  [✓] SQLite salvo: {caminho} ({inseridos} inseridos)")


# ============================================================
# ANÁLISE DOS DADOS
# ============================================================

def analisar_dados(livros: List[Livro]):
    """Exibe análise resumida dos dados coletados."""
    if not livros:
        print("  Nenhum dado para analisar.")
        return

    print("\n" + "=" * 60)
    print("ANÁLISE DOS DADOS COLETADOS")
    print("=" * 60)

    total = len(livros)
    print(f"\n  Total de livros: {total}")

    # Preços
    precos = [l.preco_numerico for l in livros if l.preco_numerico > 0]
    if precos:
        print(f"\n  Análise de preços:")
        print(f"    Menor:  £{min(precos):.2f}")
        print(f"    Maior:  £{max(precos):.2f}")
        print(f"    Médio:  £{sum(precos)/len(precos):.2f}")

    # Avaliações
    print(f"\n  Distribuição por avaliação:")
    for estrelas in range(5, 0, -1):
        count = sum(1 for l in livros if l.avaliacao_estrelas == estrelas)
        barra = "█" * count
        print(f"    {'★' * estrelas}: {count:3d} livros  {barra[:30]}")

    # Disponibilidade
    in_stock = sum(1 for l in livros if "In stock" in l.disponibilidade)
    print(f"\n  Disponibilidade:")
    print(f"    Em estoque:    {in_stock}")
    print(f"    Fora de estoque: {total - in_stock}")

    # Top 5 mais baratos
    mais_baratos = sorted(
        [l for l in livros if l.preco_numerico > 0],
        key=lambda x: x.preco_numerico
    )[:5]

    print(f"\n  Top 5 mais baratos:")
    for i, livro in enumerate(mais_baratos, 1):
        print(f"    {i}. {livro.preco} — {livro.titulo[:45]}")

    # Top 5 mais bem avaliados
    melhor_avaliados = sorted(
        livros, key=lambda x: (-x.avaliacao_estrelas, x.preco_numerico)
    )[:5]

    print(f"\n  Top 5 mais bem avaliados:")
    for i, livro in enumerate(melhor_avaliados, 1):
        estrelas = "★" * livro.avaliacao_estrelas
        print(f"    {i}. {estrelas} — {livro.titulo[:40]} ({livro.preco})")


# ============================================================
# PONTO DE ENTRADA
# ============================================================

def main():
    print("=" * 60)
    print("PROJETO FINAL — Web Scraping com Selenium")
    print("Books to Scrape — Scraper Completo")
    print("=" * 60)

    # --------------------------------------------------------
    # CONFIGURAÇÃO
    # --------------------------------------------------------
    # Altere os parâmetros conforme necessário:
    # - max_paginas: 3 páginas = 60 livros (cada página tem 20)
    # - extrair_detalhes: False para ser mais rápido
    # - headless: True para rodar sem janela do navegador
    CONFIGURACAO = {
        "max_paginas": 3,
        "headless": True,
        "extrair_detalhes": False,  # Mude para True para dados completos
        "pausa_min": 0.5,
        "pausa_max": 1.2,
    }

    print(f"\nConfiguração:")
    for chave, valor in CONFIGURACAO.items():
        print(f"  {chave}: {valor}")

    # --------------------------------------------------------
    # EXECUÇÃO DO SCRAPING
    # --------------------------------------------------------
    print("\nIniciando scraping...")
    scraper = BooksScraper(**CONFIGURACAO)

    # Executa e recebe a lista de livros
    livros = scraper.executar()

    if not livros:
        print("[!] Nenhum livro extraído. Verifique a conexão e tente novamente.")
        return

    # --------------------------------------------------------
    # ANÁLISE DOS DADOS
    # --------------------------------------------------------
    analisar_dados(livros)

    # --------------------------------------------------------
    # SALVAMENTO DOS DADOS
    # --------------------------------------------------------
    print("\n" + "=" * 60)
    print("SALVANDO DADOS")
    print("=" * 60)

    salvar_csv(livros)
    salvar_json(livros)
    salvar_sqlite(livros)

    print(f"\n[✓] Todos os arquivos salvos em: {OUTPUT_DIR.absolute()}")
    print("[✓] Projeto final concluído com sucesso!")


if __name__ == "__main__":
    main()
