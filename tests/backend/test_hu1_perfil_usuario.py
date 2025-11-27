"""
Tests para HU1: Página de perfil del usuario

Criterios de aceptación:
1. Visualización de datos personales
2. Visualización del historial de compras
3. Acceso restringido
4. Descarga de entradas en PDF
"""
import pytest
from api.models import User, Purchase


@pytest.mark.hu1
@pytest.mark.backend
@pytest.mark.unit
class TestVisualizacionDatosPersonales:
    """
    Criterio: Visualización de datos personales
    El usuario debe poder ver sus datos personales en su perfil
    """
    
    def test_obtener_datos_usuario_existente(self, client, sample_user):
        """
        Descripción: Verificar que se pueden obtener los datos de un usuario existente
        
        Arrange: Usuario registrado en la base de datos
        Act: Hacer GET a /api/v1/users/{user_id}
        Assert: Respuesta 200 con datos del usuario correctos
        """
        # Act
        response = client.get(f'/api/v1/users/{sample_user.id}')
        data = response.get_json()
        
        # Assert
        assert response.status_code == 200
        assert data['success'] is True
        assert data['user']['email'] == 'test@example.com'
        assert data['user']['name'] == 'John'
        assert data['user']['lastName'] == 'Doe'
        assert data['user']['isAdmin'] is False
        assert 'id' in data['user']
        assert 'createdAt' in data['user']
    
    def test_obtener_datos_usuario_por_email(self, client, sample_user):
        """
        Descripción: Verificar que se puede obtener un usuario por su email
        
        Arrange: Usuario registrado con email específico
        Act: Hacer GET a /api/v1/users/email/{email}
        Assert: Respuesta 200 con datos correctos del usuario
        """
        # Act
        response = client.get(f'/api/v1/users/email/{sample_user.email}')
        data = response.get_json()
        
        # Assert
        assert response.status_code == 200
        assert data['success'] is True
        assert data['user']['email'] == sample_user.email
        assert data['user']['id'] == sample_user.id
    
    def test_obtener_datos_usuario_inexistente(self, client):
        """
        Descripción: Verificar manejo de error al buscar usuario inexistente
        
        Arrange: Sin usuario en la base de datos
        Act: Hacer GET a /api/v1/users/{user_id_invalido}
        Assert: Respuesta 404 con mensaje de error
        """
        # Act
        response = client.get('/api/v1/users/99999')
        data = response.get_json()
        
        # Assert
        assert response.status_code == 404
        assert 'error' in data
        assert 'no encontrado' in data['error'].lower()
    
    def test_datos_usuario_incluyen_fecha_creacion(self, client, sample_user):
        """
        Descripción: Verificar que los datos incluyen timestamp de creación
        
        Arrange: Usuario creado en la base de datos
        Act: Obtener datos del usuario
        Assert: Campo createdAt está presente y no es nulo
        """
        # Act
        response = client.get(f'/api/v1/users/{sample_user.id}')
        data = response.get_json()
        
        # Assert
        assert 'createdAt' in data['user']
        assert data['user']['createdAt'] is not None


@pytest.mark.hu1
@pytest.mark.backend
@pytest.mark.unit
class TestVisualizacionHistorialCompras:
    """
    Criterio: Visualización del historial de compras
    El usuario debe poder ver todas sus compras realizadas
    """
    
    def test_obtener_historial_compras_usuario(self, client, sample_user, sample_purchase):
        """
        Descripción: Verificar que un usuario puede obtener su historial de compras
        
        Arrange: Usuario con al menos una compra registrada
        Act: Hacer GET a /api/v1/purchases/user/{user_id}
        Assert: Respuesta 200 con lista de compras del usuario
        """
        # Act
        response = client.get(f'/api/v1/purchases/user/{sample_user.id}')
        data = response.get_json()
        
        # Assert
        assert response.status_code == 200
        assert data['success'] is True
        assert 'purchases' in data
        assert len(data['purchases']) >= 1
        assert data['purchases'][0]['orderNumber'] == sample_purchase.order_number
        assert data['purchases'][0]['userId'] == sample_user.id
    
    def test_historial_vacio_usuario_sin_compras(self, client, sample_user):
        """
        Descripción: Verificar que un usuario sin compras recibe lista vacía
        
        Arrange: Usuario sin compras registradas
        Act: Hacer GET a /api/v1/purchases/user/{user_id}
        Assert: Respuesta 200 con lista vacía
        """
        # Act
        response = client.get(f'/api/v1/purchases/user/{sample_user.id}')
        data = response.get_json()
        
        # Assert
        assert response.status_code == 200
        assert data['success'] is True
        assert 'purchases' in data
        assert len(data['purchases']) == 0
    
    def test_historial_incluye_detalles_compra(self, client, sample_user, sample_purchase):
        """
        Descripción: Verificar que cada compra incluye todos los detalles necesarios
        
        Arrange: Usuario con compra completa
        Act: Obtener historial de compras
        Assert: Cada compra incluye cantidad, precio, evento, fecha, etc.
        """
        # Act
        response = client.get(f'/api/v1/purchases/user/{sample_user.id}')
        data = response.get_json()
        
        # Assert
        purchase = data['purchases'][0]
        assert 'orderNumber' in purchase
        assert 'eventId' in purchase
        assert 'quantity' in purchase
        assert 'unitPrice' in purchase
        assert 'totalPrice' in purchase
        assert 'status' in purchase
        assert 'purchaseDate' in purchase
        assert purchase['quantity'] == 2
        assert purchase['totalPrice'] == 71000.0
    
    def test_historial_ordenado_por_fecha_descendente(self, client, sample_user, db_session, sample_event):
        """
        Descripción: Verificar que el historial está ordenado por fecha más reciente primero
        
        Arrange: Usuario con múltiples compras en diferentes fechas
        Act: Obtener historial de compras
        Assert: Lista ordenada por fecha descendente
        """
        # Arrange - Crear múltiples compras
        from datetime import datetime, timedelta
        
        purchase1 = Purchase(
            order_number='ORD-001',
            user_id=sample_user.id,
            event_id=sample_event.id,
            quantity=1,
            unit_price=35000.0,
            service_charge=1000.0,
            total_price=36000.0,
            status='completed',
            qr_code_data='QR-001'
        )
        purchase1.purchase_date = datetime.utcnow() - timedelta(days=2)
        
        purchase2 = Purchase(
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
        purchase2.purchase_date = datetime.utcnow()
        
        db_session.add(purchase1)
        db_session.add(purchase2)
        db_session.commit()
        
        # Act
        response = client.get(f'/api/v1/purchases/user/{sample_user.id}')
        data = response.get_json()
        
        # Assert
        assert len(data['purchases']) >= 2
        # La compra más reciente debe estar primera
        assert data['purchases'][0]['orderNumber'] == 'ORD-002'
    
    def test_historial_usuario_inexistente(self, client):
        """
        Descripción: Verificar error al obtener historial de usuario inexistente
        
        Arrange: Sin usuario en la base de datos
        Act: Hacer GET a /api/v1/purchases/user/{user_id_invalido}
        Assert: Respuesta 404 con mensaje de error
        """
        # Act
        response = client.get('/api/v1/purchases/user/99999')
        data = response.get_json()
        
        # Assert
        assert response.status_code == 404
        assert 'error' in data


@pytest.mark.hu1
@pytest.mark.backend
@pytest.mark.unit
class TestAccesoRestringido:
    """
    Criterio: Acceso restringido
    Solo el usuario propietario debe poder acceder a su perfil
    """
    
    def test_usuario_puede_acceder_su_propio_perfil(self, client, sample_user):
        """
        Descripción: Verificar que un usuario puede acceder a su propio perfil
        
        Arrange: Usuario autenticado con ID válido
        Act: Hacer GET a /api/v1/users/{su_propio_id}
        Assert: Respuesta 200 con sus datos
        """
        # Act
        response = client.get(f'/api/v1/users/{sample_user.id}')
        data = response.get_json()
        
        # Assert
        assert response.status_code == 200
        assert data['user']['id'] == sample_user.id
        assert data['user']['email'] == sample_user.email
    
    def test_usuario_puede_acceder_sus_propias_compras(self, client, sample_user, sample_purchase):
        """
        Descripción: Verificar que un usuario puede acceder a sus propias compras
        
        Arrange: Usuario con compras registradas
        Act: Obtener compras del usuario
        Assert: Solo se devuelven las compras de ese usuario
        """
        # Act
        response = client.get(f'/api/v1/purchases/user/{sample_user.id}')
        data = response.get_json()
        
        # Assert
        assert response.status_code == 200
        assert all(p['userId'] == sample_user.id for p in data['purchases'])
    
    def test_datos_sensibles_no_expuestos(self, client, sample_user):
        """
        Descripción: Verificar que datos sensibles como password no se exponen
        
        Arrange: Usuario con datos en la base de datos
        Act: Obtener datos del usuario
        Assert: No se incluyen campos sensibles en la respuesta
        """
        # Act
        response = client.get(f'/api/v1/users/{sample_user.id}')
        data = response.get_json()
        
        # Assert
        assert 'passwordHash' not in data['user']
        assert 'password' not in data['user']
        assert 'password_hash' not in data['user']


@pytest.mark.hu1
@pytest.mark.backend
@pytest.mark.unit
class TestDescargaEntradasPDF:
    """
    Criterio: Descarga de entradas en PDF
    El usuario debe poder descargar sus entradas en formato PDF
    """
    
    def test_obtener_compra_por_numero_orden(self, client, sample_purchase):
        """
        Descripción: Verificar que se puede obtener una compra por número de orden
        
        Arrange: Compra registrada con número de orden único
        Act: Hacer GET a /api/v1/purchases/order/{order_number}
        Assert: Respuesta 200 con datos de la compra
        """
        # Act
        response = client.get(f'/api/v1/purchases/order/{sample_purchase.order_number}')
        data = response.get_json()
        
        # Assert
        assert response.status_code == 200
        assert data['success'] is True
        assert data['purchase']['orderNumber'] == sample_purchase.order_number
    
    def test_compra_incluye_qr_code_data(self, client, sample_purchase):
        """
        Descripción: Verificar que la compra incluye datos para generar QR
        
        Arrange: Compra con qr_code_data configurado
        Act: Obtener datos de la compra
        Assert: Campo qrCodeData está presente y contiene información
        """
        # Act
        response = client.get(f'/api/v1/purchases/order/{sample_purchase.order_number}')
        data = response.get_json()
        
        # Assert
        assert 'qrCodeData' in data['purchase']
        assert data['purchase']['qrCodeData'] is not None
        assert len(data['purchase']['qrCodeData']) > 0
        # Verificar formato del QR
        qr_data = data['purchase']['qrCodeData']
        assert 'ORD:' in qr_data
        assert 'USER:' in qr_data
        assert 'QTY:' in qr_data
    
    def test_obtener_compra_inexistente(self, client):
        """
        Descripción: Verificar error al buscar compra que no existe
        
        Arrange: Sin compra con ese número de orden
        Act: Hacer GET con número de orden inválido
        Assert: Respuesta 404 con mensaje de error
        """
        # Act
        response = client.get('/api/v1/purchases/order/ORD-INEXISTENTE')
        data = response.get_json()
        
        # Assert
        assert response.status_code == 404
        assert 'error' in data
        assert 'no encontrada' in data['error'].lower()
    
    def test_compra_incluye_datos_evento_para_pdf(self, client, sample_purchase):
        """
        Descripción: Verificar que la compra incluye ID del evento para generar PDF
        
        Arrange: Compra asociada a un evento
        Act: Obtener datos de la compra
        Assert: Campo eventId está presente
        """
        # Act
        response = client.get(f'/api/v1/purchases/order/{sample_purchase.order_number}')
        data = response.get_json()
        
        # Assert
        assert 'eventId' in data['purchase']
        assert data['purchase']['eventId'] is not None
    
    def test_compra_completada_permite_descarga(self, client, sample_purchase):
        """
        Descripción: Solo compras con estado 'completed' permiten descarga
        
        Arrange: Compra con estado 'completed'
        Act: Obtener datos de la compra
        Assert: Estado es 'completed'
        """
        # Act
        response = client.get(f'/api/v1/purchases/order/{sample_purchase.order_number}')
        data = response.get_json()
        
        # Assert
        assert data['purchase']['status'] == 'completed'
