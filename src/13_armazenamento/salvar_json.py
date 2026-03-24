# ==============================================================
# Módulo 13b — salvar_json.py
# Objetivo: Demonstrar como salvar dados de scraping em JSON.
#
# JSON (JavaScript Object Notation) é ideal para dados
# hierárquicos/aninhados. Muito usado em APIs e configurações.
#
# Execute: python src/13_armazenamento/salvar_json.py
# ==============================================================

import json
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any

OUTPUT_DIR = Path("data/output")


def salvar_json_simples(dados: List[Dict], nome_arquivo: str = "livros.json"):
    """
    Salva dados em JSON com formatação legível.

    Parâmetros:
        dados: lista de dicionários a salvar
        nome_arquivo: nome do arquivo de saída
    """
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    caminho = OUTPUT_DIR / nome_arquivo

    # Abre o arquivo para escrita
    with open(caminho, "w", encoding="utf-8") as arquivo:
        # json.dump(): serializa o objeto Python para JSON no arquivo
        # indent=4: formata com indentação de 4 espaços (torna legível)
        # ensure_ascii=False: permite caracteres Unicode (ã, é, ç, etc.)
        json.dump(dados, arquivo, indent=4, ensure_ascii=False)

    print(f"  [✓] JSON salvo: {caminho}")
    print(f"  Registros: {len(dados)}")


def salvar_json_com_metadados(dados: List[Dict], nome_arquivo: str = "livros_completo.json"):
    """
    Salva JSON com metadados sobre a coleta.
    Padrão profissional: inclui quando foi coletado, quantos registros, etc.

    Estrutura do JSON:
    {
        "metadata": {
            "coletado_em": "2024-03-24T14:30:00",
            "total_registros": 40,
            "fonte": "https://books.toscrape.com"
        },
        "dados": [ {...}, {...}, ... ]
    }
    """
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    caminho = OUTPUT_DIR / nome_arquivo

    # Cria o objeto com metadados + dados
    estrutura_completa = {
        "metadata": {
            "coletado_em": datetime.now().isoformat(),  # ISO 8601
            "total_registros": len(dados),
            "fonte": "https://books.toscrape.com",
            "versao_schema": "1.0",
        },
        "dados": dados
    }

    with open(caminho, "w", encoding="utf-8") as arquivo:
        json.dump(estrutura_completa, arquivo, indent=4, ensure_ascii=False)

    print(f"  [✓] JSON com metadados salvo: {caminho}")


def carregar_json(nome_arquivo: str) -> Any:
    """
    Carrega um arquivo JSON e retorna o objeto Python.

    Parâmetros:
        nome_arquivo: nome do arquivo JSON

    Retorna:
        Objeto Python (dict, list, etc.) com os dados do JSON
    """
    caminho = OUTPUT_DIR / nome_arquivo

    if not caminho.exists():
        print(f"  [!] Arquivo não encontrado: {caminho}")
        return None

    with open(caminho, "r", encoding="utf-8") as arquivo:
        # json.load(): lê o arquivo JSON e retorna objeto Python
        dados = json.load(arquivo)

    return dados


def demonstrar_json():
    """Demonstra todas as operações com JSON."""
    print("=" * 60)
    print("MÓDULO 13b — Salvar em JSON")
    print("=" * 60)

    # Dados de exemplo (simulando dados coletados pelo scraper)
    livros_exemplo = [
        {
            "titulo": "A Light in the Attic",
            "preco": "£51.77",
            "avaliacao": 3,
            "disponibilidade": "In stock",
            "categorias": ["Poetry", "Fiction"],
            "detalhes": {
                "isbn": "9781484273463",
                "paginas": 256,
                "editora": "HarperCollins"
            }
        },
        {
            "titulo": "Tipping the Velvet",
            "preco": "£53.74",
            "avaliacao": 1,
            "disponibilidade": "In stock",
            "categorias": ["Historical Fiction"],
            "detalhes": {
                "isbn": "9781844082407",
                "paginas": 472,
                "editora": "Virago"
            }
        },
        {
            "titulo": "Soumission",
            "preco": "£50.10",
            "avaliacao": 1,
            "disponibilidade": "In stock",
            "categorias": ["Fiction"],
            "detalhes": {
                "isbn": "9780374261528",
                "paginas": 256,
                "editora": "Farrar, Straus and Giroux"
            }
        }
    ]

    print("\n[1] Salvando JSON simples...")
    salvar_json_simples(livros_exemplo)

    print("\n[2] Salvando JSON com metadados...")
    salvar_json_com_metadados(livros_exemplo)

    print("\n[3] Carregando e verificando JSON...")
    dados_carregados = carregar_json("livros_completo.json")

    if dados_carregados:
        print(f"  Coletado em:    {dados_carregados['metadata']['coletado_em']}")
        print(f"  Total:          {dados_carregados['metadata']['total_registros']} livros")
        print(f"  Fonte:          {dados_carregados['metadata']['fonte']}")
        print(f"\n  Primeiro livro:")
        primeiro = dados_carregados["dados"][0]
        print(f"  Título:         {primeiro['titulo']}")
        print(f"  Preço:          {primeiro['preco']}")
        print(f"  Categorias:     {primeiro['categorias']}")

    print("\n[4] Demonstração de leitura linha a linha (JSONL):")
    # JSONL (JSON Lines): cada linha é um JSON separado
    # Ideal para arquivos grandes ou streaming
    caminho_jsonl = OUTPUT_DIR / "livros.jsonl"
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # Escrevendo JSONL
    with open(caminho_jsonl, "w", encoding="utf-8") as f:
        for livro in livros_exemplo:
            # Cada livro em uma linha separada (sem indent)
            f.write(json.dumps(livro, ensure_ascii=False) + "\n")
    print(f"  [✓] JSONL salvo: {caminho_jsonl}")

    # Lendo JSONL
    livros_lidos = []
    with open(caminho_jsonl, "r", encoding="utf-8") as f:
        for linha in f:
            linha = linha.strip()  # remove espaços e \n
            if linha:  # ignora linhas vazias
                livro = json.loads(linha)  # converte cada linha para dict
                livros_lidos.append(livro)

    print(f"  [✓] JSONL lido: {len(livros_lidos)} registros")

    print("\n[✓] Módulo JSON concluído!")


if __name__ == "__main__":
    demonstrar_json()
