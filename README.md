# Controle de Estoque em Python

Mini sistema de gestão de estoque para pequenos negócios (padaria, mercadinho, pet shop), feito em **Python puro, sem nenhuma biblioteca externa**. Cadastra produtos, registra entradas e saídas, avisa quando o estoque está baixo e salva tudo em um arquivo JSON.

Projeto de portfólio de **Luiz Porfiro dos Santos**, estudante de Análise e Desenvolvimento de Sistemas (ADS) buscando estágio em TI.

## O que ele faz

- Cadastrar e remover produtos (código, nome, preço, quantidade e estoque mínimo)
- Registrar entrada e saída de mercadoria, com validação: não deixa vender mais do que tem nem usar quantidade negativa ou zerada
- Listar produtos com preço, quantidade e valor total em estoque
- Alertar os produtos que chegaram no estoque mínimo, para saber o que repor
- Salvar e carregar os dados automaticamente em `estoque.json`
- Exportar relatório em CSV (`exportar_csv`), com separador `;` e vírgula decimal para abrir direto no Excel em português

## Tecnologias

- Python 3.10+ (somente biblioteca padrão: `dataclasses`, `json`, `csv`, `pathlib`)
- Testes automatizados com `unittest`

## Como rodar

Não precisa instalar nada. Clone o repositório e rode:

```bash
git clone https://github.com/luizposan/controle-estoque-python.git
cd controle-estoque-python

python main.py --demo   # demonstração rápida com produtos de exemplo
python main.py          # menu interativo (os dados ficam em estoque.json)
```

## Como testar

```bash
python -m unittest -v
```

São 9 testes cobrindo cadastro, código duplicado, entrada/saída, saída maior que o estoque, alerta de estoque baixo, valor total, salvar/carregar JSON, exportação em CSV e remoção.

## Estrutura

| Arquivo | Papel |
|---|---|
| `estoque.py` | Regras de negócio: classe `Produto` e classe `Estoque` (sem depender do terminal) |
| `main.py` | Menu no terminal e modo de demonstração |
| `test_estoque.py` | Testes automatizados das regras |

## O que aprendi

- Separar a regra de negócio (`estoque.py`) da interface (`main.py`), para a mesma lógica poder virar depois uma API ou uma tela web sem reescrever tudo
- Validar os dados na entrada (estoque insuficiente, código repetido, valores negativos) e devolver mensagens claras de erro
- Persistir dados em JSON com `dataclasses` e `pathlib`
- Escrever testes automatizados que provam que as regras funcionam, em vez de testar só na mão

## Próximos passos

- [ ] Histórico de movimentações com data
- [x] Exportar relatório em CSV
- [ ] Versão web com Flask reaproveitando o `estoque.py`
