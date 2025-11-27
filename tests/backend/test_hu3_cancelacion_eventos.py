"""
Tests para HU3: Cancelación de eventos dentro del perfil

Criterios de aceptación:
1. Cancelación disponible para eventos no realizados
2. Cancelación no permitida en eventos pasados
3. Confirmación de cancelación con modal
4. Actualización del stock tras cancelar
"""
import pytest
from datetime import datetime, timedelta
from api.models import Purchase, Event


@pytest.mark.hu3
@pytest.mark.backend
@pytest.mark.unit
class TestCancelacionDisponibleEventosNoRealizados:
    """
    Criterio: Cancelación disponible para eventos no realizados
    Solo se pueden cancelar compras de eventos futuros
    """
    
    def test_cancelar_compra_evento_futuro_exitoso(self, client, sample_user, sample_event, db_session):
        """
        Descripción: Verificar que se puede cancelar una compra de evento futuro
        
        Arrange: Compra completada de evento futuro
        Act: Hacer PUT a /api/v1/purchases/{id}/status con status='cancelled'
        Assert: Respuesta 200 y status actualizado a 'cancelled'
        """
        # Arrange
        purchase = Purchase(
            order_number='ORD-FUTURE-001',
            user_id=sample_user.id,
            event_id=sample_event.id,
            quantity=2,
            unit_price=35000.0,
            service_charge=1000.0,
            total_price=71000.0,
            status='completed',
            qr_code_data='QR-001'
        )
        db_session.add(purchase)
        db_session.commit()
        
        # Act
        response = client.put(
            f'/api/v1/purchases/{purchase.id}/status',
            json={'status': 'cancelled'}
        )
        data = response.get_json()
        
        # Assert
        assert response.status_code == 200
        assert data['success'] is True
        db_session.refresh(purchase)
        assert purchase.status == 'cancelled'
    
    def test_estado_cancelled_es_valido(self, client, sample_user, sample_event, db_session):
        """
        Descripción: Verificar que 'cancelled' es un estado válido
        
        Arrange: Compra con estado 'completed'
        Act: Actualizar a 'cancelled'
        Assert: Estado se acepta y actualiza correctamente
        """
        # Arrange
        purchase = Purchase(
            order_number='ORD-002',
            user_id=sample_user.id,
            event_id=sample_event.id,
            quantity=1,
            unit_price=35000.0,
            service_charge=1000.0,
            total_price=36000.0,
            status='completed',
            qr_code_data='QR-002'
        )
        db_session.add(purchase)
        db_session.commit()
        
        # Act
        response = client.put(
            f'/api/v1/purchases/{purchase.id}/status',
            json={'status': 'cancelled'}
        )
        
        # Assert
        assert response.status_code == 200
        db_session.refresh(purchase)
        assert purchase.status == 'cancelled'
    
    def test_compra_ya_cancelada_no_se_puede_cancelar_nuevamente(self, client, sample_user, sample_event, db_session):
        """
        Descripción: Verificar que una compra cancelada no se puede cancelar de nuevo
        
        Arrange: Compra con estado 'cancelled'
        Act: Intentar cancelar nuevamente
        Assert: Respuesta indica que ya está cancelada o mantiene el estado
        """
        # Arrange
        purchase = Purchase(
            order_number='ORD-003',
            user_id=sample_user.id,
            event_id=sample_event.id,
            quantity=1,
            unit_price=35000.0,
            service_charge=1000.0,
            total_price=36000.0,
            status='cancelled',
            qr_code_data='QR-003'
        )
        db_session.add(purchase)
        db_session.commit()
        
        # Act
        response = client.put(
            f'/api/v1/purchases/{purchase.id}/status',
            json={'status': 'cancelled'}
        )
        
        # Assert
        # Puede ser 200 (ya está cancelada) o 400 (no se puede cancelar de nuevo)
        assert response.status_code in [200, 400]
        db_session.refresh(purchase)
        assert purchase.status == 'cancelled'
    
    def test_obtener_compras_incluye_estado_cancelacion(self, client, sample_user, sample_event, db_session):
        """
        Descripción: Verificar que las compras canceladas aparecen en el historial
        
        Arrange: Usuario con compra cancelada
        Act: Obtener historial de compras
        Assert: Compra aparece con status='cancelled'
        """
        # Arrange
        purchase = Purchase(
            order_number='ORD-004',
            user_id=sample_user.id,
            event_id=sample_event.id,
            quantity=1,
            unit_price=35000.0,
            service_charge=1000.0,
            total_price=36000.0,
            status='cancelled',
            qr_code_data='QR-004'
        )
        db_session.add(purchase)
        db_session.commit()
        
        # Act
        response = client.get(f'/api/v1/purchases/user/{sample_user.id}')
        data = response.get_json()
        
        # Assert
        assert response.status_code == 200
        cancelled_purchase = next(
            (p for p in data['purchases'] if p['orderNumber'] == 'ORD-004'),
            None
        )
        assert cancelled_purchase is not None
        assert cancelled_purchase['status'] == 'cancelled'


@pytest.mark.hu3
@pytest.mark.backend
@pytest.mark.unit
class TestCancelacionNoPermitidaEventosPasados:
    """
    Criterio: Cancelación no permitida en eventos pasados
    Las compras de eventos ya realizados no se pueden cancelar
    """
    
    def test_cancelar_compra_evento_pasado_falla(self, client, sample_user, sample_past_event, db_session):
        """
        Descripción: Verificar que no se puede cancelar compra de evento pasado
        
        Arrange: Compra de evento con fecha pasada
        Act: Intentar cambiar status a 'cancelled'
        Assert: Respuesta 400 con mensaje de error
        """
        # Arrange
        purchase = Purchase(
            order_number='ORD-PAST-001',
            user_id=sample_user.id,
            event_id=sample_past_event.id,
            quantity=1,
            unit_price=25000.0,
            service_charge=1000.0,
            total_price=26000.0,
            status='completed',
            qr_code_data='QR-PAST-001'
        )
        db_session.add(purchase)
        db_session.commit()
        
        # Act
        response = client.put(
            f'/api/v1/purchases/{purchase.id}/status',
            json={'status': 'cancelled'}
        )
        data = response.get_json()
        
        # Assert
        assert response.status_code == 400
        assert 'error' in data
        assert 'pasado' in data['error'].lower() or 'realizado' in data['error'].lower()
    
    def test_evento_inactivo_no_permite_cancelacion(self, client, sample_user, db_session):
        """
        Descripción: Verificar que eventos inactivos no permiten cancelación
        
        Arrange: Compra de evento con is_active=False
        Act: Intentar cancelar
        Assert: Respuesta 400 o el estado permanece sin cambio
        """
        # Arrange
        inactive_event = Event(
            id='event-inactive',
            title='Evento Inactivo',
            artist='Artista',
            date='2023-05-01',
            time='20:00',
            venue='Lugar',
            location='Ciudad',
            price=30000.0,
            available_tickets=0,
            total_tickets=100,
            is_active=False
        )
        db_session.add(inactive_event)
        
        purchase = Purchase(
            order_number='ORD-INACTIVE-001',
            user_id=sample_user.id,
            event_id=inactive_event.id,
            quantity=1,
            unit_price=30000.0,
            service_charge=1000.0,
            total_price=31000.0,
            status='completed',
            qr_code_data='QR-INACTIVE'
        )
        db_session.add(purchase)
        db_session.commit()
        
        # Act
        response = client.put(
            f'/api/v1/purchases/{purchase.id}/status',
            json={'status': 'cancelled'}
        )
        
        # Assert
        assert response.status_code in [400, 403]
    
    def test_validar_fecha_evento_antes_cancelar(self, client, sample_user, db_session):
        """
        Descripción: Sistema debe validar fecha del evento antes de permitir cancelación
        
        Arrange: Evento con fecha pasada
        Act: Intentar cancelar compra
        Assert: Sistema rechaza la cancelación
        """
        # Arrange - Crear evento claramente pasado
        past_date = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
        past_event = Event(
            id='event-very-past',
            title='Evento Muy Pasado',
            artist='Artista Antiguo',
            date=past_date,
            time='19:00',
            venue='Teatro',
            location='Ciudad',
            price=20000.0,
            available_tickets=0,
            total_tickets=50,
            is_active=False
        )
        db_session.add(past_event)
        
        purchase = Purchase(
            order_number='ORD-VERY-PAST',
            user_id=sample_user.id,
            event_id=past_event.id,
            quantity=1,
            unit_price=20000.0,
            service_charge=1000.0,
            total_price=21000.0,
            status='completed',
            qr_code_data='QR-VERY-PAST'
        )
        db_session.add(purchase)
        db_session.commit()
        
        # Act
        response = client.put(
            f'/api/v1/purchases/{purchase.id}/status',
            json={'status': 'cancelled'}
        )
        
        # Assert
        assert response.status_code == 400


@pytest.mark.hu3
@pytest.mark.backend
@pytest.mark.unit
class TestConfirmacionCancelacion:
    """
    Criterio: Confirmación de cancelación con modal
    Debe existir un proceso de confirmación antes de cancelar
    
    Nota: Esta validación es principalmente de frontend, pero el backend
    debe confirmar que la cancelación es intencional
    """
    
    def test_cancelacion_requiere_campo_status(self, client, sample_user, sample_event, db_session):
        """
        Descripción: Verificar que la cancelación requiere campo explícito
        
        Arrange: Compra válida
        Act: Hacer PUT sin campo 'status'
        Assert: Respuesta 400 indicando campo requerido
        """
        # Arrange
        purchase = Purchase(
            order_number='ORD-005',
            user_id=sample_user.id,
            event_id=sample_event.id,
            quantity=1,
            unit_price=35000.0,
            service_charge=1000.0,
            total_price=36000.0,
            status='completed',
            qr_code_data='QR-005'
        )
        db_session.add(purchase)
        db_session.commit()
        
        # Act
        response = client.put(f'/api/v1/purchases/{purchase.id}/status', json={})
        data = response.get_json()
        
        # Assert
        assert response.status_code == 400
        assert 'error' in data
        assert 'status' in data['error'].lower()
    
    def test_solo_estados_validos_aceptados(self, client, sample_user, sample_event, db_session):
        """
        Descripción: Verificar que solo estados válidos son aceptados
        
        Arrange: Compra válida
        Act: Intentar actualizar con estado inválido
        Assert: Respuesta 400 con lista de estados válidos
        """
        # Arrange
        purchase = Purchase(
            order_number='ORD-006',
            user_id=sample_user.id,
            event_id=sample_event.id,
            quantity=1,
            unit_price=35000.0,
            service_charge=1000.0,
            total_price=36000.0,
            status='completed',
            qr_code_data='QR-006'
        )
        db_session.add(purchase)
        db_session.commit()
        
        # Act
        response = client.put(
            f'/api/v1/purchases/{purchase.id}/status',
            json={'status': 'invalid_status'}
        )
        data = response.get_json()
        
        # Assert
        assert response.status_code == 400
        assert 'error' in data
        assert 'inválido' in data['error'].lower() or 'invalid' in data['error'].lower()
    
    def test_cambio_estado_es_permanente(self, client, sample_user, sample_event, db_session):
        """
        Descripción: Verificar que una vez cancelada, la compra queda registrada así
        
        Arrange: Compra completada
        Act: Cancelar la compra
        Assert: Estado 'cancelled' persiste en la base de datos
        """
        # Arrange
        purchase = Purchase(
            order_number='ORD-007',
            user_id=sample_user.id,
            event_id=sample_event.id,
            quantity=1,
            unit_price=35000.0,
            service_charge=1000.0,
            total_price=36000.0,
            status='completed',
            qr_code_data='QR-007'
        )
        db_session.add(purchase)
        db_session.commit()
        
        # Act
        client.put(
            f'/api/v1/purchases/{purchase.id}/status',
            json={'status': 'cancelled'}
        )
        
        # Assert - Obtener de nuevo y verificar
        response = client.get(f'/api/v1/purchases/{purchase.id}')
        data = response.get_json()
        assert data['purchase']['status'] == 'cancelled'


@pytest.mark.hu3
@pytest.mark.backend
@pytest.mark.unit
class TestActualizacionStockTrasCancelar:
    """
    Criterio: Actualización del stock tras cancelar
    Al cancelar, las entradas deben volver al stock disponible
    """
    
    def test_stock_aumenta_al_cancelar_compra(self, client, sample_user, sample_event, db_session):
        """
        Descripción: Verificar que el stock disponible aumenta al cancelar
        
        Arrange: Evento con stock reducido y compra completada
        Act: Cancelar la compra
        Assert: available_tickets aumenta en la cantidad comprada
        """
        # Arrange
        initial_available = sample_event.available_tickets
        quantity_purchased = 3
        
        # Simular que se hizo una compra (reducir stock)
        sample_event.available_tickets -= quantity_purchased
        
        purchase = Purchase(
            order_number='ORD-STOCK-001',
            user_id=sample_user.id,
            event_id=sample_event.id,
            quantity=quantity_purchased,
            unit_price=35000.0,
            service_charge=1000.0,
            total_price=106000.0,
            status='completed',
            qr_code_data='QR-STOCK-001'
        )
        db_session.add(purchase)
        db_session.commit()
        
        stock_before_cancel = sample_event.available_tickets
        
        # Act
        response = client.put(
            f'/api/v1/purchases/{purchase.id}/status',
            json={'status': 'cancelled'}
        )
        
        # Assert
        assert response.status_code == 200
        db_session.refresh(sample_event)
        assert sample_event.available_tickets == stock_before_cancel + quantity_purchased
    
    def test_stock_no_excede_total_tickets(self, client, sample_user, sample_event, db_session):
        """
        Descripción: Verificar que el stock no excede el total de tickets al cancelar
        
        Arrange: Evento cerca del total de tickets
        Act: Cancelar compra
        Assert: available_tickets no supera total_tickets
        """
        # Arrange
        sample_event.available_tickets = sample_event.total_tickets - 1
        
        purchase = Purchase(
            order_number='ORD-STOCK-002',
            user_id=sample_user.id,
            event_id=sample_event.id,
            quantity=1,
            unit_price=35000.0,
            service_charge=1000.0,
            total_price=36000.0,
            status='completed',
            qr_code_data='QR-STOCK-002'
        )
        db_session.add(purchase)
        db_session.commit()
        
        # Act
        client.put(
            f'/api/v1/purchases/{purchase.id}/status',
            json={'status': 'cancelled'}
        )
        
        # Assert
        db_session.refresh(sample_event)
        assert sample_event.available_tickets <= sample_event.total_tickets
    
    def test_multiples_cancelaciones_actualizan_stock_correctamente(self, client, sample_user, sample_event, db_session):
        """
        Descripción: Verificar que múltiples cancelaciones actualizan el stock correctamente
        
        Arrange: Múltiples compras del mismo evento
        Act: Cancelar todas las compras
        Assert: Stock se incrementa correctamente por cada cancelación
        """
        # Arrange
        initial_stock = sample_event.available_tickets
        
        purchases = []
        for i in range(3):
            sample_event.available_tickets -= 2  # Simular compra
            purchase = Purchase(
                order_number=f'ORD-MULTI-{i}',
                user_id=sample_user.id,
                event_id=sample_event.id,
                quantity=2,
                unit_price=35000.0,
                service_charge=1000.0,
                total_price=71000.0,
                status='completed',
                qr_code_data=f'QR-MULTI-{i}'
            )
            purchases.append(purchase)
            db_session.add(purchase)
        
        db_session.commit()
        
        # Act - Cancelar todas las compras
        for purchase in purchases:
            client.put(
                f'/api/v1/purchases/{purchase.id}/status',
                json={'status': 'cancelled'}
            )
        
        # Assert
        db_session.refresh(sample_event)
        # Se devolvieron 6 entradas (3 compras x 2 entradas)
        expected_stock = initial_stock - 6 + 6  # Restadas y luego devueltas
        assert sample_event.available_tickets == expected_stock
    
    def test_cancelacion_actualiza_stock_atomicamente(self, client, sample_user, sample_event, db_session):
        """
        Descripción: Verificar que la actualización de stock y estado es atómica
        
        Arrange: Compra válida
        Act: Cancelar compra
        Assert: Status y stock se actualizan en la misma transacción
        """
        # Arrange
        stock_before = sample_event.available_tickets
        sample_event.available_tickets -= 5
        
        purchase = Purchase(
            order_number='ORD-ATOMIC-001',
            user_id=sample_user.id,
            event_id=sample_event.id,
            quantity=5,
            unit_price=35000.0,
            service_charge=1000.0,
            total_price=176000.0,
            status='completed',
            qr_code_data='QR-ATOMIC'
        )
        db_session.add(purchase)
        db_session.commit()
        
        # Act
        response = client.put(
            f'/api/v1/purchases/{purchase.id}/status',
            json={'status': 'cancelled'}
        )
        
        # Assert
        assert response.status_code == 200
        
        # Verificar en una nueva consulta
        db_session.refresh(purchase)
        db_session.refresh(sample_event)
        
        assert purchase.status == 'cancelled'
        assert sample_event.available_tickets == stock_before
