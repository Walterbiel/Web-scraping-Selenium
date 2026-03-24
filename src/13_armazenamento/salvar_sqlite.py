# ==============================================================
# Módulo 13c — salvar_sqlite.py
# Objetivo: Demonstrar como salvar dados de scraping em SQLite.
#
# SQLite é um banco de dados relacional que fica em um único
# arquivo .db. Não precisa de servidor — vem embutido no Python!
#
# Ideal para:
# - Dados que você vai consultar depois
# - Evitar duplicatas (usando chaves primárias)
# - Queries SQL sobre os dados coletados
# - Projetos médios sem necessidade de banco externo
#
# Execute: python src/13_armazenamento/salvar_sqlite.py
# ==============================================================

import sqlite3
from pathlib import Path
from typing import List, Dict

OUTPUT_DIR = Path("data/output")


def criar_banco_e_tabela(nome_banco: str = "livros.db") -> sqlite3.Connection:
    """
    Cria o banco de dados SQLite e a tabela de livros.

    Se o banco já existir, apenas abre a conexão.
    Se a tabela já existir, não recria (IF NOT EXISTS).

    Retorna:
        Connection: conexão ativa com o banco de dados
    """
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    caminho = OUTPUT_DIR / nome_banco

    # sqlite3.connect() cria o arquivo .db se não existir
    # e retorna uma conexão
    conn = sqlite3.connect(str(caminho))

    # cursor: objeto usado para executar comandos SQL
    cursor = conn.cursor()

    # Cria a tabela (apenas se não existir ainda)
    # INTEGER PRIMARY KEY AUTOINCREMENT: id único gerado automaticamente
    # UNIQUE(titulo): garante que não haverá duplicatas por título
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS livros (
            id                INTEGER PRIMARY KEY AUTOINCREMENT,
            titulo            TEXT NOT NULL,
            preco             TEXT,
            preco_numerico    REAL,
            avaliacao_estrelas INTEGER,
            disponibilidade   TEXT,
            pagina_origem     INTEGER,
            coletado_em       TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(titulo)
        )
    """)

    # Confirma a criação da tabela no banco
    conn.commit()

    print(f"  [✓] Banco criado/aberto: {caminho}")
    return conn


def inserir_livros(conn: sqlite3.Connection, livros: List[Dict]):
    """
    Insere uma lista de livros no banco de dados.

    Usa INSERT OR IGNORE para evitar duplicatas
    (ignora silenciosamente se o título já existir).

    Parâmetros:
        conn: conexão ativa com o banco
        livros: lista de dicionários com os dados
    """
    cursor = conn.cursor()

    # Contador para rastrear quantos foram inseridos
    inseridos = 0
    ignorados = 0

    for livro in livros:
        # Remove o símbolo £ e converte para float
        preco_str = livro.get("preco", "£0.00")
        try:
            preco_num = float(preco_str.replace("£", "").strip())
        except ValueError:
            preco_num = 0.0

        try:
            # INSERT OR IGNORE: insere o registro
            # Se a UNIQUE constraint falhar (título duplicado), ignora
            cursor.execute("""
                INSERT OR IGNORE INTO livros
                    (titulo, preco, preco_numerico, avaliacao_estrelas,
                     disponibilidade, pagina_origem)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                livro.get("titulo"),          # ?1
                livro.get("preco"),           # ?2
                preco_num,                    # ?3
                livro.get("avaliacao_estrelas", 0),  # ?4
                livro.get("disponibilidade"), # ?5
                livro.get("pagina", 1),       # ?6
            ))

            if cursor.rowcount > 0:
                inseridos += 1
            else:
                ignorados += 1

        except sqlite3.Error as e:
            print(f"  [!] Erro ao inserir '{livro.get('titulo', '?')}': {e}")

    # commit() confirma todas as inserções no banco
    conn.commit()
    print(f"  [✓] Inseridos: {inseridos} | Ignorados (duplicatas): {ignorados}")


def consultar_livros(conn: sqlite3.Connection):
    """
    Demonstra consultas SQL comuns nos dados coletados.
    """
    cursor = conn.cursor()

    print("\n  --- Consultas no banco ---")

    # Conta total de livros
    cursor.execute("SELECT COUNT(*) FROM livros")
    total = cursor.fetchone()[0]
    print(f"  Total de livros: {total}")

    # Livros mais baratos
    print("\n  5 livros mais baratos:")
    cursor.execute("""
        SELECT titulo, preco, avaliacao_estrelas
        FROM livros
        ORDER BY preco_numerico ASC
        LIMIT 5
    """)
    for linha in cursor.fetchall():
        print(f"    £ | {linha[1]} | {linha[0][:45]}")

    # Média de preço
    cursor.execute("SELECT ROUND(AVG(preco_numerico), 2) FROM livros")
    media = cursor.fetchone()[0]
    print(f"\n  Preço médio: £{media}")

    # Livros por avaliação
    print("\n  Distribuição por avaliação:")
    cursor.execute("""
        SELECT avaliacao_estrelas, COUNT(*) as quantidade
        FROM livros
        GROUP BY avaliacao_estrelas
        ORDER BY avaliacao_estrelas DESC
    """)
    for estrelas, qtd in cursor.fetchall():
        barra = "★" * estrelas + "☆" * (5 - estrelas)
        print(f"    {barra}: {qtd} livros")


def demonstrar_sqlite():
    """Demonstra todas as operações com SQLite."""
    print("=" * 60)
    print("MÓDULO 13c — Salvar em SQLite")
    print("=" * 60)

    # Dados de exemplo
    livros_exemplo = [
        {"titulo": "A Light in the Attic", "preco": "£51.77", "avaliacao_estrelas": 3, "disponibilidade": "In stock", "pagina": 1},
        {"titulo": "Tipping the Velvet", "preco": "£53.74", "avaliacao_estrelas": 1, "disponibilidade": "In stock", "pagina": 1},
        {"titulo": "Soumission", "preco": "£50.10", "avaliacao_estrelas": 1, "disponibilidade": "In stock", "pagina": 1},
        {"titulo": "Sharp Objects", "preco": "£47.82", "avaliacao_estrelas": 4, "disponibilidade": "In stock", "pagina": 1},
        {"titulo": "Sapiens: A Brief History of Humankind", "preco": "£54.23", "avaliacao_estrelas": 5, "disponibilidade": "In stock", "pagina": 1},
        {"titulo": "The Requiem Red", "preco": "£22.65", "avaliacao_estrelas": 1, "disponibilidade": "In stock", "pagina": 1},
        {"titulo": "The Dirty Little Secrets of Getting Your Dream Job", "preco": "£33.34", "avaliacao_estrelas": 4, "disponibilidade": "In stock", "pagina": 1},
        {"titulo": "The Coming Woman", "preco": "£17.93", "avaliacao_estrelas": 3, "disponibilidade": "In stock", "pagina": 1},
    ]

    print("\n[1] Criando banco e tabela...")
    conn = criar_banco_e_tabela()

    print("\n[2] Inserindo livros...")
    inserir_livros(conn, livros_exemplo)

    print("\n[3] Inserindo de novo (teste de deduplicação)...")
    inserir_livros(conn, livros_exemplo[:3])  # Tenta inserir os primeiros 3 de novo

    print("\n[4] Consultando dados...")
    consultar_livros(conn)

    # Sempre feche a conexão quando terminar
    conn.close()
    print("\n  [✓] Conexão fechada")
    print("\n[✓] Módulo SQLite concluído!")


if __name__ == "__main__":
    demonstrar_sqlite()
