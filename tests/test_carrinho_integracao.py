#!/usr/bin/env python3
"""
Testes de INTEGRAÇÃO — Módulo Carrinho (SQLite :memory:)
Aula 11 — Teste de Software (2026.1) | UniCode UniEvangelica

=======================================================================
⚠️  POR QUE ESTE ARQUIVO É DIFERENTE DE test_pagamentos.py?
=======================================================================

  test_pagamentos.py       →  TESTE UNITÁRIO
  ─────────────────────       ─────────────────────────────────────────
  • Testa funções puras       • Sem banco de dados real
  • Usa Stubs/Mocks            • Sem rede, sem arquivo externo
  • Rápido: < 1ms por teste   • Isola a LÓGICA de negócio

  test_carrinho_integracao.py →  TESTE DE INTEGRAÇÃO
  ────────────────────────────   ──────────────────────────────────────
  • Testa módulo + banco real  • SQLite real (em memória)
  • Sem Mocks — toca o banco!  • Verifica PERSISTÊNCIA dos dados
  • Um pouco mais lento        • Isola via fixture (banco novo p/ cada teste)

=======================================================================
"""

import sqlite3
import pytest
import sys
import os

# Garante que o pacote 'app' é encontrado independente de onde o aluno rodar
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.carrinho_db import (
    criar_tabela,
    adicionar_item,
    listar_itens,
    calcular_total,
    limpar_carrinho,
)


# =====================================================================
# FIXTURE — Banco de dados isolado por teste
# =====================================================================

@pytest.fixture
def db():
    """
    Fixture que entrega uma conexão SQLite ':memory:' com a tabela
    'carrinho' já criada.

    O banco EM MEMÓRIA é:
      ✅ Criado do zero antes de cada teste (setup)
      ✅ Destruído automaticamente ao fim de cada teste (teardown)
      ✅ Completamente isolado — um teste não suja o outro
    """
    conn = sqlite3.connect(":memory:")   # banco vive apenas na RAM
    criar_tabela(conn)                   # cria a estrutura da tabela
    yield conn                           # entrega para o teste
    conn.close()                         # teardown: banco destruído aqui


# =====================================================================
# GRUPO 1 — Testes de Inserção e Persistência
# =====================================================================

def test_item_persiste_no_banco(db):
    """
    MISSÃO: Verificar que um item inserido realmente fica no banco.
    Arrange: Use adicionar_item(db, ...)
    Act: Use listar_itens(db)
    Assert: Verifique se o item está na lista e se os dados estão corretos.
    """
    # Arrange
    nome_produto = "Notebook"
    preco_produto = 3500.00
    quantidade_produto = 1
    
    # Act
    item_id = adicionar_item(db, nome_produto, preco_produto, quantidade_produto)
    itens = listar_itens(db)
    
    # Assert
    assert len(itens) == 1
    item = itens[0]
    assert item["id"] == item_id
    assert item["nome"] == nome_produto
    assert item["preco"] == preco_produto
    assert item["quantidade"] == quantidade_produto

def test_multiplos_itens_persistem(db):
    """
    Arrange: insere 3 itens distintos
    Act: lista os itens
    Assert: exatamente 3 itens retornados
    """
    # Arrange
    itens_esperados = [
        ("Notebook", 3500.00, 1),
        ("Mouse Gamer", 250.00, 2),
        ("Teclado Mecânico", 450.00, 1)
    ]
    
    # Act
    for nome, preco, qtd in itens_esperados:
        adicionar_item(db, nome, preco, qtd)
    
    itens_recuperados = listar_itens(db)
    
    # Assert
    assert len(itens_recuperados) == 3
    
    # Verifica se todos os itens foram persistidos corretamente
    for i, (nome, preco, qtd) in enumerate(itens_esperados):
        item = itens_recuperados[i]
        assert item["nome"] == nome
        assert item["preco"] == preco
        assert item["quantidade"] == qtd

def test_preco_negativo_lanca_value_error(db):
    """
    Assert: ValueError deve ser lançado
    Dica: use pytest.raises(ValueError)
    """
    # Arrange
    nome_produto = "Produto Inválido"
    preco_negativo = -100.00
    quantidade_valida = 1
    
    # Act + Assert
    with pytest.raises(ValueError, match="Preço não pode ser negativo"):
        adicionar_item(db, nome_produto, preco_negativo, quantidade_valida)


# =====================================================================
# GRUPO 2 — Testes de Cálculo de Total
# =====================================================================

def test_carrinho_vazio_retorna_zero(db):
    """
    Arrange: banco vazio (nenhum insert)
    Act + Assert: calcular_total retorna 0.0
    """
    # Arrange (banco já está vazio pela fixture)
    
    # Act
    total = calcular_total(db)
    
    # Assert
    assert total == 0.0

def test_total_considera_quantidade(db):
    """
    Arrange: insere 3 unidades de R$ 50,00
    Assert: total == 150.0  (preco × quantidade)
    """
    # Arrange
    preco_unitario = 50.00
    quantidade = 3
    valor_esperado = preco_unitario * quantidade  # 150.0
    
    adicionar_item(db, "Produto Teste", preco_unitario, quantidade)
    
    # Act
    total = calcular_total(db)
    
    # Assert
    assert total == valor_esperado

def test_total_multiplos_itens(db):
    """
    Arrange: 3 itens com preços e quantidades diferentes
    Assert: total == soma correta
    """
    # Arrange
    itens = [
        ("Notebook", 3500.00, 1),    # 3500.00
        ("Mouse Gamer", 250.00, 2),  # 500.00
        ("Teclado", 450.00, 1)       # 450.00
    ]
    
    for nome, preco, qtd in itens:
        adicionar_item(db, nome, preco, qtd)
    
    valor_esperado = 3500.00 + 500.00 + 450.00  # 4450.00
    
    # Act
    total = calcular_total(db)
    
    # Assert
    assert total == valor_esperado


# =====================================================================
# GRUPO 3 — Testes de Limpeza do Carrinho
# =====================================================================

def test_limpar_remove_todos_os_itens(db):
    """
    Arrange: adiciona 2 itens
    Act: limpa o carrinho
    Assert: listar_itens retorna [] e total retorna 0.0
    """
    # Arrange
    adicionar_item(db, "Notebook", 3500.00, 1)
    adicionar_item(db, "Mouse", 250.00, 2)
    
    # Verifica que itens foram adicionados
    assert len(listar_itens(db)) == 2
    assert calcular_total(db) > 0
    
    # Act
    linhas_removidas = limpar_carrinho(db)
    
    # Assert
    assert linhas_removidas == 2
    assert listar_itens(db) == []
    assert calcular_total(db) == 0.0

def test_pode_adicionar_apos_limpar(db):
    """
    Arrange: adiciona, limpa, adiciona de novo
    Assert: somente o último item existe
    """
    # Arrange
    adicionar_item(db, "Item Antigo", 100.00, 1)
    limpar_carrinho(db)
    
    # Act
    novo_item_id = adicionar_item(db, "Item Novo", 200.00, 2)
    itens = listar_itens(db)
    
    # Assert
    assert len(itens) == 1
    item = itens[0]
    assert item["id"] == novo_item_id
    assert item["nome"] == "Item Novo"
    assert item["preco"] == 200.00
    assert item["quantidade"] == 2
