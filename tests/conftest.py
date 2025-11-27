"""
Configuración compartida para todos los tests del proyecto.
"""
import pytest
import sys
import os
from datetime import datetime

# Agregar el directorio raíz al path para importar módulos
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from api.app import create_app
from api.models import db, User, Event, Purchase, Ticket


@pytest.fixture(scope='function')
def app():
    """
    Fixture que crea una instancia de la aplicación Flask para testing.
    Usa una base de datos en memoria (SQLite).
    """
    app = create_app()
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    app.config['WTF_CSRF_ENABLED'] = False
    
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture(scope='function')
def client(app):
    """
    Fixture que proporciona un cliente de prueba para hacer requests HTTP.
    """
    return app.test_client()


@pytest.fixture(scope='function')
def db_session(app):
    """
    Fixture que proporciona una sesión de base de datos para los tests.
    """
    with app.app_context():
        yield db.session


@pytest.fixture
def sample_user(db_session):
    """
    Fixture que crea un usuario de prueba en la base de datos.
    """
    user = User(
        email='test@example.com',
        name='John',
        last_name='Doe',
        is_admin=False
    )
    db_session.add(user)
    db_session.commit()
    return user


@pytest.fixture
def sample_admin_user(db_session):
    """
    Fixture que crea un usuario administrador de prueba.
    """
    admin = User(
        email='admin@example.com',
        name='Admin',
        last_name='User',
        is_admin=True
    )
    db_session.add(admin)
    db_session.commit()
    return admin


@pytest.fixture
def sample_event(db_session):
    """
    Fixture que crea un evento de prueba en la base de datos.
    """
    from datetime import datetime, timedelta
    # Crear evento 30 días en el futuro para evitar problemas con fechas pasadas
    future_date = (datetime.now() + timedelta(days=30)).strftime('%Y-%m-%d')
    
    event = Event(
        id='event-test-1',
        title='Concierto de Rock',
        artist='Banda de Rock',
        date=future_date,
        time='20:00',
        venue='Estadio Nacional',
        location='Santiago, Chile',
        price=35000.0,
        category='Rock',
        available_tickets=100,
        total_tickets=100,
        is_active=True
    )
    db_session.add(event)
    db_session.commit()
    return event


@pytest.fixture
def sample_past_event(db_session):
    """
    Fixture que crea un evento pasado de prueba.
    """
    event = Event(
        id='event-test-past',
        title='Evento Pasado',
        artist='Artista Histórico',
        date='2023-01-01',
        time='19:00',
        venue='Teatro Municipal',
        location='Valparaíso, Chile',
        price=25000.0,
        category='Teatro',
        available_tickets=0,
        total_tickets=50,
        is_active=False
    )
    db_session.add(event)
    db_session.commit()
    return event


@pytest.fixture
def sample_purchase(db_session, sample_user, sample_event):
    """
    Fixture que crea una compra de prueba.
    """
    purchase = Purchase(
        order_number='ORD-20240101-TEST1234',
        user_id=sample_user.id,
        event_id=sample_event.id,
        quantity=2,
        unit_price=35000.0,
        service_charge=1000.0,
        total_price=71000.0,
        status='completed',
        qr_code_data=f'ORD:ORD-20240101-TEST1234:USER:{sample_user.email}:QTY:2'
    )
    db_session.add(purchase)
    db_session.commit()
    return purchase


@pytest.fixture
def multiple_events(db_session):
    """
    Fixture que crea múltiples eventos con diferentes categorías y precios.
    """
    from datetime import datetime, timedelta
    base_date = datetime.now() + timedelta(days=30)
    
    events = [
        Event(
            id='event-1',
            title='Festival Rock 2024',
            artist='Varios Artistas',
            date=(base_date + timedelta(days=0)).strftime('%Y-%m-%d'),  # 30 días
            time='18:00',
            venue='Estadio Nacional',
            location='Santiago',
            price=45000.0,
            category='Rock',
            available_tickets=500,
            total_tickets=500,
            is_active=True
        ),
        Event(
            id='event-2',
            title='Concierto Pop',
            artist='Estrella Pop',
            date=(base_date + timedelta(days=35)).strftime('%Y-%m-%d'),  # 65 días
            time='20:00',
            venue='Movistar Arena',
            location='Santiago',
            price=65000.0,
            category='Pop',
            available_tickets=300,
            total_tickets=300,
            is_active=True
        ),
        Event(
            id='event-3',
            title='Jazz Night',
            artist='Banda de Jazz',
            date=(base_date + timedelta(days=56)).strftime('%Y-%m-%d'),  # 86 días
            time='21:00',
            venue='Teatro Caupolicán',
            location='Santiago',
            price=25000.0,
            category='Jazz',
            available_tickets=200,
            total_tickets=200,
            is_active=True
        ),
        Event(
            id='event-4',
            title='Reggaeton Party',
            artist='DJ Latino',
            date=(base_date + timedelta(days=82)).strftime('%Y-%m-%d'),  # 112 días
            time='22:00',
            venue='Club Blondie',
            location='Santiago',
            price=15000.0,
            category='Reggaeton',
            available_tickets=150,
            total_tickets=150,
            is_active=True
        )
    ]
    
    for event in events:
        db_session.add(event)
    db_session.commit()
    return events
