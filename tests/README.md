# 🧪 Tests Unitarios - Sistema de Eventos

Este directorio contiene las pruebas unitarias para el proyecto de gestión de eventos basadas en las Historias de Usuario.

## 📋 Estructura

```
tests/
├── __init__.py
├── conftest.py              # Configuración compartida (fixtures)
├── backend/                 # Tests del backend (Flask API)
│   ├── __init__.py
│   ├── test_hu1_perfil_usuario.py
│   ├── test_hu2_edicion_perfil.py
│   ├── test_hu3_cancelacion_eventos.py
│   ├── test_hu4_filtros_avanzados.py
│   └── test_hu5_validacion_stock.py
└── frontend/               # Tests del frontend (React)
    └── __init__.py
```

## 🎯 Cobertura de Historias de Usuario

### HU1: Página de perfil del usuario
- ✅ Visualización de datos personales
- ✅ Visualización del historial de compras
- ✅ Acceso restringido
- ✅ Descarga de entradas en PDF

**Archivo:** `test_hu1_perfil_usuario.py` (16 tests)

### HU2: Edición del perfil del usuario
- ✅ Actualización exitosa de datos
- ✅ Validación de campos obligatorios
- ✅ Validación de formato de email
- ✅ Prevención de edición de RUT

**Archivo:** `test_hu2_edicion_perfil.py` (17 tests)

### HU3: Cancelación de eventos dentro del perfil
- ✅ Cancelación disponible para eventos no realizados
- ✅ Cancelación no permitida en eventos pasados
- ✅ Confirmación de cancelación con modal
- ✅ Actualización del stock tras cancelar

**Archivo:** `test_hu3_cancelacion_eventos.py` (15 tests)

### HU4: Filtros avanzados (fecha, precio, categoría)
- ✅ Filtro por fecha
- ✅ Filtro por precio
- ✅ Filtro por categoría
- ✅ Combinación de filtros
- ✅ Vaciar filtros

**Archivo:** `test_hu4_filtros_avanzados.py` (31 tests)

### HU5: Validación de stock en tiempo real
- ✅ Verificación de stock antes de confirmar
- ✅ Evitar sobreventa
- ✅ Actualización automática del stock
- ✅ Prevención de compra simultánea
- ✅ Mensaje claro al agotarse el stock

**Archivo:** `test_hu5_validacion_stock.py` (23 tests)

## 🚀 Instalación

### 1. Instalar dependencias de testing

```bash
pip install pytest pytest-cov
```

O si ya tienes `requirements.txt` actualizado:

```bash
pip install -r requirements.txt
```

### 2. Verificar instalación

```bash
pytest --version
```

## 🧪 Ejecutar Tests

### Ejecutar todos los tests

```bash
pytest
```

### Ejecutar con salida detallada

```bash
pytest -v
```

### Ejecutar tests de una Historia de Usuario específica

```bash
# HU1 - Perfil de usuario
pytest -m hu1

# HU2 - Edición de perfil
pytest -m hu2

# HU3 - Cancelación de eventos
pytest -m hu3

# HU4 - Filtros avanzados
pytest -m hu4

# HU5 - Validación de stock
pytest -m hu5
```

### Ejecutar tests de un archivo específico

```bash
pytest tests/backend/test_hu1_perfil_usuario.py
```

### Ejecutar un test específico

```bash
pytest tests/backend/test_hu1_perfil_usuario.py::TestVisualizacionDatosPersonales::test_obtener_datos_usuario_existente
```

### Ejecutar solo tests del backend

```bash
pytest -m backend
```

### Ejecutar tests con cobertura

```bash
pytest --cov=api --cov-report=html
```

Esto generará un reporte HTML en `htmlcov/index.html`

### Ejecutar tests con reporte detallado

```bash
pytest -v --tb=short
```

## 📊 Cobertura de Tests

Total de tests implementados: **102 tests unitarios**

- HU1: 16 tests
- HU2: 17 tests
- HU3: 15 tests
- HU4: 31 tests
- HU5: 23 tests

## 🏗️ Estructura de un Test

Cada test sigue el patrón AAA (Arrange-Act-Assert):

```python
def test_ejemplo(self, client, sample_user):
    """
    Descripción: Breve descripción del test
    
    Arrange: Usuario existente en la base de datos
    Act: Hacer GET a /api/v1/users/{user_id}
    Assert: Respuesta 200 con datos del usuario
    """
    # Arrange (Preparar)
    user_id = sample_user.id
    
    # Act (Actuar)
    response = client.get(f'/api/v1/users/{user_id}')
    data = response.get_json()
    
    # Assert (Afirmar)
    assert response.status_code == 200
    assert data['user']['id'] == user_id
```

## 🔧 Fixtures Disponibles

Los fixtures están definidos en `conftest.py`:

- `app`: Instancia de la aplicación Flask
- `client`: Cliente de prueba para requests HTTP
- `db_session`: Sesión de base de datos
- `sample_user`: Usuario de prueba
- `sample_admin_user`: Usuario administrador de prueba
- `sample_event`: Evento de prueba
- `sample_past_event`: Evento pasado de prueba
- `sample_purchase`: Compra de prueba
- `multiple_events`: Múltiples eventos con diferentes categorías

## 🏷️ Markers (Etiquetas)

Los tests están etiquetados con markers para facilitar su ejecución:

- `@pytest.mark.hu1` - `@pytest.mark.hu5`: Por Historia de Usuario
- `@pytest.mark.backend`: Tests del backend
- `@pytest.mark.frontend`: Tests del frontend
- `@pytest.mark.unit`: Tests unitarios
- `@pytest.mark.integration`: Tests de integración

## 🐛 Debugging

Para hacer debugging de un test específico:

```bash
pytest tests/backend/test_hu1_perfil_usuario.py::TestVisualizacionDatosPersonales::test_obtener_datos_usuario_existente -v -s
```

El flag `-s` muestra los prints y el output de debug.

## 📝 Convenciones

1. **Nombres de tests**: Descriptivos y en español
2. **Docstrings**: Incluyen Descripción, Arrange, Act, Assert
3. **Clases**: Agrupan tests por criterio de aceptación
4. **Assertions**: Múltiples assertions por test para validación completa

## ⚠️ Notas Importantes

1. Los tests usan una base de datos SQLite en memoria (`sqlite:///:memory:`)
2. La base de datos se limpia después de cada test
3. Los fixtures crean datos de prueba automáticamente
4. Los tests no afectan la base de datos de producción

## 🔄 Integración Continua

Para integrar en CI/CD:

```yaml
# Ejemplo para GitHub Actions
- name: Run tests
  run: |
    pytest --cov=api --cov-report=xml
    
- name: Upload coverage
  uses: codecov/codecov-action@v3
```

## 📚 Referencias

- [Pytest Documentation](https://docs.pytest.org/)
- [Flask Testing](https://flask.palletsprojects.com/en/2.3.x/testing/)
- [SQLAlchemy Testing](https://docs.sqlalchemy.org/en/20/orm/session_transaction.html)

## 🤝 Contribuir

Para agregar nuevos tests:

1. Identifica la Historia de Usuario correspondiente
2. Crea el test en el archivo correspondiente
3. Usa los fixtures existentes cuando sea posible
4. Sigue el patrón AAA (Arrange-Act-Assert)
5. Agrega docstrings descriptivos
6. Ejecuta los tests para verificar

## 📞 Soporte

Si encuentras problemas con los tests:

1. Verifica que todas las dependencias estén instaladas
2. Asegúrate de estar en el entorno virtual correcto
3. Revisa los logs de error detallados con `pytest -v --tb=long`
