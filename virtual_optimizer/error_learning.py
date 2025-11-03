#!/usr/bin/env python3
"""
Sistema de Aprendizaje de Errores - Stable Diffusion WebUI
Captura patrones de error y genera soluciones automáticas
"""

import json
import time
import traceback
from pathlib import Path
from typing import Dict, List, Set
from dataclasses import dataclass, asdict
from collections import defaultdict, Counter
import re
import hashlib


@dataclass
class ErrorPattern:
    """Patrón de error identificado"""
    pattern_id: str
    error_type: str
    frequency: int
    common_causes: List[str]
    auto_solution: str
    confidence: float
    example_traceback: str


@dataclass
class AutoSolution:
    """Solución automática generada"""
    solution_id: str
    target_file: str
    problem_description: str
    solution_code: str
    test_code: str
    success_rate: float
    side_effects: List[str]


class ErrorLearningSystem:
    """Sistema que aprende de errores y genera soluciones automáticas"""
    
    def __init__(self, base_path: str):
        self.base_path = Path(base_path)
        self.error_database: Dict[str, ErrorPattern] = {}
        self.solutions_database: Dict[str, AutoSolution] = {}
        self.error_history: List[Dict] = []
        
        # Patrones de errores conocidos en ML/DL
        self.known_error_patterns = {
            'cuda_out_of_memory': {
                'regex': r'RuntimeError.*CUDA out of memory',
                'solutions': [
                    'Reducir batch_size',
                    'Usar gradient_checkpointing',
                    'Limpiar cache de GPU',
                    'Usar modelo con menor precisión'
                ]
            },
            'module_not_found': {
                'regex': r'ModuleNotFoundError.*No module named',
                'solutions': [
                    'Instalar dependencia faltante',
                    'Verificar PYTHONPATH',
                    'Usar import condicional',
                    'Lazy import'
                ]
            },
            'tensor_shape_mismatch': {
                'regex': r'RuntimeError.*size mismatch',
                'solutions': [
                    'Verificar dimensiones de entrada',
                    'Usar reshape/view apropiado',
                    'Validar input shapes',
                    'Añadir debug logging'
                ]
            },
            'gradio_interface_error': {
                'regex': r'gradio.*Interface.*error',
                'solutions': [
                    'Verificar tipos de input/output',
                    'Validar funciones callback',
                    'Revisar configuración de componentes'
                ]
            }
        }
    
    def learn_from_codebase(self, analysis_results: Dict) -> Dict:
        """Aprende de los errores encontrados en el análisis"""
        
        print("🧠 Iniciando aprendizaje de patrones de error...")
        
        # Analizar errores históricos si existen
        self._load_error_history()
        
        # Generar patrones basados en issues encontrados
        issues = analysis_results.get('top_issues', [])
        self._analyze_issues_for_patterns(issues)
        
        # Generar soluciones automáticas
        solutions = self._generate_auto_solutions()
        
        # Crear sistema de prevención
        prevention_system = self._create_error_prevention_system()
        
        learning_results = {
            'timestamp': time.time(),
            'patterns_learned': len(self.error_database),
            'solutions_generated': len(solutions),
            'error_patterns': {k: asdict(v) for k, v in self.error_database.items()},
            'auto_solutions': [asdict(s) for s in solutions],
            'prevention_system': prevention_system,
            'recommendations': self._generate_smart_recommendations()
        }
        
        print(f"✅ Aprendizaje completado: {len(self.error_database)} patrones identificados")
        
        return learning_results
    
    def _load_error_history(self):
        """Carga historial de errores si existe"""
        error_log = self.base_path / 'error_history.json'
        
        if error_log.exists():
            try:
                with open(error_log, 'r', encoding='utf-8') as f:
                    self.error_history = json.load(f)
                print(f"📚 Cargados {len(self.error_history)} errores históricos")
            except Exception as e:
                print(f"⚠️ No se pudo cargar historial de errores: {e}")
    
    def _analyze_issues_for_patterns(self, issues: List[Dict]):
        """Analiza issues para identificar patrones de error"""
        
        error_types = defaultdict(list)
        
        for issue in issues:
            issue_type = issue['issue_type']
            description = issue['description']
            
            # Categorizar por tipo de problema
            error_types[issue_type].append({
                'file': issue['file_path'],
                'line': issue['line_number'],
                'description': description,
                'severity': issue['severity']
            })
        
        # Generar patrones para cada tipo de error
        for error_type, occurrences in error_types.items():
            self._create_error_pattern(error_type, occurrences)
    
    def _create_error_pattern(self, error_type: str, occurrences: List[Dict]):
        """Crea un patrón de error basado en ocurrencias"""
        
        if len(occurrences) < 2:  # Necesita al menos 2 ocurrencias para ser patrón
            return
        
        # Generar ID único para el patrón
        pattern_content = f"{error_type}_{len(occurrences)}"
        pattern_id = hashlib.md5(pattern_content.encode()).hexdigest()[:8]
        
        # Analizar causas comunes
        common_causes = self._extract_common_causes(occurrences)
        
        # Generar solución automática
        auto_solution = self._generate_solution_for_pattern(error_type, occurrences)
        
        # Calcular confianza basada en frecuencia y consistencia
        confidence = min(0.95, 0.5 + (len(occurrences) * 0.1))
        
        pattern = ErrorPattern(
            pattern_id=pattern_id,
            error_type=error_type,
            frequency=len(occurrences),
            common_causes=common_causes,
            auto_solution=auto_solution,
            confidence=confidence,
            example_traceback=str(occurrences[0])
        )
        
        self.error_database[pattern_id] = pattern
    
    def _extract_common_causes(self, occurrences: List[Dict]) -> List[str]:
        """Extrae causas comunes de múltiples ocurrencias"""
        
        causes = []
        
        # Analizar archivos afectados
        files = [occ['file'] for occ in occurrences]
        if len(set(files)) == 1:
            causes.append(f"Problema localizado en {files[0]}")
        else:
            causes.append("Problema distribuido en múltiples archivos")
        
        # Analizar descripciones para patrones
        descriptions = [occ['description'] for occ in occurrences]
        common_words = self._find_common_words(descriptions)
        
        if common_words:
            causes.append(f"Términos comunes: {', '.join(common_words)}")
        
        # Analizar severidad
        severities = [occ['severity'] for occ in occurrences]
        if all(s in ['high', 'critical'] for s in severities):
            causes.append("Problema crítico que requiere atención inmediata")
        
        return causes
    
    def _find_common_words(self, descriptions: List[str]) -> List[str]:
        """Encuentra palabras comunes en descripciones"""
        
        all_words = []
        for desc in descriptions:
            words = re.findall(r'\b\w{4,}\b', desc.lower())
            all_words.extend(words)
        
        word_counts = Counter(all_words)
        # Retornar palabras que aparecen en al menos 50% de las descripciones
        threshold = max(1, len(descriptions) // 2)
        
        return [word for word, count in word_counts.items() 
                if count >= threshold and word not in ['función', 'archivo', 'código']]
    
    def _generate_solution_for_pattern(self, error_type: str, occurrences: List[Dict]) -> str:
        """Genera solución automática para un patrón de error"""
        
        solutions_map = {
            'performance': self._generate_performance_solution,
            'maintainability': self._generate_maintainability_solution,
            'complexity': self._generate_complexity_solution,
            'technical_debt': self._generate_debt_solution,
            'architecture': self._generate_architecture_solution
        }
        
        generator = solutions_map.get(error_type, self._generate_generic_solution)
        return generator(occurrences)
    
    def _generate_performance_solution(self, occurrences: List[Dict]) -> str:
        """Genera solución para problemas de rendimiento"""
        
        if any('import' in occ['description'] for occ in occurrences):
            return """
# Solución: Lazy Import Pattern
class LazyImporter:
    def __init__(self, module_name):
        self.module_name = module_name
        self._module = None
    
    def __getattr__(self, name):
        if self._module is None:
            self._module = __import__(self.module_name)
        return getattr(self._module, name)

# Uso: heavy_module = LazyImporter('heavy_module')
"""
        
        return """
# Solución: Cache y optimización
from functools import lru_cache
import asyncio

@lru_cache(maxsize=128)
def cached_operation(key):
    # Operación costosa ahora con cache
    pass

async def async_operation():
    # Convertir a operación asíncrona
    pass
"""
    
    def _generate_maintainability_solution(self, occurrences: List[Dict]) -> str:
        """Genera solución para problemas de mantenibilidad"""
        
        return """
# Solución: Refactoring con Single Responsibility
class ComponentManager:
    '''Separar responsabilidades en clases específicas'''
    
    def __init__(self):
        self._validator = InputValidator()
        self._processor = DataProcessor()
        self._formatter = OutputFormatter()
    
    def process(self, data):
        if not self._validator.validate(data):
            raise ValueError("Invalid input")
        
        processed = self._processor.process(data)
        return self._formatter.format(processed)

class InputValidator:
    def validate(self, data): pass

class DataProcessor:
    def process(self, data): pass

class OutputFormatter:
    def format(self, data): pass
"""
    
    def _generate_complexity_solution(self, occurrences: List[Dict]) -> str:
        """Genera solución para problemas de complejidad"""
        
        return """
# Solución: Strategy Pattern + Early Returns
from abc import ABC, abstractmethod
from typing import Dict, Callable

class ProcessingStrategy(ABC):
    @abstractmethod
    def process(self, data): pass

class StrategyProcessor:
    def __init__(self):
        self.strategies: Dict[str, ProcessingStrategy] = {}
    
    def register_strategy(self, key: str, strategy: ProcessingStrategy):
        self.strategies[key] = strategy
    
    def process(self, data_type: str, data):
        # Early return para casos simples
        if not data:
            return None
        
        strategy = self.strategies.get(data_type)
        if not strategy:
            raise ValueError(f"No strategy for {data_type}")
        
        return strategy.process(data)
"""
    
    def _generate_debt_solution(self, occurrences: List[Dict]) -> str:
        """Genera solución para deuda técnica"""
        
        return """
# Solución: Proper Error Handling + Logging
import logging
from contextlib import contextmanager
from typing import Optional, Any

logger = logging.getLogger(__name__)

class RobustOperation:
    '''Wrapper para operaciones que pueden fallar'''
    
    def __init__(self, operation_name: str):
        self.operation_name = operation_name
    
    @contextmanager
    def safe_execution(self):
        try:
            logger.info(f"Starting {self.operation_name}")
            yield
            logger.info(f"Completed {self.operation_name}")
        except Exception as e:
            logger.error(f"Error in {self.operation_name}: {e}")
            self._handle_error(e)
            raise
    
    def _handle_error(self, error: Exception):
        # Log detallado, cleanup, recovery
        pass

# Uso:
# with RobustOperation("model_loading").safe_execution():
#     model = load_model()
"""
    
    def _generate_architecture_solution(self, occurrences: List[Dict]) -> str:
        """Genera solución para problemas arquitecturales"""
        
        return """
# Solución: Dependency Injection + Interface Segregation
from abc import ABC, abstractmethod
from typing import Protocol, Dict, Any

class ModelLoader(Protocol):
    def load_model(self) -> Any: ...

class ConfigProvider(Protocol):
    def get_config(self, key: str) -> Any: ...

class ServiceRegistry:
    '''Registry pattern para gestión de servicios'''
    
    def __init__(self):
        self._services: Dict[str, Any] = {}
        self._factories: Dict[str, callable] = {}
    
    def register_service(self, name: str, service: Any):
        self._services[name] = service
    
    def register_factory(self, name: str, factory: callable):
        self._factories[name] = factory
    
    def get_service(self, name: str) -> Any:
        if name in self._services:
            return self._services[name]
        
        if name in self._factories:
            service = self._factories[name]()
            self._services[name] = service
            return service
        
        raise KeyError(f"Service {name} not found")

# Registry global
services = ServiceRegistry()
"""
    
    def _generate_generic_solution(self, occurrences: List[Dict]) -> str:
        """Genera solución genérica"""
        
        return """
# Solución: Patrón de Mejora Genérica
import logging
from typing import Any, Optional

class ImprovedComponent:
    '''Componente mejorado con logging y error handling'''
    
    def __init__(self, name: str):
        self.name = name
        self.logger = logging.getLogger(f"{__name__}.{name}")
    
    def execute_safely(self, operation: callable, *args, **kwargs) -> Optional[Any]:
        try:
            self.logger.debug(f"Executing operation in {self.name}")
            result = operation(*args, **kwargs)
            self.logger.debug(f"Operation completed successfully")
            return result
        except Exception as e:
            self.logger.error(f"Operation failed: {e}")
            return None
"""
    
    def _generate_auto_solutions(self) -> List[AutoSolution]:
        """Genera soluciones automáticas basadas en patrones aprendidos"""
        
        solutions = []
        
        for pattern_id, pattern in self.error_database.items():
            solution = self._create_auto_solution(pattern)
            solutions.append(solution)
            self.solutions_database[solution.solution_id] = solution
        
        return solutions
    
    def _create_auto_solution(self, pattern: ErrorPattern) -> AutoSolution:
        """Crea una solución automática para un patrón específico"""
        
        solution_id = f"auto_fix_{pattern.pattern_id}"
        
        # Generar código de test
        test_code = self._generate_test_code(pattern)
        
        # Calcular tasa de éxito basada en confianza y tipo
        success_rate = pattern.confidence * 0.8  # Conservativo
        
        # Identificar efectos secundarios potenciales
        side_effects = self._identify_side_effects(pattern)
        
        return AutoSolution(
            solution_id=solution_id,
            target_file="auto_detected",
            problem_description=f"{pattern.error_type} pattern detected {pattern.frequency} times",
            solution_code=pattern.auto_solution,
            test_code=test_code,
            success_rate=success_rate,
            side_effects=side_effects
        )
    
    def _generate_test_code(self, pattern: ErrorPattern) -> str:
        """Genera código de test para verificar la solución"""
        
        return f"""
# Test automático para {pattern.error_type}
import unittest

class Test{pattern.error_type.title()}Fix(unittest.TestCase):
    def test_solution_applied(self):
        # Verificar que la solución se aplica correctamente
        pass
    
    def test_no_regression(self):
        # Verificar que no hay regresiones
        pass
    
    def test_performance_impact(self):
        # Verificar impacto en rendimiento
        pass

if __name__ == '__main__':
    unittest.main()
"""
    
    def _identify_side_effects(self, pattern: ErrorPattern) -> List[str]:
        """Identifica posibles efectos secundarios de aplicar la solución"""
        
        side_effects = []
        
        if pattern.error_type == 'performance':
            side_effects.extend([
                "Posible aumento en complejidad del código",
                "Mayor uso de memoria por caching"
            ])
        
        if pattern.error_type == 'architecture':
            side_effects.extend([
                "Cambios en interfaces públicas",
                "Necesidad de actualizar código dependiente"
            ])
        
        if pattern.confidence < 0.7:
            side_effects.append("Solución experimental - requiere validación manual")
        
        return side_effects
    
    def _create_error_prevention_system(self) -> Dict:
        """Crea un sistema de prevención de errores"""
        
        prevention_rules = []
        
        for pattern in self.error_database.values():
            rule = {
                'pattern_type': pattern.error_type,
                'detection_regex': self._create_detection_regex(pattern),
                'prevention_action': self._create_prevention_action(pattern),
                'severity': self._calculate_rule_severity(pattern)
            }
            prevention_rules.append(rule)
        
        return {
            'total_rules': len(prevention_rules),
            'rules': prevention_rules,
            'monitor_files': self._get_files_to_monitor(),
            'auto_fix_enabled': True,
            'notification_threshold': 'medium'
        }
    
    def _create_detection_regex(self, pattern: ErrorPattern) -> str:
        """Crea regex para detectar el patrón en código nuevo"""
        
        patterns_map = {
            'performance': r'import\s+\w+\s*$',
            'complexity': r'if.*if.*if.*:',
            'maintainability': r'def\s+\w+.*:\s*\n(?:.*\n){20,}',
            'technical_debt': r'(TODO|FIXME|XXX|HACK)',
        }
        
        return patterns_map.get(pattern.error_type, r'.*')
    
    def _create_prevention_action(self, pattern: ErrorPattern) -> str:
        """Crea acción de prevención para el patrón"""
        
        actions_map = {
            'performance': 'Sugerir lazy loading',
            'complexity': 'Sugerir refactoring',
            'maintainability': 'Sugerir división de función',
            'technical_debt': 'Crear issue automático',
        }
        
        return actions_map.get(pattern.error_type, 'Revisar manualmente')
    
    def _calculate_rule_severity(self, pattern: ErrorPattern) -> str:
        """Calcula severidad de la regla de prevención"""
        
        if pattern.frequency > 5 and pattern.confidence > 0.8:
            return 'high'
        elif pattern.frequency > 2 and pattern.confidence > 0.6:
            return 'medium'
        else:
            return 'low'
    
    def _get_files_to_monitor(self) -> List[str]:
        """Obtiene lista de archivos a monitorear"""
        
        # Archivos críticos basados en patrones encontrados
        critical_files = [
            'modules/initialize.py',
            'modules/shared.py', 
            'webui.py',
            'launch.py'
        ]
        
        return critical_files
    
    def _generate_smart_recommendations(self) -> List[Dict]:
        """Genera recomendaciones inteligentes basadas en aprendizaje"""
        
        recommendations = []
        
        # Análisis de patrones más frecuentes
        frequent_patterns = sorted(
            self.error_database.values(), 
            key=lambda p: p.frequency, 
            reverse=True
        )[:3]
        
        for pattern in frequent_patterns:
            recommendations.append({
                'priority': 'high',
                'category': 'prevention',
                'title': f'Implementar prevención para {pattern.error_type}',
                'description': f'Patrón detectado {pattern.frequency} veces con {pattern.confidence:.1%} confianza',
                'action': f'Aplicar solución automática: {pattern.auto_solution[:100]}...',
                'effort': 'low' if pattern.confidence > 0.8 else 'medium'
            })
        
        # Recomendación de monitoreo automático
        recommendations.append({
            'priority': 'medium',
            'category': 'monitoring',
            'title': 'Activar monitoreo automático de errores',
            'description': f'Sistema puede prevenir {len(self.error_database)} tipos de errores',
            'action': 'Implementar hooks de pre-commit y CI/CD',
            'effort': 'medium'
        })
        
        return recommendations


def main():
    """Ejecuta el sistema de aprendizaje"""
    
    print("🧠 Sistema de Aprendizaje de Errores")
    print("=" * 40)
    
    # Cargar resultados de análisis
    analysis_file = Path(__file__).parent / 'analysis_results.json'
    
    if not analysis_file.exists():
        print("❌ Ejecuta primero code_analyzer.py")
        return
    
    with open(analysis_file, 'r', encoding='utf-8') as f:
        analysis_results = json.load(f)
    
    # Crear sistema de aprendizaje
    learning_system = ErrorLearningSystem(Path(__file__).parent.parent)
    
    # Ejecutar aprendizaje
    learning_results = learning_system.learn_from_codebase(analysis_results)
    
    # Guardar resultados
    learning_file = Path(__file__).parent / 'learning_results.json'
    with open(learning_file, 'w', encoding='utf-8') as f:
        json.dump(learning_results, f, indent=2, default=str)
    
    # Mostrar resultados
    print(f"\n🎯 RESULTADOS DEL APRENDIZAJE")
    print("-" * 35)
    print(f"Patrones aprendidos: {learning_results['patterns_learned']}")
    print(f"Soluciones generadas: {learning_results['solutions_generated']}")
    print(f"Reglas de prevención: {learning_results['prevention_system']['total_rules']}")
    
    print(f"\n🔮 TOP RECOMENDACIONES INTELIGENTES:")
    for i, rec in enumerate(learning_results['recommendations'][:3], 1):
        print(f"{i}. {rec['title']}")
        print(f"   {rec['description']}")
    
    print(f"\n💾 Resultados guardados en: {learning_file}")


if __name__ == "__main__":
    main()