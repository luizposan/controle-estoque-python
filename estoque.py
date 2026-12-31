"""Regras de negócio do controle de estoque.

Este módulo não conhece o terminal: ele só guarda produtos,
valida entradas/saídas e salva/carrega os dados em JSON.
Assim a mesma lógica pode ser testada e reutilizada depois
em uma API ou em uma tela web.
"""

from __future__ import annotations

import csv
import json
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass
class Produto:
    """Um item do estoque."""

    codigo: str
    nome: str
    preco: float
    quantidade: int = 0
    estoque_minimo: int = 5

    @property
    def valor_em_estoque(self) -> float:
        return round(self.preco * self.quantidade, 2)

    @property
    def esta_baixo(self) -> bool:
        return self.quantidade <= self.estoque_minimo


class Estoque:
    """Coleção de produtos com as operações básicas de gestão."""

    def __init__(self) -> None:
        self._produtos: dict[str, Produto] = {}

    # ----- cadastro -----------------------------------------------------
    def cadastrar(self, codigo: str, nome: str, preco: float,
                  quantidade: int = 0, estoque_minimo: int = 5) -> Produto:
        codigo = codigo.strip().upper()
        nome = nome.strip()
        if not codigo or not nome:
            raise ValueError("Código e nome são obrigatórios.")
        if codigo in self._produtos:
            raise ValueError(f"Já existe um produto com o código {codigo}.")
        if preco < 0 or quantidade < 0 or estoque_minimo < 0:
            raise ValueError("Preço e quantidades não podem ser negativos.")

        produto = Produto(codigo, nome, float(preco), int(quantidade),
                          int(estoque_minimo))
        self._produtos[codigo] = produto
        return produto

    def buscar(self, codigo: str) -> Produto:
        codigo = codigo.strip().upper()
        try:
            return self._produtos[codigo]
        except KeyError:
            raise ValueError(f"Produto {codigo} não encontrado.") from None

    def remover(self, codigo: str) -> Produto:
        produto = self.buscar(codigo)
        del self._produtos[produto.codigo]
        return produto

    # ----- movimentação -------------------------------------------------
    def registrar_entrada(self, codigo: str, quantidade: int) -> Produto:
        if quantidade <= 0:
            raise ValueError("A quantidade de entrada deve ser maior que zero.")
        produto = self.buscar(codigo)
        produto.quantidade += quantidade
        return produto

    def registrar_saida(self, codigo: str, quantidade: int) -> Produto:
        if quantidade <= 0:
            raise ValueError("A quantidade de saída deve ser maior que zero.")
        produto = self.buscar(codigo)
        if quantidade > produto.quantidade:
            raise ValueError(
                f"Estoque insuficiente: há {produto.quantidade} unidade(s) "
                f"de {produto.nome}."
            )
        produto.quantidade -= quantidade
        return produto

    # ----- consultas ----------------------------------------------------
    def listar(self) -> list[Produto]:
        return sorted(self._produtos.values(), key=lambda p: p.nome.lower())

    def produtos_com_estoque_baixo(self) -> list[Produto]:
        return [p for p in self.listar() if p.esta_baixo]

    @property
    def valor_total(self) -> float:
        return round(sum(p.valor_em_estoque for p in self._produtos.values()), 2)

    # ----- persistência em JSON ----------------------------------------
    def salvar(self, caminho: str | Path) -> None:
        dados = [asdict(p) for p in self.listar()]
        Path(caminho).write_text(
            json.dumps(dados, ensure_ascii=False, indent=2), encoding="utf-8"
        )

    def exportar_csv(self, caminho: str | Path) -> None:
        """Exporta um relatório do estoque em CSV.

        Usa ponto e vírgula como separador e vírgula decimal, o formato
        que o Excel em português abre direto em colunas.
        """
        with Path(caminho).open("w", newline="", encoding="utf-8-sig") as arquivo:
            escritor = csv.writer(arquivo, delimiter=";")
            escritor.writerow(
                ["codigo", "nome", "preco", "quantidade",
                 "estoque_minimo", "valor_em_estoque"]
            )
            for produto in self.listar():
                escritor.writerow([
                    produto.codigo,
                    produto.nome,
                    f"{produto.preco:.2f}".replace(".", ","),
                    produto.quantidade,
                    produto.estoque_minimo,
                    f"{produto.valor_em_estoque:.2f}".replace(".", ","),
                ])

    @classmethod
    def carregar(cls, caminho: str | Path) -> "Estoque":
        estoque = cls()
        arquivo = Path(caminho)
        if not arquivo.exists():
            return estoque
        for item in json.loads(arquivo.read_text(encoding="utf-8")):
            produto = Produto(**item)
            estoque._produtos[produto.codigo] = produto
        return estoque
