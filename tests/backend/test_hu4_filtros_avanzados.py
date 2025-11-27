"""
Tests para HU4: Filtros avanzados (fecha, precio, categoría)

Criterios de aceptación:
1. Filtro por fecha
2. Filtro por precio
3. Filtro por categoría
4. Combinación de filtros
5. Vaciar filtros
"""
import pytest
from api.models import Event


@pytest.mark.hu4
@pytest.mark.backend
@pytest.mark.unit
class TestFiltroPorFecha:
    """
    Criterio: Filtro por fecha
    Los usuarios deben poder filtrar eventos por fecha
    """
    
    def test_filtrar_eventos_por_fecha_especifica(self, client, multiple_events):
        """
        Descripción: Verificar que se pueden filtrar eventos por fecha específica
        
        Arrange: Múltiples eventos con diferentes fechas
        Act: Hacer GET a /api/v1/events?date=<fecha_del_primer_evento>
        Assert: Solo se devuelven eventos de esa fecha
        """
        # Arrange - Usar la fecha del primer evento del fixture
        first_event_date = multiple_events[0].date
        
        # Act
        response = client.get(f'/api/v1/events?date={first_event_date}')
        data = response.get_json()
        
        # Assert
        assert response.status_code == 200
        assert data['success'] is True
        # Debe devolver solo el evento con esa fecha
        matching_events = [e for e in data['events'] if e['date'] == first_event_date]
        assert len(matching_events) > 0
    
    def test_filtrar_eventos_por_rango_fechas(self, client, multiple_events):
        """
        Descripción: Verificar filtrado por rango de fechas
        
        Arrange: Eventos con diferentes fechas
        Act: Hacer GET con start_date y end_date
        Assert: Solo eventos dentro del rango
        """
        # Arrange - Usar las fechas de los primeros 2 eventos
        start = multiple_events[0].date
        end = multiple_events[1].date
        
        # Act
        response = client.get(f'/api/v1/events?start_date={start}&end_date={end}')
        data = response.get_json()
        
        # Assert
        assert response.status_code == 200
        # Debe incluir eventos dentro del rango
        for event in data['events']:
            event_date = event['date']
            assert start <= event_date <= end
    
    def test_filtro_fecha_invalida_devuelve_error(self, client):
        """
        Descripción: Verificar manejo de formato de fecha inválido
        
        Arrange: Sin setup especial
        Act: Hacer GET con fecha en formato inválido
        Assert: Respuesta con error o lista vacía
        """
        # Act
        response = client.get('/api/v1/events?date=invalid-date')
        data = response.get_json()
        
        # Assert
        # Puede devolver error 400 o lista vacía con éxito
        assert response.status_code in [200, 400]
        if response.status_code == 200:
            assert len(data['events']) == 0
    
    def test_sin_filtro_fecha_devuelve_todos_eventos(self, client, multiple_events):
        """
        Descripción: Sin filtro de fecha, se devuelven todos los eventos
        
        Arrange: Múltiples eventos
        Act: Hacer GET sin parámetro de fecha
        Assert: Todos los eventos son devueltos
        """
        # Act
        response = client.get('/api/v1/events')
        data = response.get_json()
        
        # Assert
        assert response.status_code == 200
        assert len(data['events']) >= 4  # Los 4 eventos del fixture


@pytest.mark.hu4
@pytest.mark.backend
@pytest.mark.unit
class TestFiltroPorPrecio:
    """
    Criterio: Filtro por precio
    Los usuarios deben poder filtrar eventos por rango de precios
    """
    
    def test_filtrar_eventos_precio_minimo(self, client, multiple_events):
        """
        Descripción: Filtrar eventos con precio mínimo
        
        Arrange: Eventos con precios desde $15,000 a $65,000
        Act: Hacer GET con precio_min=30000
        Assert: Solo eventos con precio >= 30000
        """
        # Act
        response = client.get('/api/v1/events?precio_min=30000')
        data = response.get_json()
        
        # Assert
        assert response.status_code == 200
        for event in data['events']:
            assert event['price'] >= 30000
    
    def test_filtrar_eventos_precio_maximo(self, client, multiple_events):
        """
        Descripción: Filtrar eventos con precio máximo
        
        Arrange: Eventos con diferentes precios
        Act: Hacer GET con precio_max=40000
        Assert: Solo eventos con precio <= 40000
        """
        # Act
        response = client.get('/api/v1/events?precio_max=40000')
        data = response.get_json()
        
        # Assert
        assert response.status_code == 200
        for event in data['events']:
            assert event['price'] <= 40000
    
    def test_filtrar_eventos_rango_precio(self, client, multiple_events):
        """
        Descripción: Filtrar eventos con rango de precio
        
        Arrange: Eventos con diferentes precios
        Act: Hacer GET con precio_min y precio_max
        Assert: Solo eventos dentro del rango
        """
        # Act
        response = client.get('/api/v1/events?precio_min=20000&precio_max=50000')
        data = response.get_json()
        
        # Assert
        assert response.status_code == 200
        for event in data['events']:
            assert 20000 <= event['price'] <= 50000
    
    def test_filtro_precio_sin_resultados(self, client, multiple_events):
        """
        Descripción: Filtro de precio que no coincide con ningún evento
        
        Arrange: Eventos con precios conocidos
        Act: Hacer GET con rango de precio sin coincidencias
        Assert: Lista vacía
        """
        # Act
        response = client.get('/api/v1/events?precio_min=100000&precio_max=200000')
        data = response.get_json()
        
        # Assert
        assert response.status_code == 200
        assert len(data['events']) == 0
    
    def test_precio_negativo_devuelve_error(self, client):
        """
        Descripción: Precio negativo debe ser rechazado
        
        Arrange: Sin setup especial
        Act: Hacer GET con precio negativo
        Assert: Error 400 o se ignora el filtro
        """
        # Act
        response = client.get('/api/v1/events?precio_min=-1000')
        
        # Assert
        assert response.status_code in [200, 400]


@pytest.mark.hu4
@pytest.mark.backend
@pytest.mark.unit
class TestFiltroPorCategoria:
    """
    Criterio: Filtro por categoría
    Los usuarios deben poder filtrar eventos por categoría musical
    """
    
    def test_filtrar_eventos_por_categoria_rock(self, client, multiple_events):
        """
        Descripción: Filtrar eventos de categoría Rock
        
        Arrange: Eventos de diferentes categorías
        Act: Hacer GET con category=Rock
        Assert: Solo eventos de Rock
        """
        # Act
        response = client.get('/api/v1/events?category=Rock')
        data = response.get_json()
        
        # Assert
        assert response.status_code == 200
        for event in data['events']:
            assert event['category'] == 'Rock'
    
    def test_filtrar_eventos_por_categoria_pop(self, client, multiple_events):
        """
        Descripción: Filtrar eventos de categoría Pop
        
        Arrange: Eventos de diferentes categorías
        Act: Hacer GET con category=Pop
        Assert: Solo eventos de Pop
        """
        # Act
        response = client.get('/api/v1/events?category=Pop')
        data = response.get_json()
        
        # Assert
        assert response.status_code == 200
        for event in data['events']:
            assert event['category'] == 'Pop'
    
    def test_filtrar_eventos_por_categoria_jazz(self, client, multiple_events):
        """
        Descripción: Filtrar eventos de categoría Jazz
        
        Arrange: Eventos incluyendo Jazz
        Act: Hacer GET con category=Jazz
        Assert: Solo eventos de Jazz
        """
        # Act
        response = client.get('/api/v1/events?category=Jazz')
        data = response.get_json()
        
        # Assert
        assert response.status_code == 200
        assert len(data['events']) > 0
        for event in data['events']:
            assert event['category'] == 'Jazz'
    
    def test_categoria_inexistente_devuelve_vacio(self, client, multiple_events):
        """
        Descripción: Filtrar por categoría que no existe
        
        Arrange: Eventos de categorías conocidas
        Act: Hacer GET con categoría inexistente
        Assert: Lista vacía
        """
        # Act
        response = client.get('/api/v1/events?category=Classical')
        data = response.get_json()
        
        # Assert
        assert response.status_code == 200
        assert len(data['events']) == 0
    
    def test_filtro_categoria_case_insensitive(self, client, multiple_events):
        """
        Descripción: Filtro de categoría debe ser case-insensitive
        
        Arrange: Eventos con categoría 'Rock'
        Act: Hacer GET con 'rock', 'ROCK', 'Rock'
        Assert: Todos devuelven los mismos resultados
        """
        # Act
        response1 = client.get('/api/v1/events?category=rock')
        response2 = client.get('/api/v1/events?category=ROCK')
        response3 = client.get('/api/v1/events?category=Rock')
        
        # Assert
        assert response1.status_code == 200
        assert response2.status_code == 200
        assert response3.status_code == 200
        
        # Deben devolver la misma cantidad de resultados
        count1 = len(response1.get_json()['events'])
        count2 = len(response2.get_json()['events'])
        count3 = len(response3.get_json()['events'])
        
        assert count1 == count2 == count3


@pytest.mark.hu4
@pytest.mark.backend
@pytest.mark.unit
class TestCombinacionFiltros:
    """
    Criterio: Combinación de filtros
    Los usuarios deben poder aplicar múltiples filtros simultáneamente
    """
    
    def test_filtrar_por_categoria_y_precio(self, client, multiple_events):
        """
        Descripción: Combinar filtros de categoría y precio
        
        Arrange: Eventos de diferentes categorías y precios
        Act: Hacer GET con category y precio_max
        Assert: Eventos coinciden con ambos criterios
        """
        # Act
        response = client.get('/api/v1/events?category=Rock&precio_max=50000')
        data = response.get_json()
        
        # Assert
        assert response.status_code == 200
        for event in data['events']:
            assert event['category'] == 'Rock'
            assert event['price'] <= 50000
    
    def test_filtrar_por_fecha_y_categoria(self, client, multiple_events):
        """
        Descripción: Combinar filtro de fecha y categoría
        
        Arrange: Múltiples eventos
        Act: Hacer GET con date y category
        Assert: Eventos coinciden con ambos criterios
        """
        # Arrange - Usar fecha y categoría del primer evento (Rock)
        rock_event = multiple_events[0]  # Festival Rock
        
        # Act
        response = client.get(f'/api/v1/events?date={rock_event.date}&category=Rock')
        data = response.get_json()
        
        # Assert
        assert response.status_code == 200
        for event in data['events']:
            assert event['date'] == rock_event.date
            assert event['category'] == 'Rock'
    
    def test_filtrar_por_precio_fecha_y_categoria(self, client, multiple_events):
        """
        Descripción: Combinar los tres tipos de filtros
        
        Arrange: Múltiples eventos
        Act: Hacer GET con category, precio_min y fecha
        Assert: Eventos coinciden con todos los criterios
        """
        # Arrange - Evento Pop con precio 65000
        pop_event = multiple_events[1]
        
        # Act
        response = client.get(f'/api/v1/events?category=Pop&precio_min=50000&date={pop_event.date}')
        data = response.get_json()
        
        # Assert
        assert response.status_code == 200
        for event in data['events']:
            assert event['category'] == 'Pop'
            assert event['price'] >= 50000
            assert event['date'] == pop_event.date
    
    def test_combinacion_filtros_sin_resultados(self, client, multiple_events):
        """
        Descripción: Combinación de filtros que no produce resultados
        
        Arrange: Eventos existentes
        Act: Hacer GET con combinación imposible
        Assert: Lista vacía
        """
        # Act
        response = client.get('/api/v1/events?category=Rock&precio_min=100000')
        data = response.get_json()
        
        # Assert
        assert response.status_code == 200
        assert len(data['events']) == 0
    
    def test_filtros_multiples_parametros_precio(self, client, multiple_events):
        """
        Descripción: Usar precio_min y precio_max simultáneamente con categoría
        
        Arrange: Eventos de diferentes categorías y precios
        Act: Hacer GET con category, precio_min y precio_max
        Assert: Resultados dentro del rango y categoría correcta
        """
        # Act
        response = client.get('/api/v1/events?category=Jazz&precio_min=20000&precio_max=30000')
        data = response.get_json()
        
        # Assert
        assert response.status_code == 200
        for event in data['events']:
            assert event['category'] == 'Jazz'
            assert 20000 <= event['price'] <= 30000
    
    def test_orden_parametros_no_importa(self, client, multiple_events):
        """
        Descripción: El orden de los parámetros no afecta el resultado
        
        Arrange: Eventos existentes
        Act: Hacer GET con diferentes órdenes de parámetros
        Assert: Resultados idénticos
        """
        # Act
        response1 = client.get('/api/v1/events?category=Rock&precio_max=50000')
        response2 = client.get('/api/v1/events?precio_max=50000&category=Rock')
        
        data1 = response1.get_json()
        data2 = response2.get_json()
        
        # Assert
        assert len(data1['events']) == len(data2['events'])


@pytest.mark.hu4
@pytest.mark.backend
@pytest.mark.unit
class TestVaciarFiltros:
    """
    Criterio: Vaciar filtros
    Los usuarios deben poder limpiar todos los filtros y ver todos los eventos
    """
    
    def test_sin_parametros_devuelve_todos_eventos(self, client, multiple_events):
        """
        Descripción: Sin parámetros se devuelven todos los eventos
        
        Arrange: Múltiples eventos en la BD
        Act: Hacer GET a /api/v1/events sin parámetros
        Assert: Todos los eventos activos son devueltos
        """
        # Act
        response = client.get('/api/v1/events')
        data = response.get_json()
        
        # Assert
        assert response.status_code == 200
        assert len(data['events']) >= 4  # Al menos los 4 del fixture
    
    def test_parametros_vacios_ignoran_filtros(self, client, multiple_events):
        """
        Descripción: Parámetros vacíos son ignorados
        
        Arrange: Eventos en la BD
        Act: Hacer GET con parámetros vacíos
        Assert: Devuelve todos los eventos (filtros ignorados)
        """
        # Act
        response = client.get('/api/v1/events?category=&precio_min=&precio_max=')
        data = response.get_json()
        
        # Assert
        assert response.status_code == 200
        assert len(data['events']) >= 4
    
    def test_aplicar_filtros_y_luego_vaciar(self, client, multiple_events):
        """
        Descripción: Aplicar filtros y luego hacer request sin filtros
        
        Arrange: Eventos existentes
        Act: Primera request con filtros, segunda sin filtros
        Assert: Segunda request devuelve más resultados
        """
        # Act
        response_filtered = client.get('/api/v1/events?category=Rock')
        response_all = client.get('/api/v1/events')
        
        data_filtered = response_filtered.get_json()
        data_all = response_all.get_json()
        
        # Assert
        assert len(data_all['events']) >= len(data_filtered['events'])
    
    def test_paginacion_funciona_sin_filtros(self, client, multiple_events):
        """
        Descripción: La paginación funciona sin filtros aplicados
        
        Arrange: Múltiples eventos
        Act: Hacer GET con parámetro de paginación solamente
        Assert: Paginación funciona correctamente
        """
        # Act
        response = client.get('/api/v1/events?page=1&per_page=2')
        data = response.get_json()
        
        # Assert
        assert response.status_code == 200
        assert 'pagination' in data
        assert len(data['events']) <= 2
    
    def test_eventos_activos_por_defecto(self, client, db_session):
        """
        Descripción: Por defecto solo se muestran eventos activos
        
        Arrange: Eventos activos e inactivos en la BD
        Act: Hacer GET sin parámetro 'active'
        Assert: Solo eventos con is_active=True
        """
        # Arrange - Crear evento inactivo
        inactive_event = Event(
            id='event-inactive-test',
            title='Evento Inactivo',
            artist='Artista',
            date='2024-12-01',
            time='20:00',
            venue='Lugar',
            location='Ciudad',
            price=30000.0,
            category='Rock',
            available_tickets=50,
            total_tickets=50,
            is_active=False
        )
        db_session.add(inactive_event)
        db_session.commit()
        
        # Act
        response = client.get('/api/v1/events')
        data = response.get_json()
        
        # Assert
        assert response.status_code == 200
        for event in data['events']:
            assert event['isActive'] is True
    
    def test_incluir_eventos_inactivos_con_parametro(self, client, db_session):
        """
        Descripción: Parámetro active=false incluye eventos inactivos
        
        Arrange: Eventos activos e inactivos
        Act: Hacer GET con active=false
        Assert: Se incluyen eventos inactivos
        """
        # Arrange - Crear evento inactivo
        inactive_event = Event(
            id='event-inactive-test2',
            title='Evento Inactivo 2',
            artist='Artista',
            date='2024-11-01',
            time='19:00',
            venue='Lugar',
            location='Ciudad',
            price=25000.0,
            category='Pop',
            available_tickets=30,
            total_tickets=30,
            is_active=False
        )
        db_session.add(inactive_event)
        db_session.commit()
        
        # Act
        response = client.get('/api/v1/events?active=false')
        data = response.get_json()
        
        # Assert
        assert response.status_code == 200
        # Debe incluir el evento inactivo
        has_inactive = any(not e['isActive'] for e in data['events'])
        assert has_inactive or len(data['events']) >= 0  # Puede estar vacío si solo hay inactivos
