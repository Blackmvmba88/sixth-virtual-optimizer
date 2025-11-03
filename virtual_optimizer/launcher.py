#!/usr/bin/env python3
"""
🚀 Virtual Optimizer - Launcher Completo para Sixth
Ejecuta análisis, genera reportes y abre dashboard automáticamente
"""

import os
import sys
import subprocess
import time
from pathlib import Path


def check_requirements():
    """Verifica que todos los archivos estén presentes"""
    
    print("🔍 Verificando sistema...")
    
    required_files = [
        'code_analyzer.py',
        'virtual_simulator.py', 
        'error_learning.py',
        'dashboard.py',
        'run_virtual_optimizer.py',
        'demo_for_sixth.py'
    ]
    
    missing = []
    for file in required_files:
        if not Path(file).exists():
            missing.append(file)
    
    if missing:
        print(f"❌ Archivos faltantes: {missing}")
        return False
    
    print("✅ Todos los archivos presentes")
    return True


def main():
    """Launcher principal"""
    
    print("🚀 VIRTUAL OPTIMIZER - SISTEMA COMPLETO PARA SIXTH")
    print("=" * 60)
    print()
    
    if not check_requirements():
        print("❌ Sistema incompleto. Verifica los archivos.")
        return
    
    print("📋 OPCIONES DISPONIBLES:")
    print("1. 🎬 Demo interactiva para Sixth (RECOMENDADO)")
    print("2. ⚡ Análisis completo + Dashboard")
    print("3. 📊 Solo generar dashboard")
    print("4. 📄 Ver reportes ejecutivos")
    print("5. 🔧 Análisis técnico detallado")
    print("0. ❌ Salir")
    print()
    
    while True:
        choice = input("Selecciona opción (0-5): ").strip()
        
        if choice == "0":
            print("👋 Hasta luego!")
            break
            
        elif choice == "1":
            print("\n🎬 Iniciando demo interactiva...")
            subprocess.run([sys.executable, 'demo_for_sixth.py'])
            
        elif choice == "2":
            print("\n⚡ Ejecutando análisis completo...")
            subprocess.run([sys.executable, 'run_virtual_optimizer.py', '--full', '--dashboard', '--serve'])
            
        elif choice == "3":
            print("\n📊 Generando solo dashboard...")
            subprocess.run([sys.executable, 'run_virtual_optimizer.py', '--dashboard'])
            
        elif choice == "4":
            print("\n📄 Reportes ejecutivos disponibles:")
            
            reports = [
                'INFORME_EJECUTIVO_SIXTH.md',
                'EXECUTIVE_SUMMARY_SIXTH.md',
                'README.md'
            ]
            
            for i, report in enumerate(reports, 1):
                if Path(report).exists():
                    print(f"   {i}. {report}")
                    
            report_choice = input("\nAbrir reporte (número): ").strip()
            try:
                report_idx = int(report_choice) - 1
                if 0 <= report_idx < len(reports):
                    report_file = reports[report_idx]
                    if Path(report_file).exists():
                        subprocess.run(['open', report_file])  # macOS
                    else:
                        print(f"❌ Archivo {report_file} no encontrado")
                else:
                    print("❌ Número inválido")
            except ValueError:
                print("❌ Debe ser un número")
                
        elif choice == "5":
            print("\n🔧 Ejecutando análisis técnico...")
            subprocess.run([sys.executable, 'run_virtual_optimizer.py', '--full'])
            
        else:
            print("❌ Opción inválida")
            continue
            
        print("\n" + "="*60)
        print("¿Deseas hacer otra cosa?")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Interrumpido por usuario. ¡Hasta luego!")
    except Exception as e:
        print(f"\n❌ Error inesperado: {e}")
        print("💡 Contacta al equipo técnico si persiste.")