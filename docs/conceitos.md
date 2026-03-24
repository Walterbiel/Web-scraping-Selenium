# Conceitos Fundamentais do Web Scraping

## O que é Web Scraping?

Web scraping é o processo automatizado de **extrair dados de páginas web**. O programa acessa URLs, lê o HTML retornado e extrai as informações desejadas.

---

## Quando usar Selenium vs outras ferramentas?

| Ferramenta | Usa JavaScript? | Velocidade | Uso ideal |
|------------|:--------------:|:----------:|-----------|
| `requests` + `BeautifulSoup` | ❌ Não | Muito rápida | Sites estáticos sem JS |
| `Scrapy` | ❌ Não | Rápida | Scraping em escala, sites estáticos |
| `Selenium` | ✅ Sim | Lenta | Sites com JavaScript, SPAs, login |
| `Playwright` | ✅ Sim | Média | Alternativa moderna ao Selenium |

**Use Selenium quando:**
- O site carrega conteúdo via JavaScript (AJAX, React, Vue, Angular)
- Precisa fazer login e manter sessão
- Precisa interagir com a página (clicar, digitar, scrollar)
- Precisa simular comportamento humano

---

## Estrutura de uma página HTML

```html
<!DOCTYPE html>
<html>
  <head>
    <title>Título da Página</title>
  </head>
  <body>
    <div id="container" class="main-content">
      <h1>Título Principal</h1>
      <p class="descricao">Texto...</p>
      <a href="/pagina2" class="link">Clique aqui</a>
      <img src="/imagem.jpg" alt="Descrição">
    </div>
  </body>
</html>
```

### Atributos importantes para localização:
- `id` — identificador único (`#id` no CSS, `@id` no XPath)
- `class` — pode ser compartilhada (`.classe` no CSS)
- `name` — comum em formulários
- `href` — destino de links
- `src` — fonte de imagens/scripts
- `data-*` — atributos personalizados

---

## Seletores CSS — Cheat Sheet

```css
/* Por tag */
h1               → <h1>
p                → <p>
div              → <div>

/* Por id (único na página) */
#meu-id          → <div id="meu-id">

/* Por classe */
.minha-classe    → <div class="minha-classe">

/* Combinando tag + classe */
p.destaque       → <p class="destaque">

/* Descendente (qualquer nível) */
div p            → <p> dentro de qualquer <div>

/* Filho direto */
div > p          → <p> filho direto de <div>

/* Por atributo */
[href]                   → qualquer elemento com href
[href="/pagina"]         → href exato
[class*="produto"]       → class contém "produto"
[class^="btn"]           → class começa com "btn"
[class$="primary"]       → class termina com "primary"

/* Pseudo-classes */
li:first-child   → primeiro <li>
li:last-child    → último <li>
li:nth-child(2)  → segundo <li>
```

---

## XPath — Cheat Sheet

```xpath
/* Qualquer nível */
//div                    → todos os <div>
//div[@id='main']        → <div> com id="main"
//p[@class='texto']      → <p> com class="texto"

/* Contém (parcial) */
//p[contains(@class, 'destaque')]

/* Texto exato */
//button[text()='Enviar']

/* Contém texto */
//a[contains(text(), 'Clique')]

/* Filho direto */
//div/p                  → <p> filho direto de <div>

/* Posição */
(//li)[1]                → primeiro <li> (XPath começa em 1)
(//li)[last()]           → último <li>

/* Pai */
//span/..                → pai do <span>

/* Irmão */
//h2/following-sibling::p  → <p> após <h2>
//h2/preceding-sibling::p  → <p> antes de <h2>

/* Atributo começa com */
//a[starts-with(@href, 'https')]
```

---

## Fluxo básico do Selenium

```
1. Criar driver (abrir navegador)
      ↓
2. Navegar para URL (driver.get)
      ↓
3. Aguardar elemento (WebDriverWait)
      ↓
4. Localizar elemento (find_element / find_elements)
      ↓
5. Extrair dados (.text, .get_attribute)
      ↓
6. Interagir se necessário (.click, .send_keys)
      ↓
7. Repetir para próxima página
      ↓
8. Fechar driver (driver.quit)
```

---

## Erros comuns e soluções

| Erro | Causa | Solução |
|------|-------|---------|
| `NoSuchElementException` | Elemento não existe no DOM | Verifique o seletor ou se a página carregou |
| `TimeoutException` | Elemento não apareceu a tempo | Aumente o timeout ou verifique se o elemento existe |
| `StaleElementReferenceException` | Elemento foi recarregado após ser capturado | Re-capture o elemento após ações que recarregam a página |
| `ElementNotInteractableException` | Elemento existe mas não pode ser clicado | Use JavaScript para clicar, role até o elemento |
| `WebDriverException` | Problema com o driver | Verifique se o ChromeDriver é compatível com o Chrome |

---

## Conceitos de espera

```
ESPERA IMPLÍCITA             ESPERA EXPLÍCITA
─────────────────           ─────────────────────────────────
driver.implicitly_wait(10)  wait = WebDriverWait(driver, 10)
                            wait.until(EC.visibility_of...)
↑ Global, simples           ↑ Por elemento, mais precisa
  Pode conflitar              Recomendada para sites com JS
```

---

## Estrutura do robots.txt

```
User-agent: *           → aplica para todos os bots
Disallow: /admin/       → bloqueia esta URL
Disallow: /private/     → bloqueia esta URL
Allow: /public/         → permite esta URL
Crawl-delay: 2          → espere 2 segundos entre requisições

User-agent: Googlebot   → regras específicas para o Google
Disallow:               → Googlebot pode acessar tudo
```

---

## Referências e documentação

- [Documentação oficial Selenium Python](https://selenium-python.readthedocs.io/)
- [WebDriverWait e Expected Conditions](https://selenium-python.readthedocs.io/waits.html)
- [Locators Strategy](https://selenium-python.readthedocs.io/locating-elements.html)
- [Site de prática: books.toscrape.com](https://books.toscrape.com)
- [Site de prática: quotes.toscrape.com](https://quotes.toscrape.com)
