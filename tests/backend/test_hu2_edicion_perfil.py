"""
Tests para HU2: Edición del perfil del usuario

Criterios de aceptación:
1. Actualización exitosa de datos
2. Validación de campos obligatorios
3. Validación de formato de email
4. Prevención de edición de RUT
"""
import pytest
import re
from api.models import User


@pytest.mark.hu2
@pytest.mark.backend
@pytest.mark.unit
class TestActualizacionExitosaDatos:
    """
    Criterio: Actualización exitosa de datos
    El usuario debe poder actualizar su información personal
    """
    
    def test_actualizar_nombre_usuario(self, client, sample_user, db_session):
        """
        Descripción: Verificar que se puede actualizar el nombre del usuario
        
        Arrange: Usuario existente con nombre inicial
        Act: Hacer PUT a /api/v1/users/{user_id} con nuevo nombre
        Assert: Respuesta 200 y nombre actualizado en BD
        """
        # Arrange
        new_data = {
            'name': 'Jane',
            'lastName': sample_user.last_name,
            'email': sample_user.email
        }
        
        # Act
        response = client.put(f'/api/v1/users/{sample_user.id}', json=new_data)
        data = response.get_json()
        
        # Assert
        assert response.status_code == 200
        assert data['success'] is True
        
        # Verificar en BD
        db_session.refresh(sample_user)
        assert sample_user.name == 'Jane'
    
    def test_actualizar_apellido_usuario(self, client, sample_user, db_session):
        """
        Descripción: Verificar que se puede actualizar el apellido del usuario
        
        Arrange: Usuario existente con apellido inicial
        Act: Hacer PUT con nuevo apellido
        Assert: Apellido actualizado correctamente
        """
        # Arrange
        new_data = {
            'name': sample_user.name,
            'lastName': 'Smith',
            'email': sample_user.email
        }
        
        # Act
        response = client.put(f'/api/v1/users/{sample_user.id}', json=new_data)
        
        # Assert
        assert response.status_code == 200
        db_session.refresh(sample_user)
        assert sample_user.last_name == 'Smith'
    
    def test_actualizar_email_usuario(self, client, sample_user, db_session):
        """
        Descripción: Verificar que se puede actualizar el email del usuario
        
        Arrange: Usuario con email inicial
        Act: Hacer PUT con nuevo email válido
        Assert: Email actualizado correctamente
        """
        # Arrange
        new_email = 'newemail@example.com'
        new_data = {
            'name': sample_user.name,
            'lastName': sample_user.last_name,
            'email': new_email
        }
        
        # Act
        response = client.put(f'/api/v1/users/{sample_user.id}', json=new_data)
        
        # Assert
        assert response.status_code == 200
        db_session.refresh(sample_user)
        assert sample_user.email == new_email
    
    def test_actualizar_multiples_campos_simultaneamente(self, client, sample_user, db_session):
        """
        Descripción: Verificar que se pueden actualizar múltiples campos a la vez
        
        Arrange: Usuario existente
        Act: Hacer PUT con múltiples campos actualizados
        Assert: Todos los campos se actualizan correctamente
        """
        # Arrange
        new_data = {
            'name': 'UpdatedName',
            'lastName': 'UpdatedLastName',
            'email': 'updated@example.com'
        }
        
        # Act
        response = client.put(f'/api/v1/users/{sample_user.id}', json=new_data)
        data = response.get_json()
        
        # Assert
        assert response.status_code == 200
        db_session.refresh(sample_user)
        assert sample_user.name == 'UpdatedName'
        assert sample_user.last_name == 'UpdatedLastName'
        assert sample_user.email == 'updated@example.com'
    
    def test_actualizacion_mantiene_fecha_creacion(self, client, sample_user, db_session):
        """
        Descripción: Verificar que la fecha de creación no cambia al actualizar
        
        Arrange: Usuario con fecha de creación original
        Act: Actualizar datos del usuario
        Assert: created_at permanece sin cambios
        """
        # Arrange
        original_created_at = sample_user.created_at
        new_data = {
            'name': 'NewName',
            'lastName': sample_user.last_name,
            'email': sample_user.email
        }
        
        # Act
        client.put(f'/api/v1/users/{sample_user.id}', json=new_data)
        
        # Assert
        db_session.refresh(sample_user)
        assert sample_user.created_at == original_created_at
    
    def test_actualizacion_usuario_inexistente(self, client):
        """
        Descripción: Verificar error al intentar actualizar usuario que no existe
        
        Arrange: Sin usuario en la BD
        Act: Hacer PUT con ID inexistente
        Assert: Respuesta 404 con mensaje de error
        """
        # Arrange
        new_data = {
            'name': 'Test',
            'lastName': 'User',
            'email': 'test@example.com'
        }
        
        # Act
        response = client.put('/api/v1/users/99999', json=new_data)
        data = response.get_json()
        
        # Assert
        assert response.status_code == 404
        assert 'error' in data


@pytest.mark.hu2
@pytest.mark.backend
@pytest.mark.unit
class TestValidacionCamposObligatorios:
    """
    Criterio: Validación de campos obligatorios
    Los campos nombre, apellido y email son obligatorios
    """
    
    def test_actualizar_sin_nombre_falla(self, client, sample_user):
        """
        Descripción: Verificar que falla al intentar actualizar sin nombre
        
        Arrange: Usuario existente
        Act: Hacer PUT sin campo 'name'
        Assert: Respuesta 400 con error de validación
        """
        # Arrange
        incomplete_data = {
            'lastName': 'Doe',
            'email': 'test@example.com'
        }
        
        # Act
        response = client.put(f'/api/v1/users/{sample_user.id}', json=incomplete_data)
        data = response.get_json()
        
        # Assert
        assert response.status_code == 400
        assert 'error' in data
        assert 'name' in data['error'].lower() or 'nombre' in data['error'].lower()
    
    def test_actualizar_sin_apellido_falla(self, client, sample_user):
        """
        Descripción: Verificar que falla al intentar actualizar sin apellido
        
        Arrange: Usuario existente
        Act: Hacer PUT sin campo 'lastName'
        Assert: Respuesta 400 con error de validación
        """
        # Arrange
        incomplete_data = {
            'name': 'John',
            'email': 'test@example.com'
        }
        
        # Act
        response = client.put(f'/api/v1/users/{sample_user.id}', json=incomplete_data)
        data = response.get_json()
        
        # Assert
        assert response.status_code == 400
        assert 'error' in data
        assert 'lastname' in data['error'].lower() or 'apellido' in data['error'].lower()
    
    def test_actualizar_sin_email_falla(self, client, sample_user):
        """
        Descripción: Verificar que falla al intentar actualizar sin email
        
        Arrange: Usuario existente
        Act: Hacer PUT sin campo 'email'
        Assert: Respuesta 400 con error de validación
        """
        # Arrange
        incomplete_data = {
            'name': 'John',
            'lastName': 'Doe'
        }
        
        # Act
        response = client.put(f'/api/v1/users/{sample_user.id}', json=incomplete_data)
        data = response.get_json()
        
        # Assert
        assert response.status_code == 400
        assert 'error' in data
        assert 'email' in data['error'].lower()
    
    def test_actualizar_con_nombre_vacio_falla(self, client, sample_user):
        """
        Descripción: Verificar que un nombre vacío no es aceptado
        
        Arrange: Usuario existente
        Act: Hacer PUT con nombre vacío
        Assert: Respuesta 400 con error de validación
        """
        # Arrange
        invalid_data = {
            'name': '',
            'lastName': 'Doe',
            'email': 'test@example.com'
        }
        
        # Act
        response = client.put(f'/api/v1/users/{sample_user.id}', json=invalid_data)
        data = response.get_json()
        
        # Assert
        assert response.status_code == 400
        assert 'error' in data
    
    def test_actualizar_con_apellido_vacio_falla(self, client, sample_user):
        """
        Descripción: Verificar que un apellido vacío no es aceptado
        
        Arrange: Usuario existente
        Act: Hacer PUT con apellido vacío
        Assert: Respuesta 400 con error de validación
        """
        # Arrange
        invalid_data = {
            'name': 'John',
            'lastName': '',
            'email': 'test@example.com'
        }
        
        # Act
        response = client.put(f'/api/v1/users/{sample_user.id}', json=invalid_data)
        data = response.get_json()
        
        # Assert
        assert response.status_code == 400
        assert 'error' in data


@pytest.mark.hu2
@pytest.mark.backend
@pytest.mark.unit
class TestValidacionFormatoEmail:
    """
    Criterio: Validación de formato de email
    El email debe tener un formato válido
    """
    
    def test_actualizar_con_email_sin_arroba_falla(self, client, sample_user):
        """
        Descripción: Verificar que un email sin @ es rechazado
        
        Arrange: Usuario existente
        Act: Hacer PUT con email sin @
        Assert: Respuesta 400 con error de formato
        """
        # Arrange
        invalid_data = {
            'name': 'John',
            'lastName': 'Doe',
            'email': 'invalidemail.com'
        }
        
        # Act
        response = client.put(f'/api/v1/users/{sample_user.id}', json=invalid_data)
        data = response.get_json()
        
        # Assert
        assert response.status_code == 400
        assert 'error' in data
        assert 'email' in data['error'].lower() or 'formato' in data['error'].lower()
    
    def test_actualizar_con_email_sin_dominio_falla(self, client, sample_user):
        """
        Descripción: Verificar que un email sin dominio es rechazado
        
        Arrange: Usuario existente
        Act: Hacer PUT con email sin dominio
        Assert: Respuesta 400 con error de formato
        """
        # Arrange
        invalid_data = {
            'name': 'John',
            'lastName': 'Doe',
            'email': 'user@'
        }
        
        # Act
        response = client.put(f'/api/v1/users/{sample_user.id}', json=invalid_data)
        data = response.get_json()
        
        # Assert
        assert response.status_code == 400
        assert 'error' in data
    
    def test_actualizar_con_email_valido_exito(self, client, sample_user, db_session):
        """
        Descripción: Verificar que emails con formato válido son aceptados
        
        Arrange: Usuario existente
        Act: Hacer PUT con email válido
        Assert: Respuesta 200 y email actualizado
        """
        # Arrange
        valid_emails = [
            'valid@example.com',
            'user.name@example.com',
            'user+tag@example.co.uk',
            'user123@subdomain.example.com'
        ]
        
        for valid_email in valid_emails:
            # Arrange
            valid_data = {
                'name': 'John',
                'lastName': 'Doe',
                'email': valid_email
            }
            
            # Act
            response = client.put(f'/api/v1/users/{sample_user.id}', json=valid_data)
            
            # Assert
            assert response.status_code == 200
            db_session.refresh(sample_user)
            assert sample_user.email == valid_email
    
    def test_actualizar_con_email_duplicado_falla(self, client, sample_user, db_session):
        """
        Descripción: Verificar que no se puede usar un email ya registrado por otro usuario
        
        Arrange: Dos usuarios en la BD con emails diferentes
        Act: Intentar actualizar usuario A con el email de usuario B
        Assert: Respuesta 409 (conflicto) con mensaje de error
        """
        # Arrange - Crear segundo usuario
        other_user = User(
            email='other@example.com',
            name='Other',
            last_name='User',
            is_admin=False
        )
        db_session.add(other_user)
        db_session.commit()
        
        # Intentar usar el email del otro usuario
        conflicting_data = {
            'name': sample_user.name,
            'lastName': sample_user.last_name,
            'email': 'other@example.com'
        }
        
        # Act
        response = client.put(f'/api/v1/users/{sample_user.id}', json=conflicting_data)
        data = response.get_json()
        
        # Assert
        assert response.status_code == 409
        assert 'error' in data
    
    def test_actualizar_con_email_espacios_falla(self, client, sample_user):
        """
        Descripción: Verificar que emails con espacios son rechazados
        
        Arrange: Usuario existente
        Act: Hacer PUT con email conteniendo espacios
        Assert: Respuesta 400 con error
        """
        # Arrange
        invalid_data = {
            'name': 'John',
            'lastName': 'Doe',
            'email': 'user name@example.com'
        }
        
        # Act
        response = client.put(f'/api/v1/users/{sample_user.id}', json=invalid_data)
        data = response.get_json()
        
        # Assert
        assert response.status_code == 400
        assert 'error' in data


@pytest.mark.hu2
@pytest.mark.backend
@pytest.mark.unit
class TestPrevencionEdicionRUT:
    """
    Criterio: Prevención de edición de RUT
    El RUT del usuario no debe poder ser modificado
    
    Nota: Según el modelo actual, no hay campo RUT en User.
    Estos tests asumen que se agregará o que el email actúa como identificador único.
    """
    
    def test_rut_no_presente_en_datos_actualizables(self, client, sample_user):
        """
        Descripción: Verificar que el RUT no está en los campos actualizables
        
        Arrange: Usuario existente
        Act: Intentar actualizar con campo 'rut'
        Assert: Campo RUT es ignorado o genera error
        """
        # Arrange
        data_with_rut = {
            'name': 'John',
            'lastName': 'Doe',
            'email': 'test@example.com',
            'rut': '12345678-9'  # Intentar agregar/modificar RUT
        }
        
        # Act
        response = client.put(f'/api/v1/users/{sample_user.id}', json=data_with_rut)
        data = response.get_json()
        
        # Assert
        # El campo RUT debe ser ignorado (status 200 pero sin efecto)
        # o rechazado (status 400)
        assert response.status_code in [200, 400]
        
        # Si la respuesta es exitosa, verificar que el usuario no tiene campo RUT modificable
        if response.status_code == 200:
            assert 'rut' not in data.get('user', {})
    
    def test_id_usuario_no_modificable(self, client, sample_user, db_session):
        """
        Descripción: Verificar que el ID del usuario no se puede modificar
        
        Arrange: Usuario con ID específico
        Act: Intentar actualizar enviando un nuevo ID
        Assert: ID permanece sin cambios
        """
        # Arrange
        original_id = sample_user.id
        data_with_id = {
            'id': 99999,
            'name': 'John',
            'lastName': 'Doe',
            'email': 'test@example.com'
        }
        
        # Act
        response = client.put(f'/api/v1/users/{sample_user.id}', json=data_with_id)
        
        # Assert
        db_session.refresh(sample_user)
        assert sample_user.id == original_id
        assert sample_user.id != 99999
    
    def test_campos_inmutables_permanecen_sin_cambios(self, client, sample_user, db_session):
        """
        Descripción: Verificar que campos de sistema no se pueden modificar por el usuario
        
        Arrange: Usuario con campos de sistema (id, created_at)
        Act: Intentar actualizar campos inmutables
        Assert: Campos permanecen sin cambios
        """
        # Arrange
        original_id = sample_user.id
        original_created_at = sample_user.created_at
        
        data_with_system_fields = {
            'name': 'UpdatedName',
            'lastName': 'Doe',
            'email': 'test@example.com',
            'id': 99999,
            'createdAt': '2020-01-01T00:00:00',
            'isAdmin': True  # Intentar hacerse admin
        }
        
        # Act
        client.put(f'/api/v1/users/{sample_user.id}', json=data_with_system_fields)
        
        # Assert
        db_session.refresh(sample_user)
        assert sample_user.id == original_id
        assert sample_user.created_at == original_created_at
        # El usuario no debe poder hacerse admin a sí mismo
        assert sample_user.is_admin is False
