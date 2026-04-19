import pytest
from app.pagamentos import (
    calcular_desconto,
    aplicar_juros_atraso,
    validar_metodo_pagamento,
    processar_reembolso
)

def test_calcular_desconto():
    # Arrange
    valor = 100
    percentual = 10
    
    # Act
    resultado = calcular_desconto(valor, percentual)
    
    # Assert
    assert resultado == 90

def test_aplicar_juros_atraso():
    # Arrange
    valor_pago = 100
    dias_atraso = 5
    dias_ok = 0
    
    # Act
    resultado_com_atraso = aplicar_juros_atraso(valor_pago, dias_atraso)
    resultado_sem_atraso = aplicar_juros_atraso(valor_pago, dias_ok)
    
    # Assert
    # Cálculo correto: 100 + (100 * 0.01 * 5) = 100 + 5 = 105.0
    assert resultado_com_atraso == 105.0
    assert resultado_sem_atraso == 100.0

def test_validar_metodo_pagamento_cartao_credito():
    # Arrange
    metodo = "cartao_credito"
    
    # Act
    resultado = validar_metodo_pagamento(metodo)
    
    # Assert
    assert resultado == True

def test_validar_metodo_pagamento_cartao_debito():
    # Arrange
    metodo = "cartao_debito"
    
    # Act
    resultado = validar_metodo_pagamento(metodo)
    
    # Assert
    assert resultado == True

def test_validar_metodo_pagamento_pix():
    # Arrange
    metodo = "pix"
    
    # Act
    resultado = validar_metodo_pagamento(metodo)
    
    # Assert
    assert resultado == True

def test_validar_metodo_pagamento_invalido():
    # Arrange
    metodo = "boleto_fax"
    
    # Act
    resultado = validar_metodo_pagamento(metodo)
    
    # Assert
    assert resultado == False

def test_validar_metodo_pagamento_vazio():
    # Arrange
    metodo = ""
    
    # Act
    resultado = validar_metodo_pagamento(metodo)
    
    # Assert
    assert resultado == False

def test_processar_reembolso_valor_exato():
    # Arrange
    valor_pago = 200
    valor_reembolso = 200  # Caso de Valor Limite
    
    # Act
    resultado = processar_reembolso(valor_pago, valor_reembolso)
    
    # Assert
    assert resultado == 0

def test_processar_reembolso_valor_ultrapassado():
    # Arrange
    valor_pago = 200
    valor_reembolso = 201  # Caso de Valor Limite
    
    # Act
    resultado = processar_reembolso(valor_pago, valor_reembolso)
    
    # Assert
    assert resultado == -1

def test_processar_reembolso_valor_valido():
    # Arrange
    valor_pago = 100
    valor_reembolso = 30
    
    # Act
    resultado = processar_reembolso(valor_pago, valor_reembolso)
    
    # Assert
    assert resultado == 70
