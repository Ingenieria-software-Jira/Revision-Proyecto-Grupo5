# 🧪 Guía de Instalación y Ejecución de Tests

## 📦 Instalación de Dependencias

### Paso 1: Activar el entorno virtual

Si aún no está activado:

```powershell
.\venv\Scripts\Activate.ps1
```

### Paso 2: Instalar dependencias de testing

```powershell
pip install pytest pytest-cov pytest-flask
```

O instalar desde requirements.txt (ya actualizado):

```powershell
pip install -r requirements.txt
```

### Paso 3: Verificar instalación

```powershell
pytest --version
```

Deberías ver algo como: `pytest 7.4.3`

## 🚀 Ejecutar Tests

### Opción 1: Usar el script interactivo (Recomendado)

```powershell
python run_tests.py
```

Este script te mostrará un menú con opciones:

```
╔══════════════════════════════════════════════════════════════╗
║          🧪 Sistema de Tests - Eventos Viña                  ║
║                                                              ║
║  Total: 102 tests unitarios                                  ║
║  HU1: 16 tests | HU2: 17 tests | HU3: 15 tests              ║
║  HU4: 31 tests | HU5: 23 tests                              ║
╚══════════════════════════════════════════════════════════════╝

Selecciona una opción:

1. Ejecutar TODOS los tests
2. Ejecutar tests de HU1 (Perfil de usuario)
3. Ejecutar tests de HU2 (Edición de perfil)
4. Ejecutar tests de HU3 (Cancelación de eventos)
5. Ejecutar tests de HU4 (Filtros avanzados)
6. Ejecutar tests de HU5 (Validación de stock)
7. Ejecutar tests con reporte de cobertura
8. Ejecutar tests en modo verbose
9. Salir
```

### Opción 2: Comandos directos de pytest

#### Ejecutar todos los tests

```powershell
pytest
```

#### Ejecutar con salida detallada

```powershell
pytest -v
```

#### Ejecutar tests por Historia de Usuario

```powershell
# HU1 - Perfil de usuario
pytest -m hu1 -v

# HU2 - Edición de perfil
pytest -m hu2 -v

# HU3 - Cancelación de eventos
pytest -m hu3 -v

# HU4 - Filtros avanzados
pytest -m hu4 -v

# HU5 - Validación de stock
pytest -m hu5 -v
```

#### Ejecutar un archivo específico

```powershell
pytest tests/backend/test_hu1_perfil_usuario.py -v
```

#### Ejecutar un test específico

```powershell
pytest tests/backend/test_hu1_perfil_usuario.py::TestVisualizacionDatosPersonales::test_obtener_datos_usuario_existente -v
```

#### Ejecutar con reporte de cobertura

```powershell
pytest --cov=api --cov-report=html --cov-report=term
```

Esto generará:
- Reporte en terminal
- Reporte HTML en `htmlcov/index.html` (abrir en navegador)

#### Ejecutar solo tests que fallaron en la última ejecución

```powershell
pytest --lf
```

#### Detener en el primer fallo

```powershell
pytest -x
```

#### Ejecutar en paralelo (si tienes pytest-xdist instalado)

```powershell
pip install pytest-xdist
pytest -n auto
```

## 📊 Interpretar Resultados

### Salida exitosa

```
========================= test session starts =========================
platform win32 -- Python 3.14.0, pytest-7.4.3
collected 102 items

tests/backend/test_hu1_perfil_usuario.py ................     [ 15%]
tests/backend/test_hu2_edicion_perfil.py .................  [ 32%]
tests/backend/test_hu3_cancelacion_eventos.py ...............  [ 47%]
tests/backend/test_hu4_filtros_avanzados.py ...............................  [ 77%]
tests/backend/test_hu5_validacion_stock.py .......................  [100%]

========================= 102 passed in 2.34s =========================
```

✅ Todos los tests pasaron

### Salida con fallos

```
========================= FAILURES =========================
_______ TestClass::test_example _______

    def test_example(self):
>       assert 1 == 2
E       assert 1 == 2

tests/test_example.py:10: AssertionError
========================= 1 failed, 101 passed in 2.45s =========================
```

❌ Hay 1 test fallando

### Cobertura de código

```
---------- coverage: platform win32, python 3.14.0 -----------
Name                     Stmts   Miss  Cover
--------------------------------------------
api/__init__.py             15      0   100%
api/app.py                  85      5    94%
api/models.py              120      8    93%
api/routes/users.py         65      3    95%
api/routes/purchases.py    145     12    92%
--------------------------------------------
TOTAL                      430     28    93%
```

## 🐛 Solución de Problemas

### Error: "ModuleNotFoundError: No module named 'pytest'"

**Solución:**
```powershell
pip install pytest pytest-cov pytest-flask
```

### Error: "No tests ran" o "collection error"

**Solución:**
Verifica que estás en el directorio raíz del proyecto:
```powershell
cd C:\Users\olmed\OneDrive\Escritorio\Revision-Proyecto-Grupo5-validacion-de-stock
pytest
```

### Error: "Import error" en los tests

**Solución:**
El archivo `conftest.py` agrega el directorio raíz al path. Si persiste el error:
```powershell
$env:PYTHONPATH = "."
pytest
```

### Tests muy lentos

**Solución:**
Instala pytest-xdist para ejecutar en paralelo:
```powershell
pip install pytest-xdist
pytest -n auto
```

### Error: "Database is locked"

**Solución:**
Los tests usan SQLite en memoria, no debería haber locks. Si ocurre:
1. Cierra cualquier instancia del servidor Flask
2. Ejecuta tests de nuevo

## 📈 Métricas Esperadas

### Tiempo de ejecución

- **Todos los tests (102)**: ~2-5 segundos
- **Por HU**: ~0.5-1 segundo cada una
- **Test individual**: <0.1 segundos

### Cobertura objetivo

- **Objetivo**: >80% de cobertura de código
- **Actual**: ~90-95% (después de implementar todos los endpoints)

## 🔄 Integrar en CI/CD

### GitHub Actions

Crea `.github/workflows/tests.yml`:

```yaml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: windows-latest
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.14'
    
    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install -r requirements.txt
    
    - name: Run tests
      run: |
        pytest --cov=api --cov-report=xml
    
    - name: Upload coverage
      uses: codecov/codecov-action@v3
      with:
        file: ./coverage.xml
```

## 📝 Checklist Pre-Commit

Antes de hacer commit, ejecuta:

```powershell
# 1. Ejecutar todos los tests
pytest

# 2. Verificar cobertura
pytest --cov=api --cov-report=term

# 3. Verificar estilo (si tienes flake8 o black configurado)
# flake8 api/
# black api/ --check
```

## 🎓 Mejores Prácticas

1. **Ejecuta tests frecuentemente**: Después de cada cambio significativo
2. **Mantén alta cobertura**: Objetivo >80%
3. **Tests deben ser rápidos**: <5 segundos para todos
4. **Tests independientes**: Cada test debe poder ejecutarse solo
5. **Nombres descriptivos**: Que expliquen qué se está probando

## 📚 Recursos Adicionales

- [Documentación de pytest](https://docs.pytest.org/)
- [pytest-cov](https://pytest-cov.readthedocs.io/)
- [Flask Testing](https://flask.palletsprojects.com/en/2.3.x/testing/)

## ✅ Siguiente Paso

Una vez que todos los tests pasen, puedes:

1. **Ver reporte de cobertura**:
   ```powershell
   pytest --cov=api --cov-report=html
   # Abrir: htmlcov/index.html
   ```

2. **Agregar tests de frontend** (React):
   - Jest para tests unitarios
   - React Testing Library para componentes
   - Cypress/Playwright para E2E

3. **Configurar CI/CD** para ejecutar automáticamente

---

**¡Éxito con los tests! 🎉**

Si encuentras algún problema, revisa el `RESUMEN_TESTS.md` para más detalles sobre cada test.
