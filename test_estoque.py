"""Testes automatizados das regras de estoque (unittest, sem instalar nada).

Rodar com:  python -m unittest -v
"""

import tempfile
import unittest
from pathlib import Path

from estoque import Estoque


class TestEstoque(unittest.TestCase):
    def setUp(self):
        self.estoque = Estoque()
        self.estoque.cadastrar("PAO01", "Pão francês", 0.90, 100, estoque_minimo=20)

    def test_cadastrar_e_buscar(self):
        produto = self.estoque.buscar("pao01")  # código não diferencia maiúsculas
        self.assertEqual(produto.nome, "Pão francês")
        self.assertEqual(produto.quantidade, 100)

    def test_codigo_duplicado_e_recusado(self):
        with self.assertRaises(ValueError):
            self.estoque.cadastrar("PAO01", "Outro pão", 1.00)

    def test_entrada_e_saida(self):
        self.estoque.registrar_entrada("PAO01", 50)
        self.estoque.registrar_saida("PAO01", 30)
        self.assertEqual(self.estoque.buscar("PAO01").quantidade, 120)

    def test_saida_maior_que_estoque_e_recusada(self):
        with self.assertRaises(ValueError):
            self.estoque.registrar_saida("PAO01", 101)
        self.assertEqual(self.estoque.buscar("PAO01").quantidade, 100)

    def test_quantidade_invalida_e_recusada(self):
        with self.assertRaises(ValueError):
            self.estoque.registrar_entrada("PAO01", 0)
        with self.assertRaises(ValueError):
            self.estoque.cadastrar("X01", "Teste", -1)

    def test_alerta_de_estoque_baixo_e_valor_total(self):
        self.estoque.cadastrar("CAF01", "Café 500g", 18.90, 5, estoque_minimo=10)
        baixos = [p.codigo for p in self.estoque.produtos_com_estoque_baixo()]
        self.assertEqual(baixos, ["CAF01"])
        self.assertEqual(self.estoque.valor_total, round(100 * 0.90 + 5 * 18.90, 2))

    def test_salvar_e_carregar_json(self):
        with tempfile.TemporaryDirectory() as pasta:
            arquivo = Path(pasta) / "estoque.json"
            self.estoque.salvar(arquivo)
            carregado = Estoque.carregar(arquivo)
        self.assertEqual(carregado.buscar("PAO01").quantidade, 100)

    def test_exportar_csv(self):
        with tempfile.TemporaryDirectory() as pasta:
            arquivo = Path(pasta) / "estoque.csv"
            self.estoque.exportar_csv(arquivo)
            linhas = arquivo.read_text(encoding="utf-8-sig").strip().splitlines()
        self.assertEqual(
            linhas[0],
            "codigo;nome;preco;quantidade;estoque_minimo;valor_em_estoque",
        )
        self.assertEqual(linhas[1], "PAO01;Pão francês;0,90;100;20;90,00")

    def test_remover(self):
        self.estoque.remover("PAO01")
        self.assertEqual(self.estoque.listar(), [])


if __name__ == "__main__":
    unittest.main()
