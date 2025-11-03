#!/usr/bin/env python3
"""
Virtual Optimizer - Stable Diffusion WebUI
Script principal que ejecuta todo el sistema de análisis y optimización virtual

Uso:
    python run_virtual_optimizer.py --full     # Análisis completo
    python run_virtual_optimizer.py --quick    # Análisis rápido
    python run_virtual_optimizer.py --dashboard # Solo dashboard
"""

import sys
import time
import argparse
from pathlib import Path
import subprocess
import json

# Importar módulos locales
try:
    from code_analyzer import CodeAnalyzer
    from virtual_simulator import VirtualOptimizer
    from error_learning import ErrorLearningSystem
    from dashboard import OptimizationDashboard
except ImportError as e:
    print(f"❌ Error importando módulos: {e}")
    print("Asegúrate de estar en el directorio virtual_optimizer/")
    sys.exit(1)


class VirtualOptimizerRunner:
    """Ejecutor principal del sistema de optimización virtual"""
    
    def __init__(self, base_path: str):
        self.base_path = Path(base_path)
        self.results_dir = Path(__file__).parent
        self.start_time = time.time()
        
        print("🚀 Stable Diffusion WebUI - Virtual Optimizer")
        print("=" * 55)
        print(f"📁 Analizando: {self.base_path}")
        print(f"💾 Resultados en: {self.results_dir}")
        print()
    
    def run_full_analysis(self):
        """Ejecuta análisis completo: análisis + simulación + aprendizaje + dashboard"""
        
        print("🔄 Ejecutando análisis completo...")
        
        # 1. Análisis de código
        print("\n📊 PASO 1: Análisis de Código")
        print("-" * 30)
        analysis_results = self._run_code_analysis()
        
        if not analysis_results:
            print("❌ Error en análisis de código")
            return False
        
        # 2. Simulación de mejoras
        print("\n🧪 PASO 2: Simulación de Mejoras") 
        print("-" * 35)
        simulation_results = self._run_simulation(analysis_results)
        
        # 3. Aprendizaje de errores
        print("\n🧠 PASO 3: Aprendizaje de Errores")
        print("-" * 35)
        learning_results = self._run_learning(analysis_results)
        
        # 4. Generación de dashboard
        print("\n📊 PASO 4: Generando Dashboard")
        print("-" * 32)
        dashboard_success = self._generate_dashboard()
        
        # 5. Resumen final
        self._print_final_summary(analysis_results, simulation_results, learning_results)
        
        return dashboard_success
    
    def run_quick_analysis(self):
        """Ejecuta análisis rápido: solo análisis básico + dashboard simple"""
        
        print("⚡ Ejecutando análisis rápido...")
        
        # Análisis básico
        analysis_results = self._run_code_analysis(quick_mode=True)
        
        if analysis_results:
            self._generate_dashboard()
            self._print_quick_summary(analysis_results)
            return True
        
        return False
    
    def run_dashboard_only(self):
        """Solo genera y sirve el dashboard con datos existentes"""
        
        print("📊 Generando dashboard con datos existentes...")
        
        return self._generate_dashboard(serve=True)
    
    def _run_code_analysis(self, quick_mode: bool = False):
        """Ejecuta el análisis de código"""
        
        try:
            analyzer = CodeAnalyzer(str(self.base_path))
            results = analyzer.analyze_codebase()
            
            # Guardar resultados
            output_file = self.results_dir / 'analysis_results.json'
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(results, f, indent=2, default=str)
            
            print(f"✅ Análisis completado")
            print(f"   📁 {results['files_analyzed']} archivos analizados")
            print(f"   🐛 {results['issues_found']} problemas encontrados")
            print(f"   📊 Score mantenibilidad: {results['metrics']['maintainability_score']:.1f}/100")
            
            return results
            
        except Exception as e:
            print(f"❌ Error en análisis: {e}")
            return None
    
    def _run_simulation(self, analysis_results):
        """Ejecuta la simulación de mejoras"""
        
        try:
            optimizer = VirtualOptimizer(str(self.base_path))
            simulation_results = optimizer.simulate_improvements(analysis_results)
            
            # Guardar resultados completos
            output_file = self.results_dir / 'simulation_results.json'
            simulation_data = {
                'simulation_timestamp': time.time(),
                'results': simulation_results.__dict__,
                'improvements': [imp.__dict__ for imp in optimizer.improvements],
                'original_metrics': optimizer.original_metrics,
                'simulated_metrics': optimizer.simulated_metrics
            }
            
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(simulation_data, f, indent=2, default=str)
            
            print(f"✅ Simulación completada")
            print(f"   🔧 {simulation_results.total_improvements} mejoras simuladas")
            print(f"   ⚡ {simulation_results.performance_gain:.1%} ganancia de performance")
            print(f"   💰 ~{simulation_results.cost_estimation['total_hours']}h de desarrollo")
            
            return simulation_results
            
        except Exception as e:
            print(f"❌ Error en simulación: {e}")
            return None
    
    def _run_learning(self, analysis_results):
        """Ejecuta el sistema de aprendizaje"""
        
        try:
            learning_system = ErrorLearningSystem(str(self.base_path))
            learning_results = learning_system.learn_from_codebase(analysis_results)
            
            # Guardar resultados
            output_file = self.results_dir / 'learning_results.json'
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(learning_results, f, indent=2, default=str)
            
            print(f"✅ Aprendizaje completado")
            print(f"   🧠 {learning_results['patterns_learned']} patrones identificados")
            print(f"   🔮 {learning_results['solutions_generated']} soluciones generadas")
            print(f"   🛡️ {learning_results['prevention_system']['total_rules']} reglas de prevención")
            
            return learning_results
            
        except Exception as e:
            print(f"❌ Error en aprendizaje: {e}")
            return None
    
    def _generate_dashboard(self, serve: bool = False):
        """Genera el dashboard"""
        
        try:
            dashboard = OptimizationDashboard(str(self.results_dir))
            dashboard_file = dashboard.save_dashboard()
            
            print(f"✅ Dashboard generado: {dashboard_file.name}")
            
            if serve:
                print("🌐 Iniciando servidor web...")
                dashboard.serve_dashboard()
            else:
                print(f"💡 Para ver el dashboard: python -m http.server 8080")
                print(f"   Luego abrir: http://localhost:8080/dashboard.html")
            
            return True
            
        except Exception as e:
            print(f"❌ Error generando dashboard: {e}")
            return False
    
    def _print_final_summary(self, analysis_results, simulation_results, learning_results):
        """Imprime resumen final completo"""
        
        duration = time.time() - self.start_time
        
        print(f"\n🎉 ANÁLISIS COMPLETO FINALIZADO")
        print("=" * 50)
        print(f"⏱️  Tiempo total: {duration:.1f} segundos")
        print()
        
        if analysis_results:
            print("📊 RESULTADOS DEL ANÁLISIS:")
            print(f"   • {analysis_results['files_analyzed']} archivos Python analizados")
            print(f"   • {analysis_results['issues_found']} problemas identificados")
            print(f"   • {len(analysis_results['recommendations'])} recomendaciones generadas")
            print()
        
        if simulation_results:
            print("🧪 RESULTADOS DE LA SIMULACIÓN:")
            print(f"   • {simulation_results.total_improvements} mejoras virtuales aplicadas")
            print(f"   • {simulation_results.performance_gain:.1%} mejora estimada de performance")
            print(f"   • {simulation_results.maintainability_gain:.1%} mejora de mantenibilidad")
            print(f"   • {simulation_results.startup_time_reduction:.1%} reducción tiempo de startup")
            print(f"   • ~{simulation_results.cost_estimation['total_hours']} horas de desarrollo estimadas")
            print()
        
        if learning_results:
            print("🧠 RESULTADOS DEL APRENDIZAJE:")
            print(f"   • {learning_results['patterns_learned']} patrones de error aprendidos")
            print(f"   • {learning_results['solutions_generated']} soluciones auto-generadas")
            print(f"   • Sistema de prevención con {learning_results['prevention_system']['total_rules']} reglas")
            print()
        
        print("🎯 PRÓXIMOS PASOS RECOMENDADOS:")
        print("   1. Revisar el dashboard generado para análisis detallado")
        print("   2. Priorizar mejoras de alto impacto y baja complejidad")
        print("   3. Implementar mejoras de performance para startup más rápido")
        print("   4. Configurar monitoreo automático de nuevos errores")
        print()
        
        print("💡 NOTAS IMPORTANTES:")
        print("   • Todas las mejoras son simuladas - no modifican código real")
        print("   • Los beneficios son estimaciones basadas en patrones comunes")
        print("   • Valida manualmente antes de aplicar cambios reales")
        print("   • El sistema aprende y mejora con cada ejecución")
    
    def _print_quick_summary(self, analysis_results):
        """Imprime resumen rápido"""
        
        duration = time.time() - self.start_time
        
        print(f"\n⚡ ANÁLISIS RÁPIDO COMPLETADO")
        print("=" * 40)
        print(f"⏱️  Tiempo: {duration:.1f} segundos")
        print(f"📊 {analysis_results['files_analyzed']} archivos, {analysis_results['issues_found']} problemas")
        print(f"🎯 Score mantenibilidad: {analysis_results['metrics']['maintainability_score']:.1f}/100")
        print()
        print("💡 Usa --full para análisis completo con simulaciones")


def main():
    """Función principal con argumentos de línea de comandos"""
    
    parser = argparse.ArgumentParser(
        description='Virtual Optimizer para Stable Diffusion WebUI',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ejemplos:
  python run_virtual_optimizer.py --full        # Análisis completo
  python run_virtual_optimizer.py --quick       # Análisis rápido  
  python run_virtual_optimizer.py --dashboard   # Solo dashboard
  python run_virtual_optimizer.py --serve       # Dashboard con servidor web
        """
    )
    
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--full', action='store_true', 
                      help='Ejecuta análisis completo (análisis + simulación + aprendizaje + dashboard)')
    group.add_argument('--quick', action='store_true',
                      help='Ejecuta análisis rápido (solo análisis básico)')
    group.add_argument('--dashboard', action='store_true',
                      help='Solo genera dashboard con datos existentes')
    group.add_argument('--serve', action='store_true',
                      help='Genera dashboard y lo sirve en servidor web')
    
    parser.add_argument('--path', type=str, default='..',
                       help='Ruta al directorio de Stable Diffusion WebUI (default: ..)')
    
    args = parser.parse_args()
    
    # Validar que estamos en el directorio correcto
    base_path = Path(args.path).resolve()
    
    if not (base_path / 'webui.py').exists():
        print("❌ No se encontró webui.py en la ruta especificada")
        print("   Asegúrate de estar ejecutando desde el directorio virtual_optimizer/")
        print(f"   O especifica la ruta correcta con --path")
        sys.exit(1)
    
    # Crear y ejecutar runner
    runner = VirtualOptimizerRunner(str(base_path))
    
    success = False
    
    if args.full:
        success = runner.run_full_analysis()
    elif args.quick:
        success = runner.run_quick_analysis()
    elif args.dashboard:
        success = runner.run_dashboard_only()
    elif args.serve:
        success = runner._generate_dashboard(serve=True)
    
    # Código de salida
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()