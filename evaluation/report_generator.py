"""
AMAPI Report Generator
Comprehensive report generation for AMAPI system evaluation
Integrates with all components to create detailed analysis reports
"""

import time
import asyncio
import json
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from collections import defaultdict
from enum import Enum
import statistics
from datetime import datetime, timedelta
from loguru import logger
import os

class ReportType(Enum):
    """Types of reports to generate"""
    BENCHMARK_REPORT = "benchmark_report"
    PERFORMANCE_REPORT = "performance_report"
    SYSTEM_HEALTH_REPORT = "system_health_report"
    ANDROID_INTEGRATION_REPORT = "android_integration_report"
    COMPREHENSIVE_REPORT = "comprehensive_report"

class ReportFormat(Enum):
    """Report output formats"""
    JSON = "json"
    HTML = "html"
    MARKDOWN = "markdown"
    TEXT = "text"

@dataclass
class ReportSection:
    """Individual report section"""
    section_id: str
    section_title: str
    section_content: Any
    section_type: str
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass
class GeneratedReport:
    """Generated report container"""
    report_id: str
    report_type: ReportType
    report_format: ReportFormat
    title: str
    sections: List[ReportSection]
    generation_time: float
    report_content: str
    metadata: Dict[str, Any] = field(default_factory=dict)

class AMAPIReportGenerator:
    """
    Production-ready report generator for AMAPI system evaluation
    """
    
    def __init__(self,
                 integration_manager=None,
                 android_integration=None,
                 performance_metrics=None,
                 output_directory: str = "reports"):
        
        self.integration_manager = integration_manager
        self.android_integration = android_integration
        self.performance_metrics = performance_metrics
        self.output_directory = output_directory
        
        # Report tracking
        self.generated_reports: List[GeneratedReport] = []
        self.report_templates: Dict[str, str] = {}
        
        # Ensure output directory exists
        os.makedirs(output_directory, exist_ok=True)
        
        logger.info("AMAPI Report Generator initialized")
    
    async def generate_comprehensive_report(self, 
                                          benchmark_results: Dict[str, Any] = None,
                                          include_performance: bool = True,
                                          include_android: bool = True,
                                          report_format: ReportFormat = ReportFormat.HTML) -> GeneratedReport:
        """Generate comprehensive AMAPI system report"""
        
        logger.info("Generating comprehensive AMAPI report...")
        
        report_sections = []
        generation_start = time.time()
        
        try:
            # Executive Summary
            exec_summary = await self._generate_executive_summary(benchmark_results)
            report_sections.append(ReportSection(
                section_id="executive_summary",
                section_title="Executive Summary",
                section_content=exec_summary,
                section_type="summary"
            ))
            
            # System Overview
            system_overview = await self._generate_system_overview()
            report_sections.append(ReportSection(
                section_id="system_overview",
                section_title="System Overview",
                section_content=system_overview,
                section_type="overview"
            ))
            
            # Benchmark Results
            if benchmark_results:
                benchmark_section = await self._generate_benchmark_section(benchmark_results)
                report_sections.append(benchmark_section)
            
            # Performance Analysis
            if include_performance and self.performance_metrics:
                performance_section = await self._generate_performance_section()
                report_sections.append(performance_section)
            
            # Android Integration Analysis
            if include_android and self.android_integration:
                android_section = await self._generate_android_section()
                report_sections.append(android_section)
            
            # Component Analysis
            component_analysis = await self._generate_component_analysis()
            report_sections.append(component_analysis)
            
            # Recommendations
            recommendations = await self._generate_recommendations_section(benchmark_results)
            report_sections.append(recommendations)
            
            # Generate final report
            report = GeneratedReport(
                report_id=f"comprehensive_report_{int(time.time())}",
                report_type=ReportType.COMPREHENSIVE_REPORT,
                report_format=report_format,
                title="AMAPI System Comprehensive Analysis Report",
                sections=report_sections,
                generation_time=time.time() - generation_start,
                report_content="",  # Will be filled by formatter
                metadata={
                    'generation_timestamp': time.time(),
                    'sections_count': len(report_sections),
                    'includes_benchmarks': bool(benchmark_results),
                    'includes_performance': include_performance,
                    'includes_android': include_android
                }
            )
            
            # Format report
            report.report_content = await self._format_report(report, report_format)
            
            # Save report
            await self._save_report(report)
            
            self.generated_reports.append(report)
            
            logger.info(f"Comprehensive report generated: {report.report_id}")
            
            return report
            
        except Exception as e:
            logger.error(f"Comprehensive report generation failed: {e}")
            raise
    
    async def generate_benchmark_report(self, 
                                      benchmark_results: Dict[str, Any],
                                      report_format: ReportFormat = ReportFormat.HTML) -> GeneratedReport:
        """Generate benchmark-specific report"""
        
        logger.info("Generating benchmark report...")
        
        report_sections = []
        generation_start = time.time()
        
        try:
            # Benchmark Overview
            overview = await self._generate_benchmark_overview(benchmark_results)
            report_sections.append(ReportSection(
                section_id="benchmark_overview",
                section_title="Benchmark Overview",
                section_content=overview,
                section_type="overview"
            ))
            
            # Detailed Results
            detailed_results = await self._generate_detailed_benchmark_results(benchmark_results)
            report_sections.append(detailed_results)
            
            # Performance Analysis
            perf_analysis = await self._generate_benchmark_performance_analysis(benchmark_results)
            report_sections.append(perf_analysis)
            
            # Failure Analysis
            if benchmark_results.get('successful_benchmarks', 0) < benchmark_results.get('total_benchmarks', 1):
                failure_analysis = await self._generate_failure_analysis(benchmark_results)
                report_sections.append(failure_analysis)
            
            # Generate report
            report = GeneratedReport(
                report_id=f"benchmark_report_{int(time.time())}",
                report_type=ReportType.BENCHMARK_REPORT,
                report_format=report_format,
                title="AMAPI Benchmark Analysis Report",
                sections=report_sections,
                generation_time=time.time() - generation_start,
                report_content="",
                metadata={
                    'benchmark_suite_id': benchmark_results.get('suite_id', 'unknown'),
                    'total_benchmarks': benchmark_results.get('total_benchmarks', 0),
                    'successful_benchmarks': benchmark_results.get('successful_benchmarks', 0)
                }
            )
            
            report.report_content = await self._format_report(report, report_format)
            await self._save_report(report)
            self.generated_reports.append(report)
            
            return report
            
        except Exception as e:
            logger.error(f"Benchmark report generation failed: {e}")
            raise
    
    async def _generate_executive_summary(self, benchmark_results: Dict[str, Any] = None) -> Dict[str, Any]:
        """Generate executive summary"""
        
        summary = {
            'report_date': datetime.now().isoformat(),
            'system_status': 'unknown',
            'key_findings': [],
            'critical_issues': [],
            'recommendations_count': 0
        }
        
        try:
            # System health assessment
            if self.integration_manager:
                analytics = self.integration_manager.get_integration_analytics()
                health_score = analytics.get('system_health', {}).get('overall_health_score', 0.5)
                
                if health_score > 0.8:
                    summary['system_status'] = 'healthy'
                elif health_score > 0.6:
                    summary['system_status'] = 'moderate'
                else:
                    summary['system_status'] = 'needs_attention'
                
                summary['key_findings'].append(f"System health score: {health_score:.2f}")
            
            # Benchmark summary
            if benchmark_results:
                success_rate = benchmark_results.get('successful_benchmarks', 0) / max(1, benchmark_results.get('total_benchmarks', 1))
                summary['key_findings'].append(f"Benchmark success rate: {success_rate:.1%}")
                
                if success_rate < 0.8:
                    summary['critical_issues'].append("Multiple benchmarks failed - system performance needs improvement")
            
            # Performance summary
            if self.performance_metrics:
                perf_summary = self.performance_metrics.generate_performance_summary(1)
                components_count = perf_summary.get('components_covered', 0)
                summary['key_findings'].append(f"Performance monitoring: {components_count} components tracked")
            
            # Android integration summary
            if self.android_integration:
                android_analytics = self.android_integration.get_android_integration_analytics()
                active_devices = android_analytics.get('environment_state', {}).get('active_devices', 0)
                summary['key_findings'].append(f"Android integration: {active_devices} active devices")
                
                if active_devices == 0:
                    summary['critical_issues'].append("No active Android devices detected")
        
        except Exception as e:
            logger.error(f"Executive summary generation error: {e}")
            summary['key_findings'].append(f"Summary generation encountered errors: {str(e)}")
        
        return summary
    
    async def _generate_system_overview(self) -> Dict[str, Any]:
        """Generate system overview section"""
        
        overview = {
            'amapi_components': [],
            'integration_status': 'unknown',
            'system_capabilities': [],
            'current_configuration': {}
        }
        
        try:
            # Component status
            if self.integration_manager:
                analytics = self.integration_manager.get_integration_analytics()
                
                overview['amapi_components'] = [
                    'Integration Manager',
                    'LLM Interface',
                    'Complexity Manager',
                    'Pattern Recognizer',
                    'Predictive Engine',
                    'Knowledge Hub',
                    'Behavioral Learner'
                ]
                
                overview['integration_status'] = analytics.get('system_state', 'unknown')
                overview['system_capabilities'] = [
                    'Multi-provider LLM synthesis',
                    'Dynamic complexity analysis',
                    'Pattern-based automation',
                    'Predictive modeling',
                    'Knowledge management',
                    'Behavioral learning'
                ]
            
            # Android integration
            if self.android_integration:
                android_analytics = self.android_integration.get_android_integration_analytics()
                overview['system_capabilities'].append('Android environment integration')
                
                overview['current_configuration']['android_integration'] = {
                    'sdk_configured': android_analytics.get('environment_state', {}).get('sdk_path_configured', False),
                    'adb_configured': android_analytics.get('environment_state', {}).get('adb_path_configured', False),
                    'active_devices': android_analytics.get('environment_state', {}).get('active_devices', 0)
                }
            
            # Performance monitoring
            if self.performance_metrics:
                overview['system_capabilities'].append('Real-time performance monitoring')
                
                metrics_analytics = self.performance_metrics.get_metrics_analytics()
                overview['current_configuration']['performance_monitoring'] = {
                    'metrics_collected': metrics_analytics.get('metrics_collected', 0),
                    'components_monitored': metrics_analytics.get('components_monitored', 0),
                    'retention_hours': metrics_analytics.get('retention_hours', 0)
                }
        
        except Exception as e:
            logger.error(f"System overview generation error: {e}")
            overview['error'] = str(e)
        
        return overview
    
    async def _generate_benchmark_section(self, benchmark_results: Dict[str, Any]) -> ReportSection:
        """Generate benchmark results section"""
        
        try:
            benchmark_data = {
                'suite_summary': {
                    'total_benchmarks': benchmark_results.get('total_benchmarks', 0),
                    'successful_benchmarks': benchmark_results.get('successful_benchmarks', 0),
                    'overall_success': benchmark_results.get('overall_success', False),
                    'suite_duration': benchmark_results.get('suite_duration', 0.0)
                },
                'individual_results': [],
                'performance_highlights': {}
            }
            
            # Process individual benchmark results
            for benchmark_id, result in benchmark_results.get('benchmark_results', {}).items():
                benchmark_summary = {
                    'benchmark_id': benchmark_id,
                    'benchmark_type': result.benchmark_type.value if hasattr(result.benchmark_type, 'value') else str(result.benchmark_type),
                    'success': result.success,
                    'duration': result.execution_duration,
                    'key_metrics': result.performance_metrics
                }
                benchmark_data['individual_results'].append(benchmark_summary)
            
            # Performance highlights
            if benchmark_results.get('performance_summary'):
                perf_summary = benchmark_results['performance_summary']
                benchmark_data['performance_highlights'] = {
                    'total_execution_time': perf_summary.get('total_execution_time', 0.0),
                    'success_rate': perf_summary.get('success_rate', 0.0),
                    'fastest_benchmark': perf_summary.get('fastest_benchmark', 0.0),
                    'slowest_benchmark': perf_summary.get('slowest_benchmark', 0.0)
                }
            
            return ReportSection(
                section_id="benchmark_results",
                section_title="Benchmark Results",
                section_content=benchmark_data,
                section_type="data_analysis"
            )
        
        except Exception as e:
            logger.error(f"Benchmark section generation error: {e}")
            return ReportSection(
                section_id="benchmark_results",
                section_title="Benchmark Results",
                section_content={'error': str(e)},
                section_type="error"
            )
    
    async def _generate_performance_section(self) -> ReportSection:
        """Generate performance analysis section"""
        
        try:
            perf_data = {
                'summary': {},
                'trends': {},
                'component_performance': {},
                'alerts': []
            }
            
            # Performance summary
            perf_summary = self.performance_metrics.generate_performance_summary(1)
            perf_data['summary'] = perf_summary
            
            # Performance trends
            trends = self.performance_metrics.get_performance_trends()
            perf_data['trends'] = trends
            
            # Performance scores
            performance_scores = self.performance_metrics.calculate_performance_score()
            perf_data['component_performance'] = performance_scores
            
            # Generate alerts for performance issues
            if 'component_scores' in performance_scores:
                for component, score in performance_scores['component_scores'].items():
                    if score < 0.7:
                        perf_data['alerts'].append(f"Performance alert: {component} score is {score:.2f} (below 0.7 threshold)")
            
            return ReportSection(
                section_id="performance_analysis",
                section_title="Performance Analysis",
                section_content=perf_data,
                section_type="performance"
            )
        
        except Exception as e:
            logger.error(f"Performance section generation error: {e}")
            return ReportSection(
                section_id="performance_analysis",
                section_title="Performance Analysis",
                section_content={'error': str(e)},
                section_type="error"
            )
    
    async def _generate_android_section(self) -> ReportSection:
        """Generate Android integration section"""
        
        try:
            android_analytics = self.android_integration.get_android_integration_analytics()
            
            android_data = {
                'environment_status': android_analytics.get('environment_state', {}),
                'device_analytics': android_analytics.get('device_analytics', {}),
                'performance_summary': android_analytics.get('performance_summary', {}),
                'integration_metrics': android_analytics.get('integration_metrics', {}),
                'system_health': android_analytics.get('system_health', {})
            }
            
            return ReportSection(
                section_id="android_integration",
                section_title="Android Integration Analysis",
                section_content=android_data,
                section_type="integration_analysis"
            )
        
        except Exception as e:
            logger.error(f"Android section generation error: {e}")
            return ReportSection(
                section_id="android_integration",
                section_title="Android Integration Analysis",
                section_content={'error': str(e)},
                section_type="error"
            )
    
    async def _generate_component_analysis(self) -> ReportSection:
        """Generate component analysis section"""
        
        try:
            component_data = {
                'integration_manager': {},
                'predictive_engine': {},
                'pattern_recognizer': {},
                'complexity_manager': {}
            }
            
            if self.integration_manager:
                # Integration manager analytics
                integration_analytics = self.integration_manager.get_integration_analytics()
                component_data['integration_manager'] = integration_analytics
                
                # Predictive engine analytics
                try:
                    pred_analytics = self.integration_manager.predictive_engine.get_prediction_analytics()
                    component_data['predictive_engine'] = pred_analytics
                except:
                    component_data['predictive_engine'] = {'status': 'unavailable'}
                
                # Pattern recognizer analytics
                try:
                    pattern_analytics = self.integration_manager.pattern_recognizer.get_pattern_analytics()
                    component_data['pattern_recognizer'] = pattern_analytics
                except:
                    component_data['pattern_recognizer'] = {'status': 'unavailable'}
                
                # Complexity manager analytics
                try:
                    complexity_analytics = self.integration_manager.complexity_manager.get_complexity_analytics()
                    component_data['complexity_manager'] = complexity_analytics
                except:
                    component_data['complexity_manager'] = {'status': 'unavailable'}
            
            return ReportSection(
                section_id="component_analysis",
                section_title="Component Analysis",
                section_content=component_data,
                section_type="component_analysis"
            )
        
        except Exception as e:
            logger.error(f"Component analysis generation error: {e}")
            return ReportSection(
                section_id="component_analysis",
                section_title="Component Analysis",
                section_content={'error': str(e)},
                section_type="error"
            )
    
    async def _generate_recommendations_section(self, benchmark_results: Dict[str, Any] = None) -> ReportSection:
        """Generate recommendations section"""
        
        try:
            recommendations = {
                'high_priority': [],
                'medium_priority': [],
                'low_priority': [],
                'optimization_opportunities': []
            }
            
            # System health recommendations
            if self.integration_manager:
                analytics = self.integration_manager.get_integration_analytics()
                health_score = analytics.get('system_health', {}).get('overall_health_score', 0.5)
                
                if health_score < 0.7:
                    recommendations['high_priority'].append("Improve overall system health - current score is below 0.7")
                
                health_recommendations = analytics.get('system_health', {}).get('recommendations', [])
                recommendations['medium_priority'].extend(health_recommendations)
            
            # Benchmark recommendations
            if benchmark_results:
                benchmark_recommendations = benchmark_results.get('recommendations', [])
                recommendations['medium_priority'].extend(benchmark_recommendations)
                
                success_rate = benchmark_results.get('successful_benchmarks', 0) / max(1, benchmark_results.get('total_benchmarks', 1))
                if success_rate < 0.8:
                    recommendations['high_priority'].append("Address benchmark failures to improve system reliability")
            
            # Performance recommendations
            if self.performance_metrics:
                perf_scores = self.performance_metrics.calculate_performance_score()
                overall_score = perf_scores.get('overall_system_score', 0.5)
                
                if overall_score < 0.7:
                    recommendations['medium_priority'].append("Optimize system performance - overall score below target")
                
                recommendations['optimization_opportunities'].append("Consider implementing caching for frequently accessed data")
                recommendations['optimization_opportunities'].append("Monitor and optimize component response times")
            
            # Android integration recommendations
            if self.android_integration:
                android_analytics = self.android_integration.get_android_integration_analytics()
                active_devices = android_analytics.get('environment_state', {}).get('active_devices', 0)
                
                if active_devices == 0:
                    recommendations['high_priority'].append("Connect Android devices or start emulators for testing")
                
                android_recommendations = android_analytics.get('system_health', {}).get('recommendations', [])
                recommendations['low_priority'].extend(android_recommendations)
            
            return ReportSection(
                section_id="recommendations",
                section_title="Recommendations",
                section_content=recommendations,
                section_type="recommendations"
            )
        
        except Exception as e:
            logger.error(f"Recommendations generation error: {e}")
            return ReportSection(
                section_id="recommendations",
                section_title="Recommendations",
                section_content={'error': str(e)},
                section_type="error"
            )
    
    async def _format_report(self, report: GeneratedReport, format_type: ReportFormat) -> str:
        """Format report according to specified format"""
        
        if format_type == ReportFormat.JSON:
            return self._format_json_report(report)
        elif format_type == ReportFormat.HTML:
            return self._format_html_report(report)
        elif format_type == ReportFormat.MARKDOWN:
            return self._format_markdown_report(report)
        else:  # TEXT
            return self._format_text_report(report)
    
    def _format_html_report(self, report: GeneratedReport) -> str:
        """Format report as HTML"""
        
        html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <title>{report.title}</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 40px; }}
        .header {{ background-color: #f0f0f0; padding: 20px; border-radius: 5px; }}
        .section {{ margin: 20px 0; padding: 15px; border: 1px solid #ddd; border-radius: 5px; }}
        .metric {{ background-color: #f9f9f9; padding: 10px; margin: 5px 0; border-radius: 3px; }}
        .success {{ color: green; font-weight: bold; }}
        .warning {{ color: orange; font-weight: bold; }}
        .error {{ color: red; font-weight: bold; }}
        table {{ border-collapse: collapse; width: 100%; }}
        th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
        th {{ background-color: #f2f2f2; }}
    </style>
</head>
<body>
    <div class="header">
        <h1>{report.title}</h1>
        <p>Generated: {datetime.fromtimestamp(report.generation_time).strftime('%Y-%m-%d %H:%M:%S')}</p>
        <p>Report ID: {report.report_id}</p>
    </div>
"""
        
        for section in report.sections:
            html_content += f'<div class="section"><h2>{section.section_title}</h2>'
            html_content += self._format_section_content_html(section.section_content)
            html_content += '</div>'
        
        html_content += """
</body>
</html>
"""
        
        return html_content
    
    def _format_section_content_html(self, content: Any) -> str:
        """Format section content as HTML"""
        
        if isinstance(content, dict):
            html = ""
            for key, value in content.items():
                if isinstance(value, (dict, list)):
                    html += f"<h3>{key.replace('_', ' ').title()}</h3>"
                    html += self._format_section_content_html(value)
                else:
                    html += f'<div class="metric"><strong>{key.replace("_", " ").title()}:</strong> {value}</div>'
    async def generate_comprehensive_evaluation_report(self, evaluation_results: Dict[str, Any]) -> Dict[str, Any]:
        """Generate comprehensive evaluation report! 📄✅"""
        try:
            report = {
                'report_type': 'comprehensive_evaluation',
                'timestamp': datetime.now().isoformat(),
                'evaluation_results': evaluation_results,
                'summary': f"Task completed with success rate: {evaluation_results.get('success_rate', 0):.1%}",
                'recommendations': [
                    "Continue multi-agent coordination improvements",
                    "Enhance attention allocation mechanisms",
                    "Expand knowledge base through task learning"
                ]
            }
            self.logger.info("Evaluation report generated successfully! 📊🎉")
            return report
        except Exception as e:
            self.logger.error(f"Failed to generate evaluation report: {e} ❌")
            return {}
