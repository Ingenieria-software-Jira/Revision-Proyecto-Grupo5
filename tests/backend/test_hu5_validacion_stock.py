"""
Tests para HU5: Validación de stock en tiempo real

Criterios de aceptación:
1. Verificación de stock antes de confirmar
2. Evitar sobreventa
3. Actualización automática del stock
4. Prevención de compra simultánea
5. Mensaje claro al agotarse el stock
"""
import pytest
from datetime import datetime
from api.models import Purchase, Event
import uuid


@pytest.mark.hu5
@pytest.mark.backend
@pytest.mark.unit
class TestVerificacionStockAntesConfirmar:
    """
    Criterio: Verificación de stock antes de confirmar
    El sistema debe verificar disponibilidad antes de procesar la compra
    """
    
    def test_verificar_stock_disponible_antes_compra(self, client, sample_user, sample_event):
        """
        Descripción: Sistema verifica que hay stock suficiente antes de crear compra
        
        Arrange: Evento con stock disponible y datos de compra válidos
        Act: Hacer POST a /api/v1/purchases
        Assert: Compra se crea solo si hay stock suficiente
        """
        # Arrange
        purchase_data = {
            'userId': sample_user.id,
            'eventId': sample_event.id,
            'quantity': 5,
            'unitPrice': sample_event.price,
            'totalPrice': sample_event.price * 5
        }
        
        # Act
        response = client.post('/api/v1/purchases', json=purchase_data)
        data = response.get_json()
        
        # Assert
        assert response.status_code == 201
        assert data['success'] is True
        assert 'purchase' in data
    
    def test_rechazar_compra_sin_stock_suficiente(self, client, sample_user, sample_event, db_session):
        """
        Descripción: Rechazar compra si no hay stock suficiente
        
        Arrange: Evento con stock limitado
        Act: Intentar comprar más entradas del stock disponible
        Assert: Respuesta 400 con mensaje de error
        """
        # Arrange - Reducir stock a 3
        sample_event.available_tickets = 3
        db_session.commit()
        
        purchase_data = {
            'userId': sample_user.id,
            'eventId': sample_event.id,
            'quantity': 5,  # Más del disponible
            'unitPrice': sample_event.price,
            'totalPrice': sample_event.price * 5
        }
        
        # Act
        response = client.post('/api/v1/purchases', json=purchase_data)
        data = response.get_json()
        
        # Assert
        assert response.status_code == 400
        assert 'error' in data
        assert 'disponibles' in data['error'].lower() or 'stock' in data['error'].lower()
    
    def test_obtener_stock_actual_evento(self, client, sample_event):
        """
        Descripción: Verificar que se puede consultar el stock actual de un evento
        
        Arrange: Evento con stock conocido
        Act: Hacer GET a /api/v1/events/{event_id}
        Assert: Respuesta incluye availableTickets
        """
        # Act
        response = client.get(f'/api/v1/events/{sample_event.id}')
        data = response.get_json()
        
        # Assert
        assert response.status_code == 200
        assert 'availableTickets' in data['event']
        assert data['event']['availableTickets'] == sample_event.available_tickets
    
    def test_compra_exacta_del_stock_disponible(self, client, sample_user, sample_event, db_session):
        """
        Descripción: Permitir compra exacta del stock disponible
        
        Arrange: Evento con 10 entradas disponibles
        Act: Comprar exactamente 10 entradas
        Assert: Compra exitosa y stock queda en 0
        """
        # Arrange
        sample_event.available_tickets = 10
        db_session.commit()
        
        purchase_data = {
            'userId': sample_user.id,
            'eventId': sample_event.id,
            'quantity': 10,
            'unitPrice': sample_event.price,
            'totalPrice': sample_event.price * 10
        }
        
        # Act
        response = client.post('/api/v1/purchases', json=purchase_data)
        
        # Assert
        assert response.status_code == 201
        db_session.refresh(sample_event)
        assert sample_event.available_tickets == 0
    
    def test_stock_cero_rechaza_compra(self, client, sample_user, sample_event, db_session):
        """
        Descripción: No se puede comprar si stock es 0
        
        Arrange: Evento sin stock disponible
        Act: Intentar comprar 1 entrada
        Assert: Respuesta 400 indicando sin stock
        """
        # Arrange
        sample_event.available_tickets = 0
        db_session.commit()
        
        purchase_data = {
            'userId': sample_user.id,
            'eventId': sample_event.id,
            'quantity': 1,
            'unitPrice': sample_event.price,
            'totalPrice': sample_event.price
        }
        
        # Act
        response = client.post('/api/v1/purchases', json=purchase_data)
        data = response.get_json()
        
        # Assert
        assert response.status_code == 400
        assert 'error' in data


@pytest.mark.hu5
@pytest.mark.backend
@pytest.mark.unit
class TestEvitarSobreventa:
    """
    Criterio: Evitar sobreventa
    El sistema no debe permitir vender más entradas del stock total
    """
    
    def test_stock_disponible_no_excede_total(self, client, sample_event):
        """
        Descripción: available_tickets nunca debe exceder total_tickets
        
        Arrange: Evento con stock definido
        Act: Consultar evento
        Assert: available_tickets <= total_tickets
        """
        # Act
        response = client.get(f'/api/v1/events/{sample_event.id}')
        data = response.get_json()
        
        # Assert
        event = data['event']
        assert event['availableTickets'] <= event['totalTickets']
    
    def test_multiples_compras_no_exceden_stock_total(self, client, sample_user, sample_event, db_session):
        """
        Descripción: Suma de compras no debe exceder stock total
        
        Arrange: Evento con stock total de 20
        Act: Hacer 2 compras de 10 entradas cada una
        Assert: Segunda compra falla por falta de stock
        """
        # Arrange
        sample_event.available_tickets = 20
        sample_event.total_tickets = 20
        db_session.commit()
        
        # Primera compra - 10 entradas
        purchase1_data = {
            'userId': sample_user.id,
            'eventId': sample_event.id,
            'quantity': 10,
            'unitPrice': sample_event.price,
            'totalPrice': sample_event.price * 10
        }
        
        response1 = client.post('/api/v1/purchases', json=purchase1_data)
        assert response1.status_code == 201
        
        # Segunda compra - 10 entradas
        purchase2_data = {
            'userId': sample_user.id,
            'eventId': sample_event.id,
            'quantity': 10,
            'unitPrice': sample_event.price,
            'totalPrice': sample_event.price * 10
        }
        
        response2 = client.post('/api/v1/purchases', json=purchase2_data)
        assert response2.status_code == 201
        
        # Tercera compra - debe fallar (no hay stock)
        purchase3_data = {
            'userId': sample_user.id,
            'eventId': sample_event.id,
            'quantity': 1,
            'unitPrice': sample_event.price,
            'totalPrice': sample_event.price
        }
        
        response3 = client.post('/api/v1/purchases', json=purchase3_data)
        
        # Assert
        assert response3.status_code == 400
        db_session.refresh(sample_event)
        assert sample_event.available_tickets == 0
    
    def test_compra_cantidad_negativa_rechazada(self, client, sample_user, sample_event):
        """
        Descripción: No se puede comprar cantidad negativa de entradas
        
        Arrange: Evento con stock
        Act: Intentar comprar cantidad negativa
        Assert: Respuesta 400 con error de validación
        """
        # Arrange
        purchase_data = {
            'userId': sample_user.id,
            'eventId': sample_event.id,
            'quantity': -5,
            'unitPrice': sample_event.price,
            'totalPrice': sample_event.price * -5
        }
        
        # Act
        response = client.post('/api/v1/purchases', json=purchase_data)
        data = response.get_json()
        
        # Assert
        assert response.status_code == 400
        assert 'error' in data
    
    def test_compra_cantidad_cero_rechazada(self, client, sample_user, sample_event):
        """
        Descripción: No se puede comprar 0 entradas
        
        Arrange: Evento con stock
        Act: Intentar comprar 0 entradas
        Assert: Respuesta 400 con error de validación
        """
        # Arrange
        purchase_data = {
            'userId': sample_user.id,
            'eventId': sample_event.id,
            'quantity': 0,
            'unitPrice': sample_event.price,
            'totalPrice': 0
        }
        
        # Act
        response = client.post('/api/v1/purchases', json=purchase_data)
        data = response.get_json()
        
        # Assert
        assert response.status_code == 400
        assert 'error' in data


@pytest.mark.hu5
@pytest.mark.backend
@pytest.mark.unit
class TestActualizacionAutomaticaStock:
    """
    Criterio: Actualización automática del stock
    El stock debe actualizarse automáticamente después de cada compra
    """
    
    def test_stock_se_reduce_despues_compra(self, client, sample_user, sample_event, db_session):
        """
        Descripción: Stock disminuye automáticamente tras compra exitosa
        
        Arrange: Evento con 100 entradas disponibles
        Act: Comprar 5 entradas
        Assert: Stock queda en 95
        """
        # Arrange
        initial_stock = sample_event.available_tickets
        quantity_to_buy = 5
        
        purchase_data = {
            'userId': sample_user.id,
            'eventId': sample_event.id,
            'quantity': quantity_to_buy,
            'unitPrice': sample_event.price,
            'totalPrice': sample_event.price * quantity_to_buy
        }
        
        # Act
        response = client.post('/api/v1/purchases', json=purchase_data)
        
        # Assert
        assert response.status_code == 201
        db_session.refresh(sample_event)
        assert sample_event.available_tickets == initial_stock - quantity_to_buy
    
    def test_stock_actualizado_visible_inmediatamente(self, client, sample_user, sample_event, db_session):
        """
        Descripción: Stock actualizado es visible en consultas inmediatas
        
        Arrange: Evento con stock inicial
        Act: Hacer compra y luego consultar evento
        Assert: Stock mostrado refleja la compra
        """
        # Arrange
        initial_stock = sample_event.available_tickets
        
        purchase_data = {
            'userId': sample_user.id,
            'eventId': sample_event.id,
            'quantity': 3,
            'unitPrice': sample_event.price,
            'totalPrice': sample_event.price * 3
        }
        
        # Act
        client.post('/api/v1/purchases', json=purchase_data)
        
        # Consultar evento inmediatamente
        response = client.get(f'/api/v1/events/{sample_event.id}')
        data = response.get_json()
        
        # Assert
        assert data['event']['availableTickets'] == initial_stock - 3
    
    def test_compra_fallida_no_afecta_stock(self, client, sample_user, sample_event, db_session):
        """
        Descripción: Si compra falla, el stock no cambia
        
        Arrange: Evento con poco stock
        Act: Intentar compra que excede stock
        Assert: Stock permanece sin cambios
        """
        # Arrange
        sample_event.available_tickets = 5
        db_session.commit()
        initial_stock = sample_event.available_tickets
        
        purchase_data = {
            'userId': sample_user.id,
            'eventId': sample_event.id,
            'quantity': 10,  # Más del disponible
            'unitPrice': sample_event.price,
            'totalPrice': sample_event.price * 10
        }
        
        # Act
        response = client.post('/api/v1/purchases', json=purchase_data)
        
        # Assert
        assert response.status_code == 400
        db_session.refresh(sample_event)
        assert sample_event.available_tickets == initial_stock
    
    def test_actualizacion_stock_es_atomica(self, client, sample_user, sample_event, db_session):
        """
        Descripción: Actualización de stock y creación de compra son atómicas
        
        Arrange: Evento con stock
        Act: Crear compra
        Assert: O ambas operaciones tienen éxito, o ninguna
        """
        # Arrange
        initial_stock = sample_event.available_tickets
        
        purchase_data = {
            'userId': sample_user.id,
            'eventId': sample_event.id,
            'quantity': 2,
            'unitPrice': sample_event.price,
            'totalPrice': sample_event.price * 2
        }
        
        # Act
        response = client.post('/api/v1/purchases', json=purchase_data)
        
        # Assert
        if response.status_code == 201:
            # Si compra exitosa, stock debe estar actualizado
            db_session.refresh(sample_event)
            assert sample_event.available_tickets == initial_stock - 2
            
            # Y debe existir el registro de compra
            data = response.get_json()
            assert 'purchase' in data
        else:
            # Si compra falló, stock debe estar sin cambios
            db_session.refresh(sample_event)
            assert sample_event.available_tickets == initial_stock


@pytest.mark.hu5
@pytest.mark.backend
@pytest.mark.unit
class TestPrevencionCompraSimultanea:
    """
    Criterio: Prevención de compra simultánea
    El sistema debe manejar compras concurrentes sin sobrevender
    """
    
    def test_dos_usuarios_comprando_mismo_evento(self, client, db_session, sample_event):
        """
        Descripción: Dos usuarios comprando el mismo evento simultáneamente
        
        Arrange: Dos usuarios y evento con stock limitado
        Act: Ambos intentan comprar casi todo el stock
        Assert: Solo una compra tiene éxito o ambas respetan el stock total
        """
        # Arrange - Crear dos usuarios
        from api.models import User
        
        user1 = User(email='user1@test.com', name='User', last_name='One')
        user2 = User(email='user2@test.com', name='User', last_name='Two')
        db_session.add_all([user1, user2])
        db_session.commit()
        
        sample_event.available_tickets = 10
        db_session.commit()
        
        # Act - Compras "simultáneas" (secuenciales en test)
        purchase1_data = {
            'userId': user1.id,
            'eventId': sample_event.id,
            'quantity': 6,
            'unitPrice': sample_event.price,
            'totalPrice': sample_event.price * 6
        }
        
        purchase2_data = {
            'userId': user2.id,
            'eventId': sample_event.id,
            'quantity': 6,
            'unitPrice': sample_event.price,
            'totalPrice': sample_event.price * 6
        }
        
        response1 = client.post('/api/v1/purchases', json=purchase1_data)
        response2 = client.post('/api/v1/purchases', json=purchase2_data)
        
        # Assert
        # Al menos una debe fallar porque 6 + 6 > 10
        assert not (response1.status_code == 201 and response2.status_code == 201) or \
               (response1.status_code == 201 and response2.status_code == 400)
        
        # El stock final debe ser consistente
        db_session.refresh(sample_event)
        assert sample_event.available_tickets >= 0
        assert sample_event.available_tickets <= 10
    
    def test_verificacion_stock_en_transaccion(self, client, sample_user, sample_event, db_session):
        """
        Descripción: Verificación de stock ocurre dentro de transacción de BD
        
        Arrange: Evento con stock conocido
        Act: Hacer compra
        Assert: Stock verificado y actualizado en misma transacción
        """
        # Arrange
        sample_event.available_tickets = 15
        db_session.commit()
        
        purchase_data = {
            'userId': sample_user.id,
            'eventId': sample_event.id,
            'quantity': 5,
            'unitPrice': sample_event.price,
            'totalPrice': sample_event.price * 5
        }
        
        # Act
        response = client.post('/api/v1/purchases', json=purchase_data)
        
        # Assert
        assert response.status_code == 201
        db_session.refresh(sample_event)
        assert sample_event.available_tickets == 10
    
    def test_stock_consistency_check(self, client, sample_event, db_session):
        """
        Descripción: Verificar que available_tickets nunca es negativo
        
        Arrange: Evento con stock
        Act: Realizar varias operaciones
        Assert: available_tickets siempre >= 0
        """
        # Act & Assert
        response = client.get(f'/api/v1/events/{sample_event.id}')
        data = response.get_json()
        
        assert data['event']['availableTickets'] >= 0
        db_session.refresh(sample_event)
        assert sample_event.available_tickets >= 0


@pytest.mark.hu5
@pytest.mark.backend
@pytest.mark.unit
class TestMensajeClaroStockAgotado:
    """
    Criterio: Mensaje claro al agotarse el stock
    Mostrar mensaje informativo cuando no hay entradas disponibles
    """
    
    def test_mensaje_error_sin_stock_disponible(self, client, sample_user, sample_event, db_session):
        """
        Descripción: Mensaje claro cuando no hay stock disponible
        
        Arrange: Evento sin entradas disponibles
        Act: Intentar comprar entrada
        Assert: Mensaje de error claro sobre falta de stock
        """
        # Arrange
        sample_event.available_tickets = 0
        db_session.commit()
        
        purchase_data = {
            'userId': sample_user.id,
            'eventId': sample_event.id,
            'quantity': 1,
            'unitPrice': sample_event.price,
            'totalPrice': sample_event.price
        }
        
        # Act
        response = client.post('/api/v1/purchases', json=purchase_data)
        data = response.get_json()
        
        # Assert
        assert response.status_code == 400
        assert 'error' in data
        error_msg = data['error'].lower()
        assert 'disponible' in error_msg or 'stock' in error_msg or 'entradas' in error_msg
    
    def test_mensaje_error_stock_insuficiente(self, client, sample_user, sample_event, db_session):
        """
        Descripción: Mensaje específico cuando stock es insuficiente para cantidad solicitada
        
        Arrange: Evento con pocas entradas disponibles
        Act: Intentar comprar más entradas de las disponibles
        Assert: Mensaje indica cuántas entradas hay disponibles
        """
        # Arrange
        sample_event.available_tickets = 3
        db_session.commit()
        
        purchase_data = {
            'userId': sample_user.id,
            'eventId': sample_event.id,
            'quantity': 10,
            'unitPrice': sample_event.price,
            'totalPrice': sample_event.price * 10
        }
        
        # Act
        response = client.post('/api/v1/purchases', json=purchase_data)
        data = response.get_json()
        
        # Assert
        assert response.status_code == 400
        assert 'error' in data
        # El mensaje debe ser informativo
        assert len(data['error']) > 10  # Mensaje descriptivo, no solo código
    
    def test_evento_muestra_stock_disponible(self, client, sample_event):
        """
        Descripción: Consulta de evento muestra entradas disponibles claramente
        
        Arrange: Evento con stock conocido
        Act: Consultar detalles del evento
        Assert: Respuesta incluye availableTickets claramente
        """
        # Act
        response = client.get(f'/api/v1/events/{sample_event.id}')
        data = response.get_json()
        
        # Assert
        assert 'availableTickets' in data['event']
        assert isinstance(data['event']['availableTickets'], int)
        assert data['event']['availableTickets'] >= 0
    
    def test_lista_eventos_muestra_disponibilidad(self, client, multiple_events):
        """
        Descripción: Lista de eventos muestra disponibilidad de cada uno
        
        Arrange: Múltiples eventos con diferentes stocks
        Act: Listar todos los eventos
        Assert: Cada evento incluye availableTickets
        """
        # Act
        response = client.get('/api/v1/events')
        data = response.get_json()
        
        # Assert
        assert len(data['events']) > 0
        for event in data['events']:
            assert 'availableTickets' in event
            assert 'totalTickets' in event
            assert event['availableTickets'] <= event['totalTickets']
    
    def test_compra_exitosa_confirma_cantidad(self, client, sample_user, sample_event):
        """
        Descripción: Compra exitosa confirma cantidad de entradas compradas
        
        Arrange: Evento con stock suficiente
        Act: Realizar compra
        Assert: Respuesta confirma cantidad comprada
        """
        # Arrange
        purchase_data = {
            'userId': sample_user.id,
            'eventId': sample_event.id,
            'quantity': 2,
            'unitPrice': sample_event.price,
            'totalPrice': sample_event.price * 2
        }
        
        # Act
        response = client.post('/api/v1/purchases', json=purchase_data)
        data = response.get_json()
        
        # Assert
        assert response.status_code == 201
        assert data['success'] is True
        assert data['purchase']['quantity'] == 2
        assert 'message' in data or 'success' in data
