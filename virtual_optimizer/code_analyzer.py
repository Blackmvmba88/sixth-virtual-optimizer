#!/usr/bin/env python3
"""
Analizador de Código - Stable Diffusion WebUI Virtual Optimizer
Escanea el código existente e identifica patrones, problemas y oportunidades de mejora
"""

import ast
import os
import sys
import json
import re
from pathlib import Path
from typing import Dict, List, Any, Tuple, Optional
from dataclasses import dataclass, asdict
from collections import defaultdict, Counter
import time


@dataclass
class CodeIssue:
    """Representa un problema encontrado en el código"""
    file_path: str
    line_number: int
    issue_type: str
    severity: str  # 'low', 'medium', 'high', 'critical'
    description: str
    suggestion: str
    estimated_impact: float  # 0.0 to 1.0


@dataclass
class PerformanceMetric:
    """Métricas de rendimiento estimadas"""
    startup_time_reduction: float
    memory_usage_reduction: float
    cpu_usage_reduction: float
    maintainability_score: float
    extensibility_score: float


class CodeAnalyzer:
    """Analizador principal del código de Stable Diffusion WebUI"""
    
    def __init__(self, base_path: str):
        self.base_path = Path(base_path)
        self.issues: List[CodeIssue] = []
        self.patterns: Dict[str, int] = defaultdict(int)
        self.metrics: Dict[str, Any] = {}
        self.file_stats: Dict[str, Dict] = {}
        
        # Patrones problemáticos conocidos
        self.anti_patterns = {
            'global_variable': r'^\s*([\w_]+)\s*=\s*.*#.*global',
            'blocking_import': r'^\s*import\s+(?!typing|__future__|sys|os)',
            'hardcoded_path': r'["\']\/[^"\']*["\']',
            'magic_number': r'\b\d{2,}\b(?!\.\d)',
            'long_function': 50,  # líneas
            'deep_nesting': 4,    # niveles
            'todo_fixme': r'(TODO|FIXME|XXX|HACK)',
        }
    
    def analyze_codebase(self) -> Dict[str, Any]:
        """Análisis completo del código base"""
        print("🔍 Iniciando análisis del código...")
        
        start_time = time.time()
        
        # Escanear archivos Python
        python_files = self._find_python_files()
        print(f"📁 Encontrados {len(python_files)} archivos Python")
        
        # Analizar cada archivo
        for file_path in python_files:
            self._analyze_file(file_path)
        
        # Analizar patrones globales
        self._analyze_global_patterns()
        
        # Generar métricas
        self._calculate_metrics()
        
        analysis_time = time.time() - start_time
        
        results = {
            'analysis_timestamp': time.time(),
            'analysis_duration': analysis_time,
            'files_analyzed': len(python_files),
            'issues_found': len(self.issues),
            'patterns_detected': dict(self.patterns),
            'metrics': self.metrics,
            'file_stats': self.file_stats,
            'top_issues': self._get_top_issues(),
            'recommendations': self._generate_recommendations()
        }
        
        print(f"✅ Análisis completado en {analysis_time:.2f}s")
        print(f"🐛 {len(self.issues)} problemas encontrados")
        
        return results
    
    def _find_python_files(self) -> List[Path]:
        """Encuentra todos los archivos Python relevantes"""
        python_files = []
        
        # Directorios a analizar
        target_dirs = ['modules', 'scripts', 'extensions-builtin']
        
        for dir_name in target_dirs:
            dir_path = self.base_path / dir_name
            if dir_path.exists():
                python_files.extend(dir_path.rglob("*.py"))
        
        # Archivos raíz importantes
        root_files = ['launch.py', 'webui.py']
        for file_name in root_files:
            file_path = self.base_path / file_name
            if file_path.exists():
                python_files.append(file_path)
        
        return python_files
    
    def _analyze_file(self, file_path: Path):
        """Analiza un archivo individual"""
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            # Estadísticas básicas
            lines = content.split('\n')
            self.file_stats[str(file_path)] = {
                'lines': len(lines),
                'size_bytes': len(content),
                'imports': len([l for l in lines if l.strip().startswith('import') or l.strip().startswith('from')]),
                'functions': len(re.findall(r'^\s*def\s+', content, re.MULTILINE)),
                'classes': len(re.findall(r'^\s*class\s+', content, re.MULTILINE)),
            }
            
            # Buscar anti-patrones
            self._check_anti_patterns(file_path, content, lines)
            
            # Analizar AST si es posible
            try:
                tree = ast.parse(content)
                self._analyze_ast(file_path, tree)
            except SyntaxError:
                self.issues.append(CodeIssue(
                    file_path=str(file_path),
                    line_number=0,
                    issue_type="syntax_error",
                    severity="critical",
                    description="Archivo con errores de sintaxis",
                    suggestion="Revisar y corregir errores de sintaxis",
                    estimated_impact=0.9
                ))
                
        except Exception as e:
            print(f"❌ Error analizando {file_path}: {e}")
    
    def _check_anti_patterns(self, file_path: Path, content: str, lines: List[str]):
        """Busca patrones problemáticos en el código"""
        
        for i, line in enumerate(lines, 1):
            # TODOs y FIXMEs
            if re.search(self.anti_patterns['todo_fixme'], line, re.IGNORECASE):
                self.patterns['todo_fixme'] += 1
                self.issues.append(CodeIssue(
                    file_path=str(file_path),
                    line_number=i,
                    issue_type="technical_debt",
                    severity="medium",
                    description=f"Deuda técnica: {line.strip()}",
                    suggestion="Resolver o documentar el TODO/FIXME",
                    estimated_impact=0.3
                ))
            
            # Imports bloqueantes
            if re.match(self.anti_patterns['blocking_import'], line.strip()):
                if not any(x in line for x in ['typing', '__future__', 'sys', 'os']):
                    self.patterns['blocking_import'] += 1
                    self.issues.append(CodeIssue(
                        file_path=str(file_path),
                        line_number=i,
                        issue_type="performance",
                        severity="medium", 
                        description="Import bloqueante en nivel superior",
                        suggestion="Mover import dentro de función o usar lazy loading",
                        estimated_impact=0.4
                    ))
        
        # Funciones muy largas
        function_pattern = r'^\s*def\s+(\w+)'
        current_function = None
        function_start = 0
        
        for i, line in enumerate(lines, 1):
            if re.match(function_pattern, line):
                if current_function and (i - function_start) > self.anti_patterns['long_function']:
                    self.patterns['long_function'] += 1
                    self.issues.append(CodeIssue(
                        file_path=str(file_path),
                        line_number=function_start,
                        issue_type="maintainability",
                        severity="medium",
                        description=f"Función '{current_function}' muy larga ({i - function_start} líneas)",
                        suggestion="Dividir en funciones más pequeñas",
                        estimated_impact=0.5
                    ))
                
                current_function = re.match(function_pattern, line).group(1)
                function_start = i
    
    def _analyze_ast(self, file_path: Path, tree: ast.AST):
        """Análisis del AST para patrones más complejos"""
        
        class ASTAnalyzer(ast.NodeVisitor):
            def __init__(self, analyzer_instance):
                self.analyzer = analyzer_instance
                self.file_path = file_path
                self.nesting_level = 0
            
            def visit_FunctionDef(self, node):
                # Analizar complejidad de función
                complexity = self._calculate_complexity(node)
                if complexity > 10:
                    self.analyzer.issues.append(CodeIssue(
                        file_path=str(self.file_path),
                        line_number=node.lineno,
                        issue_type="complexity",
                        severity="high",
                        description=f"Función '{node.name}' con alta complejidad ciclomática ({complexity})",
                        suggestion="Refactorizar para reducir complejidad",
                        estimated_impact=0.7
                    ))
                
                self.generic_visit(node)
            
            def visit_If(self, node):
                self.nesting_level += 1
                if self.nesting_level > self.analyzer.anti_patterns['deep_nesting']:
                    self.analyzer.patterns['deep_nesting'] += 1
                    self.analyzer.issues.append(CodeIssue(
                        file_path=str(self.file_path),
                        line_number=node.lineno,
                        issue_type="complexity",
                        severity="medium",
                        description=f"Anidamiento profundo (nivel {self.nesting_level})",
                        suggestion="Refactorizar usando early returns o funciones auxiliares",
                        estimated_impact=0.4
                    ))
                
                self.generic_visit(node)
                self.nesting_level -= 1
            
            def _calculate_complexity(self, node):
                """Calcula complejidad ciclomática básica"""
                complexity = 1
                for child in ast.walk(node):
                    if isinstance(child, (ast.If, ast.While, ast.For, ast.Try)):
                        complexity += 1
                return complexity
        
        analyzer = ASTAnalyzer(self)
        analyzer.visit(tree)
    
    def _analyze_global_patterns(self):
        """Analiza patrones a nivel de todo el proyecto"""
        
        # Detectar módulos con muchas dependencias
        high_coupling_threshold = 20
        for file_path, stats in self.file_stats.items():
            if stats['imports'] > high_coupling_threshold:
                self.issues.append(CodeIssue(
                    file_path=file_path,
                    line_number=1,
                    issue_type="architecture",
                    severity="high",
                    description=f"Alto acoplamiento: {stats['imports']} imports",
                    suggestion="Considerar dividir en módulos más pequeños",
                    estimated_impact=0.6
                ))
        
        # Detectar archivos muy grandes
        large_file_threshold = 1000
        for file_path, stats in self.file_stats.items():
            if stats['lines'] > large_file_threshold:
                self.issues.append(CodeIssue(
                    file_path=file_path,
                    line_number=1,
                    issue_type="maintainability", 
                    severity="medium",
                    description=f"Archivo muy grande: {stats['lines']} líneas",
                    suggestion="Considerar dividir en módulos más pequeños",
                    estimated_impact=0.4
                ))
    
    def _calculate_metrics(self):
        """Calcula métricas de calidad del código"""
        
        total_files = len(self.file_stats)
        total_lines = sum(stats['lines'] for stats in self.file_stats.values())
        total_issues = len(self.issues)
        
        # Métricas básicas
        self.metrics = {
            'total_files': total_files,
            'total_lines': total_lines,
            'total_issues': total_issues,
            'issues_per_kloc': (total_issues / max(total_lines / 1000, 1)),
            'average_file_size': total_lines / max(total_files, 1),
            'technical_debt_ratio': len([i for i in self.issues if i.issue_type == 'technical_debt']) / max(total_issues, 1),
            'performance_issues_ratio': len([i for i in self.issues if i.issue_type == 'performance']) / max(total_issues, 1),
            'maintainability_score': self._calculate_maintainability_score(),
            'estimated_improvement_potential': self._calculate_improvement_potential()
        }
    
    def _calculate_maintainability_score(self) -> float:
        """Calcula un score de mantenibilidad (0-100)"""
        base_score = 100.0
        
        # Penalizaciones por problemas
        for issue in self.issues:
            penalty = {
                'low': 1,
                'medium': 3,
                'high': 7,
                'critical': 15
            }.get(issue.severity, 1)
            
            base_score -= penalty * 0.1
        
        # Penalizaciones por patrones problemáticos
        base_score -= self.patterns['todo_fixme'] * 0.5
        base_score -= self.patterns['long_function'] * 2
        base_score -= self.patterns['deep_nesting'] * 1.5
        
        return max(0, min(100, base_score))
    
    def _calculate_improvement_potential(self) -> float:
        """Calcula el potencial de mejora total"""
        total_impact = sum(issue.estimated_impact for issue in self.issues)
        return min(1.0, total_impact / max(len(self.issues), 1))
    
    def _get_top_issues(self, limit: int = 10) -> List[Dict]:
        """Obtiene los problemas más críticos"""
        sorted_issues = sorted(
            self.issues, 
            key=lambda x: (
                {'critical': 4, 'high': 3, 'medium': 2, 'low': 1}[x.severity],
                x.estimated_impact
            ),
            reverse=True
        )
        
        return [asdict(issue) for issue in sorted_issues[:limit]]
    
    def _generate_recommendations(self) -> List[Dict]:
        """Genera recomendaciones de mejora prioritizadas"""
        recommendations = []
        
        # Recomendaciones basadas en patrones encontrados
        if self.patterns['blocking_import'] > 5:
            recommendations.append({
                'priority': 'high',
                'category': 'performance',
                'title': 'Implementar Lazy Loading de Imports',
                'description': f'Se detectaron {self.patterns["blocking_import"]} imports bloqueantes que ralentizan el startup',
                'estimated_benefit': 'Reducción del 20-40% en tiempo de inicio',
                'effort': 'medium'
            })
        
        if self.patterns['long_function'] > 3:
            recommendations.append({
                'priority': 'medium',
                'category': 'maintainability', 
                'title': 'Refactorización de Funciones Grandes',
                'description': f'Se encontraron {self.patterns["long_function"]} funciones excesivamente largas',
                'estimated_benefit': 'Mejor mantenibilidad y testing',
                'effort': 'medium'
            })
        
        if self.patterns['todo_fixme'] > 10:
            recommendations.append({
                'priority': 'medium',
                'category': 'technical_debt',
                'title': 'Resolución de Deuda Técnica',
                'description': f'{self.patterns["todo_fixme"]} TODOs/FIXMEs pendientes',
                'estimated_benefit': 'Código más robusto y confiable',
                'effort': 'high'
            })
        
        # Score general
        if self.metrics.get('maintainability_score', 100) < 70:
            recommendations.append({
                'priority': 'high',
                'category': 'architecture',
                'title': 'Mejora Arquitectural General',
                'description': f'Score de mantenibilidad bajo: {self.metrics["maintainability_score"]:.1f}/100',
                'estimated_benefit': 'Mejor escalabilidad y mantenibilidad general',
                'effort': 'high'
            })
        
        return recommendations


def main():
    """Función principal para ejecutar el analizador"""
    
    # Detectar la ruta base del proyecto
    current_dir = Path(__file__).parent.parent
    
    print("🚀 Stable Diffusion WebUI - Virtual Optimizer")
    print("=" * 50)
    
    # Crear analizador
    analyzer = CodeAnalyzer(current_dir)
    
    # Ejecutar análisis
    results = analyzer.analyze_codebase()
    
    # Guardar resultados
    output_file = Path(__file__).parent / 'analysis_results.json'
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, default=str)
    
    print(f"💾 Resultados guardados en: {output_file}")
    
    # Mostrar resumen
    print("\n📊 RESUMEN DEL ANÁLISIS")
    print("-" * 30)
    print(f"Archivos analizados: {results['files_analyzed']}")
    print(f"Líneas de código: {results['metrics']['total_lines']:,}")
    print(f"Problemas encontrados: {results['issues_found']}")
    print(f"Score mantenibilidad: {results['metrics']['maintainability_score']:.1f}/100")
    print(f"Potencial mejora: {results['metrics']['estimated_improvement_potential']:.1%}")
    
    print(f"\n🔝 TOP 3 RECOMENDACIONES:")
    for i, rec in enumerate(results['recommendations'][:3], 1):
        print(f"{i}. {rec['title']} ({rec['priority']} prioridad)")
        print(f"   {rec['description']}")


if __name__ == "__main__":
    main()