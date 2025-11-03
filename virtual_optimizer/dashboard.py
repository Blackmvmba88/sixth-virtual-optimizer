#!/usr/bin/env python3
"""
Dashboard de Virtual Optimizer - Stable Diffusion WebUI
Interfaz unificada para ver mejoras simuladas, métricas y recomendaciones
"""

import json
import time
from pathlib import Path
from typing import Dict, List, Any
import webbrowser
from http.server import HTTPServer, SimpleHTTPRequestHandler
import threading


class OptimizationDashboard:
    """Dashboard web para visualizar resultados de optimización virtual"""
    
    def __init__(self, base_path: str):
        self.base_path = Path(base_path)
        self.data = self._load_all_data()
    
    def _load_all_data(self) -> Dict:
        """Carga todos los datos de análisis, simulación y aprendizaje"""
        
        data = {
            'analysis': {},
            'simulation': {},
            'learning': {},
            'timestamp': time.time()
        }
        
        # Cargar análisis
        analysis_file = self.base_path / 'analysis_results.json'
        if analysis_file.exists():
            with open(analysis_file, 'r', encoding='utf-8') as f:
                data['analysis'] = json.load(f)
        
        # Cargar simulación
        simulation_file = self.base_path / 'simulation_results.json'
        if simulation_file.exists():
            with open(simulation_file, 'r', encoding='utf-8') as f:
                data['simulation'] = json.load(f)
        
        # Cargar aprendizaje
        learning_file = self.base_path / 'learning_results.json'
        if learning_file.exists():
            with open(learning_file, 'r', encoding='utf-8') as f:
                data['learning'] = json.load(f)
        
        return data
    
    def generate_html_dashboard(self) -> str:
        """Genera el HTML completo del dashboard"""
        
        html_content = f"""
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Stable Diffusion WebUI - Virtual Optimizer Dashboard</title>
    <style>
        {self._get_css_styles()}
    </style>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
</head>
<body>
    <div class="container">
        <header class="header">
            <h1>🚀 Stable Diffusion WebUI - Virtual Optimizer</h1>
            <p class="subtitle">Dashboard de Análisis y Mejoras Virtuales</p>
            <div class="timestamp">Generado: {time.strftime('%Y-%m-%d %H:%M:%S')}</div>
        </header>

        <div class="dashboard-grid">
            {self._generate_summary_section()}
            {self._generate_analysis_section()}
            {self._generate_simulation_section()}
            {self._generate_learning_section()}
            {self._generate_recommendations_section()}
        </div>

        <footer class="footer">
            <p>Virtual Optimizer - Mejoras sin riesgo para Stable Diffusion WebUI</p>
        </footer>
    </div>

    <script>
        {self._get_javascript()}
    </script>
</body>
</html>
"""
        return html_content
    
    def _get_css_styles(self) -> str:
        """Estilos CSS para el dashboard"""
        
        return """
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: #333;
            line-height: 1.6;
        }

        .container {
            max-width: 1400px;
            margin: 0 auto;
            padding: 20px;
        }

        .header {
            background: rgba(255, 255, 255, 0.95);
            padding: 30px;
            border-radius: 15px;
            text-align: center;
            margin-bottom: 30px;
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
        }

        .header h1 {
            color: #4a5568;
            margin-bottom: 10px;
            font-size: 2.5em;
        }

        .subtitle {
            color: #718096;
            font-size: 1.2em;
        }

        .timestamp {
            margin-top: 15px;
            color: #a0aec0;
            font-size: 0.9em;
        }

        .dashboard-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
            gap: 25px;
        }

        .card {
            background: rgba(255, 255, 255, 0.95);
            border-radius: 15px;
            padding: 25px;
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
            transition: transform 0.3s ease;
        }

        .card:hover {
            transform: translateY(-5px);
        }

        .card-header {
            display: flex;
            align-items: center;
            margin-bottom: 20px;
            border-bottom: 2px solid #e2e8f0;
            padding-bottom: 15px;
        }

        .card-icon {
            font-size: 2em;
            margin-right: 15px;
        }

        .card-title {
            color: #2d3748;
            font-size: 1.4em;
            font-weight: 600;
        }

        .metric {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin: 15px 0;
            padding: 15px;
            background: #f7fafc;
            border-radius: 8px;
            border-left: 4px solid #4299e1;
        }

        .metric-label {
            font-weight: 500;
            color: #4a5568;
        }

        .metric-value {
            font-size: 1.3em;
            font-weight: bold;
            color: #2b6cb0;
        }

        .progress-bar {
            width: 100%;
            height: 20px;
            background: #e2e8f0;
            border-radius: 10px;
            overflow: hidden;
            margin: 10px 0;
        }

        .progress-fill {
            height: 100%;
            background: linear-gradient(90deg, #48bb78, #38a169);
            transition: width 0.5s ease;
        }

        .issue-list {
            max-height: 300px;
            overflow-y: auto;
        }

        .issue-item {
            margin: 10px 0;
            padding: 12px;
            background: #fff5f5;
            border-left: 4px solid #fc8181;
            border-radius: 6px;
        }

        .issue-item.medium {
            background: #fffbf0;
            border-color: #f6ad55;
        }

        .issue-item.low {
            background: #f0fff4;
            border-color: #68d391;
        }

        .recommendation {
            margin: 15px 0;
            padding: 15px;
            background: #ebf8ff;
            border-left: 4px solid #4299e1;
            border-radius: 8px;
        }

        .recommendation-title {
            font-weight: 600;
            color: #2c5282;
            margin-bottom: 8px;
        }

        .recommendation-desc {
            color: #4a5568;
            font-size: 0.9em;
        }

        .priority-high {
            border-color: #e53e3e !important;
            background: #fed7d7 !important;
        }

        .priority-medium {
            border-color: #d69e2e !important;
            background: #faf089 !important;
        }

        .chart-container {
            position: relative;
            height: 300px;
            margin: 20px 0;
        }

        .footer {
            text-align: center;
            margin-top: 40px;
            padding: 20px;
            color: #fff;
            opacity: 0.8;
        }

        .full-width {
            grid-column: 1 / -1;
        }

        .improvement-item {
            margin: 10px 0;
            padding: 15px;
            background: #f0fff4;
            border-left: 4px solid #38a169;
            border-radius: 8px;
        }

        .improvement-title {
            font-weight: 600;
            color: #22543d;
            margin-bottom: 5px;
        }

        .improvement-benefit {
            color: #2f855a;
            font-size: 0.9em;
        }

        .confidence-badge {
            display: inline-block;
            padding: 4px 8px;
            border-radius: 12px;
            font-size: 0.8em;
            font-weight: 500;
        }

        .confidence-high {
            background: #c6f6d5;
            color: #22543d;
        }

        .confidence-medium {
            background: #feebc8;
            color: #744210;
        }

        .confidence-low {
            background: #fed7d7;
            color: #742a2a;
        }
        """
    
    def _generate_summary_section(self) -> str:
        """Genera la sección de resumen ejecutivo"""
        
        analysis = self.data.get('analysis', {})
        simulation = self.data.get('simulation', {})
        
        files_analyzed = analysis.get('files_analyzed', 0)
        issues_found = analysis.get('issues_found', 0)
        improvements = simulation.get('results', {}).get('total_improvements', 0)
        
        maintainability_before = analysis.get('metrics', {}).get('maintainability_score', 0)
        maintainability_after = simulation.get('simulated_metrics', {}).get('maintainability_score', maintainability_before)
        
        performance_gain = simulation.get('results', {}).get('performance_gain', 0) * 100
        
        return f"""
        <div class="card full-width">
            <div class="card-header">
                <div class="card-icon">📊</div>
                <div class="card-title">Resumen Ejecutivo</div>
            </div>
            
            <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 20px;">
                <div class="metric">
                    <div class="metric-label">Archivos Analizados</div>
                    <div class="metric-value">{files_analyzed}</div>
                </div>
                <div class="metric">
                    <div class="metric-label">Problemas Detectados</div>
                    <div class="metric-value">{issues_found}</div>
                </div>
                <div class="metric">
                    <div class="metric-label">Mejoras Simuladas</div>
                    <div class="metric-value">{improvements}</div>
                </div>
                <div class="metric">
                    <div class="metric-label">Ganancia de Performance</div>
                    <div class="metric-value">{performance_gain:.1f}%</div>
                </div>
            </div>
            
            <div style="margin-top: 25px;">
                <h3>Progreso de Mantenibilidad</h3>
                <div style="display: flex; justify-content: space-between; margin-bottom: 10px;">
                    <span>Antes: {maintainability_before:.1f}/100</span>
                    <span>Después: {maintainability_after:.1f}/100</span>
                </div>
                <div class="progress-bar">
                    <div class="progress-fill" style="width: {maintainability_after}%"></div>
                </div>
            </div>
        </div>
        """
    
    def _generate_analysis_section(self) -> str:
        """Genera la sección de análisis de código"""
        
        analysis = self.data.get('analysis', {})
        top_issues = analysis.get('top_issues', [])[:5]
        
        issues_html = ""
        for issue in top_issues:
            severity_class = issue.get('severity', 'low')
            issues_html += f"""
            <div class="issue-item {severity_class}">
                <strong>{issue.get('issue_type', 'Unknown').title()}</strong>
                <br>{issue.get('description', 'No description')}
                <br><small>📁 {Path(issue.get('file_path', '')).name}:{issue.get('line_number', 0)}</small>
            </div>
            """
        
        patterns = analysis.get('patterns_detected', {})
        patterns_html = ""
        for pattern, count in sorted(patterns.items(), key=lambda x: x[1], reverse=True)[:5]:
            patterns_html += f"""
            <div class="metric">
                <div class="metric-label">{pattern.replace('_', ' ').title()}</div>
                <div class="metric-value">{count}</div>
            </div>
            """
        
        return f"""
        <div class="card">
            <div class="card-header">
                <div class="card-icon">🔍</div>
                <div class="card-title">Análisis de Código</div>
            </div>
            
            <h4>Patrones Detectados</h4>
            {patterns_html}
            
            <h4 style="margin-top: 25px;">Top Issues</h4>
            <div class="issue-list">
                {issues_html}
            </div>
        </div>
        """
    
    def _generate_simulation_section(self) -> str:
        """Genera la sección de simulación de mejoras"""
        
        simulation = self.data.get('simulation', {})
        improvements = simulation.get('improvements', [])[:5]
        results = simulation.get('results', {})
        
        improvements_html = ""
        for imp in improvements:
            confidence = imp.get('confidence', 0)
            confidence_class = 'high' if confidence > 0.8 else 'medium' if confidence > 0.6 else 'low'
            
            benefits = imp.get('estimated_benefits', {})
            main_benefit = max(benefits.items(), key=lambda x: x[1]) if benefits else ('N/A', 0)
            
            improvements_html += f"""
            <div class="improvement-item">
                <div class="improvement-title">
                    {imp.get('improvement_type', 'Unknown').replace('_', ' ').title()}
                    <span class="confidence-badge confidence-{confidence_class}">
                        {confidence:.0%} confianza
                    </span>
                </div>
                <div class="improvement-benefit">
                    Beneficio principal: {main_benefit[0].replace('_', ' ').title()} (+{main_benefit[1]:.0%})
                </div>
                <small>📁 {Path(imp.get('file_path', '')).name}</small>
            </div>
            """
        
        cost = results.get('cost_estimation', {}).get('total_hours', 0)
        startup_reduction = results.get('startup_time_reduction', 0) * 100
        memory_reduction = results.get('memory_reduction', 0) * 100
        
        return f"""
        <div class="card">
            <div class="card-header">
                <div class="card-icon">🧪</div>
                <div class="card-title">Simulación de Mejoras</div>
            </div>
            
            <div class="metric">
                <div class="metric-label">Tiempo de Startup</div>
                <div class="metric-value">-{startup_reduction:.1f}%</div>
            </div>
            <div class="metric">
                <div class="metric-label">Uso de Memoria</div>
                <div class="metric-value">-{memory_reduction:.1f}%</div>
            </div>
            <div class="metric">
                <div class="metric-label">Costo Estimado</div>
                <div class="metric-value">{cost}h</div>
            </div>
            
            <h4 style="margin-top: 25px;">Mejoras Propuestas</h4>
            <div style="max-height: 300px; overflow-y: auto;">
                {improvements_html}
            </div>
        </div>
        """
    
    def _generate_learning_section(self) -> str:
        """Genera la sección de aprendizaje de errores"""
        
        learning = self.data.get('learning', {})
        patterns = learning.get('patterns_learned', 0)
        solutions = learning.get('solutions_generated', 0)
        prevention_rules = learning.get('prevention_system', {}).get('total_rules', 0)
        
        error_patterns = learning.get('error_patterns', {})
        patterns_html = ""
        
        for pattern_id, pattern in list(error_patterns.items())[:5]:
            confidence = pattern.get('confidence', 0)
            frequency = pattern.get('frequency', 0)
            error_type = pattern.get('error_type', 'Unknown')
            
            patterns_html += f"""
            <div class="metric">
                <div style="flex-grow: 1;">
                    <div class="metric-label">{error_type.title()}</div>
                    <small>Frecuencia: {frequency} | Confianza: {confidence:.0%}</small>
                </div>
            </div>
            """
        
        return f"""
        <div class="card">
            <div class="card-header">
                <div class="card-icon">🧠</div>
                <div class="card-title">Aprendizaje de Errores</div>
            </div>
            
            <div class="metric">
                <div class="metric-label">Patrones Aprendidos</div>
                <div class="metric-value">{patterns}</div>
            </div>
            <div class="metric">
                <div class="metric-label">Soluciones Auto-generadas</div>
                <div class="metric-value">{solutions}</div>
            </div>
            <div class="metric">
                <div class="metric-label">Reglas de Prevención</div>
                <div class="metric-value">{prevention_rules}</div>
            </div>
            
            <h4 style="margin-top: 25px;">Patrones Detectados</h4>
            {patterns_html}
        </div>
        """
    
    def _generate_recommendations_section(self) -> str:
        """Genera la sección de recomendaciones"""
        
        analysis_recs = self.data.get('analysis', {}).get('recommendations', [])
        learning_recs = self.data.get('learning', {}).get('recommendations', [])
        
        all_recommendations = analysis_recs + learning_recs
        all_recommendations = sorted(all_recommendations, 
                                   key=lambda x: {'high': 3, 'medium': 2, 'low': 1}[x.get('priority', 'low')], 
                                   reverse=True)[:6]
        
        recommendations_html = ""
        for rec in all_recommendations:
            priority = rec.get('priority', 'medium')
            recommendations_html += f"""
            <div class="recommendation priority-{priority}">
                <div class="recommendation-title">
                    🔥 {rec.get('title', 'Sin título')} 
                    <small>({priority} prioridad)</small>
                </div>
                <div class="recommendation-desc">
                    {rec.get('description', 'Sin descripción')}
                </div>
                <div style="margin-top: 10px;">
                    <small><strong>Esfuerzo:</strong> {rec.get('effort', 'N/A')} | 
                    <strong>Beneficio:</strong> {rec.get('estimated_benefit', 'Mejora general')}</small>
                </div>
            </div>
            """
        
        return f"""
        <div class="card full-width">
            <div class="card-header">
                <div class="card-icon">💡</div>
                <div class="card-title">Recomendaciones Prioritarias</div>
            </div>
            
            <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(400px, 1fr)); gap: 20px;">
                {recommendations_html}
            </div>
        </div>
        """
    
    def _get_javascript(self) -> str:
        """JavaScript para interactividad del dashboard"""
        
        return """
        // Animaciones y interactividad
        document.addEventListener('DOMContentLoaded', function() {
            // Animar progress bars
            const progressBars = document.querySelectorAll('.progress-fill');
            progressBars.forEach(bar => {
                const width = bar.style.width;
                bar.style.width = '0%';
                setTimeout(() => {
                    bar.style.width = width;
                }, 500);
            });
            
            // Tooltip para métricas
            const metrics = document.querySelectorAll('.metric');
            metrics.forEach(metric => {
                metric.addEventListener('mouseenter', function() {
                    this.style.transform = 'scale(1.02)';
                    this.style.boxShadow = '0 5px 15px rgba(0,0,0,0.1)';
                });
                
                metric.addEventListener('mouseleave', function() {
                    this.style.transform = 'scale(1)';
                    this.style.boxShadow = 'none';
                });
            });
            
            // Auto-refresh cada 30 segundos si hay datos nuevos
            setInterval(checkForUpdates, 30000);
        });
        
        function checkForUpdates() {
            // Placeholder para auto-refresh
            console.log('Checking for updates...');
        }
        
        // Función para exportar resultados
        function exportResults() {
            const data = {
                timestamp: new Date().toISOString(),
                analysis: """ + json.dumps(self.data.get('analysis', {}), indent=2) + """,
                simulation: """ + json.dumps(self.data.get('simulation', {}), indent=2) + """,
                learning: """ + json.dumps(self.data.get('learning', {}), indent=2) + """
            };
            
            const blob = new Blob([JSON.stringify(data, null, 2)], {type: 'application/json'});
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = 'virtual_optimizer_results.json';
            a.click();
            URL.revokeObjectURL(url);
        }
        """
    
    def save_dashboard(self) -> Path:
        """Guarda el dashboard como archivo HTML"""
        
        html_content = self.generate_html_dashboard()
        dashboard_file = self.base_path / 'dashboard.html'
        
        with open(dashboard_file, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        return dashboard_file
    
    def serve_dashboard(self, port: int = 8080):
        """Sirve el dashboard en un servidor web local"""
        
        dashboard_file = self.save_dashboard()
        
        class CustomHandler(SimpleHTTPRequestHandler):
            def __init__(self, *args, **kwargs):
                super().__init__(*args, directory=str(dashboard_file.parent), **kwargs)
        
        server = HTTPServer(('localhost', port), CustomHandler)
        
        # Abrir navegador
        dashboard_url = f"http://localhost:{port}/dashboard.html"
        threading.Timer(1.0, lambda: webbrowser.open(dashboard_url)).start()
        
        print(f"🌐 Dashboard servido en: {dashboard_url}")
        print("💡 Presiona Ctrl+C para detener el servidor")
        
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\n🛑 Servidor detenido")
            server.shutdown()


def main():
    """Función principal"""
    
    print("📊 Generando Dashboard Virtual Optimizer")
    print("=" * 45)
    
    dashboard = OptimizationDashboard(Path(__file__).parent)
    
    # Generar y guardar dashboard
    dashboard_file = dashboard.save_dashboard()
    print(f"✅ Dashboard generado: {dashboard_file}")
    
    # Servir dashboard
    print("\n🚀 Iniciando servidor web...")
    dashboard.serve_dashboard()


if __name__ == "__main__":
    main()