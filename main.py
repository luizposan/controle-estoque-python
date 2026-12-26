"""Menu no terminal para o controle de estoque.

Uso:
    python main.py          # abre o menu interativo
    python main.py --demo   # roda uma demonstração rápida e sai

Os dados ficam salvos em estoque.json, na mesma pasta.
"""

import sys

from estoque import Estoque

ARQUIVO = "estoque.json"


def mostrar_produtos(estoque: Estoque) -> None:
    produtos = estoque.listar()
    if not produtos:
        print("Nenhum produto cadastrado ainda.")
        return
    print(f"\n{'CÓDIGO':<10} {'PRODUTO':<28} {'PREÇO':>9} {'QTD':>6} {'TOTAL':>11}")
    print("-" * 68)
    for p in produtos:
        alerta = "  <- estoque baixo" if p.esta_baixo else ""
        print(f"{p.codigo:<10} {p.nome[:28]:<28} R$ {p.preco:>6.2f} "
              f"{p.quantidade:>6} R$ {p.valor_em_estoque:>8.2f}{alerta}")
    print("-" * 68)
    print(f"Valor total em estoque: R$ {estoque.valor_total:.2f}")


def demo() -> None:
    """Exemplo pequeno, igual ao de uma padaria ou mercadinho."""
    estoque = Estoque()
    estoque.cadastrar("PAO01", "Pão francês (un)", 0.90, 120, estoque_minimo=30)
    estoque.cadastrar("LEI01", "Leite integral 1L", 5.49, 24, estoque_minimo=10)
    estoque.cadastrar("CAF01", "Café torrado 500g", 18.90, 8, estoque_minimo=10)
    estoque.registrar_saida("PAO01", 45)
    estoque.registrar_entrada("CAF01", 12)
    mostrar_produtos(estoque)
    baixos = estoque.produtos_com_estoque_baixo()
    print("\nPrecisa repor:", ", ".join(p.nome for p in baixos) or "nada por enquanto")


def menu() -> None:
    estoque = Estoque.carregar(ARQUIVO)
    opcoes = """
=== Controle de Estoque ===
1 - Cadastrar produto
2 - Registrar entrada
3 - Registrar saída
4 - Listar produtos
5 - Ver estoque baixo
6 - Remover produto
0 - Sair"""
    while True:
        print(opcoes)
        escolha = input("Escolha: ").strip()
        try:
            if escolha == "0":
                break
            elif escolha == "1":
                codigo = input("Código: ")
                nome = input("Nome: ")
                preco = float(input("Preço (ex.: 9.90): ").replace(",", "."))
                qtd = int(input("Quantidade inicial: ") or 0)
                minimo = int(input("Estoque mínimo [5]: ") or 5)
                estoque.cadastrar(codigo, nome, preco, qtd, minimo)
                print("Produto cadastrado.")
            elif escolha == "2":
                p = estoque.registrar_entrada(input("Código: "),
                                              int(input("Quantidade: ")))
                print(f"{p.nome}: agora são {p.quantidade} unidade(s).")
            elif escolha == "3":
                p = estoque.registrar_saida(input("Código: "),
                                            int(input("Quantidade: ")))
                print(f"{p.nome}: restam {p.quantidade} unidade(s).")
            elif escolha == "4":
                mostrar_produtos(estoque)
            elif escolha == "5":
                baixos = estoque.produtos_com_estoque_baixo()
                if not baixos:
                    print("Nenhum produto com estoque baixo.")
                for p in baixos:
                    print(f"- {p.nome}: {p.quantidade} unidade(s) "
                          f"(mínimo {p.estoque_minimo})")
            elif escolha == "6":
                p = estoque.remover(input("Código: "))
                print(f"{p.nome} removido.")
            else:
                print("Opção inválida.")
                continue
            estoque.salvar(ARQUIVO)
        except ValueError as erro:
            print(f"Não deu: {erro}")


if __name__ == "__main__":
    demo() if "--demo" in sys.argv else menu()
