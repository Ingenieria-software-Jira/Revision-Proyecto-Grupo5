"""
Script para ejecutar tests con diferentes configuraciones.
Facilita la ejecución de tests por Historia de Usuario o conjunto completo.
"""
import sys
import subprocess


def run_command(cmd, description):
    """Ejecuta un comando y muestra su descripción."""
    print(f"\n{'='*60}")
    print(f"📋 {description}")
    print(f"{'='*60}\n")
    result = subprocess.run(cmd, shell=True)
    return result.returncode


def main():
    print("""
╔══════════════════════════════════════════════════════════════╗
║          🧪 Sistema de Tests - Eventos Viña                  ║
║                                                              ║
║  Total: 102 tests unitarios                                  ║
║  HU1: 16 tests | HU2: 17 tests | HU3: 15 tests              ║
║  HU4: 31 tests | HU5: 23 tests                              ║
╚══════════════════════════════════════════════════════════════╝
    """)
    
    print("\nSelecciona una opción:\n")
    print("1. Ejecutar TODOS los tests")
    print("2. Ejecutar tests de HU1 (Perfil de usuario)")
    print("3. Ejecutar tests de HU2 (Edición de perfil)")
    print("4. Ejecutar tests de HU3 (Cancelación de eventos)")
    print("5. Ejecutar tests de HU4 (Filtros avanzados)")
    print("6. Ejecutar tests de HU5 (Validación de stock)")
    print("7. Ejecutar tests con reporte de cobertura")
    print("8. Ejecutar tests en modo verbose")
    print("9. Salir")
    
    choice = input("\nOpción (1-9): ").strip()
    
    commands = {
        '1': ('pytest tests/', 'Ejecutando todos los tests'),
        '2': ('pytest -m hu1 -v', 'Ejecutando tests de HU1 - Perfil de usuario'),
        '3': ('pytest -m hu2 -v', 'Ejecutando tests de HU2 - Edición de perfil'),
        '4': ('pytest -m hu3 -v', 'Ejecutando tests de HU3 - Cancelación de eventos'),
        '5': ('pytest -m hu4 -v', 'Ejecutando tests de HU4 - Filtros avanzados'),
        '6': ('pytest -m hu5 -v', 'Ejecutando tests de HU5 - Validación de stock'),
        '7': ('pytest --cov=api --cov-report=html --cov-report=term', 
              'Ejecutando tests con cobertura (reporte en htmlcov/index.html)'),
        '8': ('pytest -v --tb=short', 'Ejecutando tests en modo verbose'),
        '9': (None, 'Saliendo...')
    }
    
    if choice in commands:
        cmd, desc = commands[choice]
        if cmd:
            returncode = run_command(cmd, desc)
            if returncode == 0:
                print("\n✅ Tests ejecutados exitosamente!")
            else:
                print("\n❌ Algunos tests fallaron. Revisa el output anterior.")
        else:
            print("\n👋 ¡Hasta luego!")
    else:
        print("\n❌ Opción inválida")
        return 1
    
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\n⚠️  Ejecución interrumpida por el usuario")
        sys.exit(1)
