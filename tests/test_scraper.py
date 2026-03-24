# ==============================================================
# tests/test_scraper.py
# Testes automatizados do scraper usando pytest.
#
# Como executar:
#   pytest tests/ -v
#   pytest tests/ -v --tb=short
#
# NOTA: Os testes que envolvem o driver real fazem conexão
# com a internet. Para CI/CD, use marcadores para separar.
# ==============================================================

import sys
import os
import pytest

# Adiciona o diretório raiz ao path para importar módulos
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src._15_projeto_final.scraper import Livro, BooksScraper  # type: ignore


# ============================================================
# TESTES DO MODELO DE DADOS (sem driver — rápidos)
# ============================================================

class TestLivro:
    """Testes da classe Livro (modelo de dados)."""

    def test_criar_livro_vazio(self):
        """Livro pode ser criado sem parâmetros."""
        livro = Livro()
        assert livro.titulo == ""
        assert livro.preco == ""
        assert livro.avaliacao_estrelas == 0

    def test_criar_livro_com_dados(self):
        """Livro pode ser criado com dados."""
        livro = Livro(
            titulo="Python para Todos",
            preco="£29.99",
            avaliacao_estrelas=5,
            disponibilidade="In stock",
        )
        assert livro.titulo == "Python para Todos"
        assert livro.preco == "£29.99"
        assert livro.avaliacao_estrelas == 5

    def test_to_dict_retorna_dicionario(self):
        """to_dict() deve retornar um dicionário."""
        livro = Livro(titulo="Test Book", preco="£10.00")
        resultado = livro.to_dict()
        assert isinstance(resultado, dict)
        assert "titulo" in resultado
        assert "preco" in resultado

    def test_to_dict_preserva_valores(self):
        """to_dict() deve preservar os valores do livro."""
        livro = Livro(titulo="Web Scraping", preco="£15.50", avaliacao_estrelas=4)
        d = livro.to_dict()
        assert d["titulo"] == "Web Scraping"
        assert d["preco"] == "£15.50"
        assert d["avaliacao_estrelas"] == 4


# ============================================================
# TESTES DO SCRAPER (sem driver — apenas lógica interna)
# ============================================================

class TestBooksScraper:
    """Testes da classe BooksScraper."""

    def test_inicializar_com_defaults(self):
        """Scraper pode ser criado com valores padrão."""
        scraper = BooksScraper()
        assert scraper.max_paginas == 3
        assert scraper.headless is True
        assert scraper.driver is None

    def test_inicializar_com_parametros(self):
        """Scraper aceita parâmetros personalizados."""
        scraper = BooksScraper(
            max_paginas=5,
            headless=False,
            timeout=15,
            pausa_min=1.0,
            pausa_max=2.0,
            extrair_detalhes=True,
        )
        assert scraper.max_paginas == 5
        assert scraper.headless is False
        assert scraper.timeout == 15
        assert scraper.extrair_detalhes is True

    def test_extrair_preco_numerico_valido(self):
        """_extrair_preco_numerico deve converter £51.77 para 51.77."""
        scraper = BooksScraper()
        assert scraper._extrair_preco_numerico("£51.77") == 51.77

    def test_extrair_preco_numerico_invalido(self):
        """_extrair_preco_numerico deve retornar 0.0 para string inválida."""
        scraper = BooksScraper()
        assert scraper._extrair_preco_numerico("preço inválido") == 0.0

    def test_extrair_preco_numerico_zero(self):
        """_extrair_preco_numerico deve retornar 0.0 para £0.00."""
        scraper = BooksScraper()
        assert scraper._extrair_preco_numerico("£0.00") == 0.0

    def test_stats_iniciais(self):
        """Stats devem iniciar zeradas."""
        scraper = BooksScraper()
        assert scraper.stats["paginas_processadas"] == 0
        assert scraper.stats["livros_extraidos"] == 0
        assert scraper.stats["erros"] == 0


# ============================================================
# TESTES DE INTEGRAÇÃO (requerem conexão com internet)
# ============================================================
# Marcados com @pytest.mark.integration para poder excluir
# em ambientes sem internet: pytest -m "not integration"

@pytest.mark.integration
class TestIntegracao:
    """Testes de integração que conectam ao site real."""

    @pytest.fixture(scope="class")
    def scraper_real(self):
        """Cria um scraper para testes de integração."""
        return BooksScraper(max_paginas=1, headless=True, pausa_min=0, pausa_max=0)

    def test_scraping_uma_pagina(self, scraper_real):
        """Deve extrair 20 livros da primeira página."""
        livros = scraper_real.executar()

        # A primeira página sempre tem 20 livros
        assert len(livros) == 20

    def test_livros_tem_titulo(self, scraper_real):
        """Todos os livros devem ter título."""
        livros = scraper_real.executar()
        for livro in livros:
            assert livro.titulo != "", f"Livro sem título encontrado"

    def test_livros_tem_preco(self, scraper_real):
        """Todos os livros devem ter preço."""
        livros = scraper_real.executar()
        for livro in livros:
            assert livro.preco != "", f"'{livro.titulo}' sem preço"
            assert livro.preco_numerico > 0, f"'{livro.titulo}' com preço zero"

    def test_avaliacao_entre_1_e_5(self, scraper_real):
        """Avaliação deve ser entre 1 e 5."""
        livros = scraper_real.executar()
        for livro in livros:
            assert 1 <= livro.avaliacao_estrelas <= 5, \
                f"Avaliação inválida: {livro.avaliacao_estrelas}"


# ============================================================
# COMO RODAR OS TESTES
# ============================================================
if __name__ == "__main__":
    print("Execute: pytest tests/ -v")
    print("Apenas testes rápidos: pytest tests/ -v -m 'not integration'")
    print("Com relatório de cobertura: pytest tests/ -v --cov=src")
