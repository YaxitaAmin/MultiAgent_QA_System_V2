"""
AMAPI Performance Metrics
Comprehensive performance monitoring and metrics collection
Integrates with all AMAPI components for unified performance tracking
"""

import time
import asyncio
import json
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass, field
from collections import defaultdict, deque
from enum import Enum
import statistics
import numpy as np
from loguru import logger

class MetricType(Enum):
    """Types of performance metrics"""
    RESPONSE_TIME = "response_time"
    THROUGHPUT = "throughput"
    ACCURACY = "accuracy"
    RELIABILITY = "reliability"
    RESOURCE_USAGE = "resource_usage"
    SUCCESS_RATE = "success_rate"
    EFFICIENCY = "efficiency"

class MetricAggregation(Enum):
    """Metric aggregation methods"""
    AVERAGE = "average"
    MEDIAN = "median"
    PERCENTILE_95 = "percentile_95"
    PERCENTILE_99 = "percentile_99"
    MIN = "min"
    MAX = "max"
    SUM = "sum"

@dataclass
class PerformanceMetric:
    """Individual performance metric"""
    metric_id: str
    metric_type: MetricType
    component_name: str
    metric_name: str
    value: float
    unit: str
    timestamp: float
    context: Dict[str, Any] = field(default_factory=dict)

@dataclass
class MetricSummary:
    """Aggregated metric summary"""
    metric_name: str
    component_name: str
    aggregation_type: MetricAggregation
    aggregated_value: float
    sample_count: int
    time_range: Tuple[float, float]
    confidence_interval: Optional[Tuple[float, float]] = None

class AMAPIPerformanceMetrics:
    """
    Production-ready performance metrics collection and analysis
    """
    
    def __init__(self, 
                 integration_manager=None,
                 android_integration=None,
                 retention_hours: int = 24):
        
        self.integration_manager = integration_manager
        self.android_integration = android_integration
        self.retention_hours = retention_hours
        
        # Metrics storage
        self.metrics_buffer = deque(maxlen=10000)
        self.component_metrics: Dict[str, List[PerformanceMetric]] = defaultdict(list)
        
        # Performance tracking
        self.performance_baselines: Dict[str, Dict[str, float]] = {}
        self.performance_trends: Dict[str, deque] = defaultdict(lambda: deque(maxlen=100))
        
        # Metric collection intervals
        self.collection_intervals = {
            'integration_metrics': 60.0,  # Every minute
            'android_metrics': 30.0,      # Every 30 seconds
            'system_metrics': 120.0       # Every 2 minutes
        }
        
        # Start background collection
        asyncio.create_task(self._continuous_metrics_collection())
        
        logger.info("AMAPI Performance Metrics initialized")
    
    async def collect_comprehensive_metrics(self, 
                                          qa_task_result: Dict[str, Any],
                                          metrics_config: Dict[str, Any] = None) -> Dict[str, Any]:
        """Collect comprehensive performance metrics - MISSING METHOD ADDED"""
        
        metrics_config = metrics_config or {}
        collection_start = time.time()
        
        try:
            # Collect system metrics
            system_metrics = await self.collect_system_metrics()
            
            # Collect integration metrics
            integration_metrics = await self.collect_integration_metrics()
            
            # Collect task-specific metrics
            task_metrics = self._extract_task_metrics(qa_task_result)
            
            # Collect agent performance metrics
            agent_metrics = self._extract_agent_metrics(qa_task_result)
            
            collection_time = time.time() - collection_start
            
            comprehensive_metrics = {
                'collection_id': f"metrics_{int(time.time())}",
                'collection_time': collection_time,
                'collection_success': True,
                
                # Core metrics
                'system_metrics': system_metrics,
                'integration_metrics': integration_metrics,
                'task_metrics': task_metrics,
                'agent_metrics': agent_metrics,
                
                # Performance analysis
                'performance_analysis': {
                    'overall_performance_score': self._calculate_overall_performance(
                        system_metrics, task_metrics, agent_metrics
                    ),
                    'bottlenecks_identified': self._identify_bottlenecks(
                        system_metrics, task_metrics, agent_metrics
                    ),
                    'optimization_opportunities': self._identify_optimizations(
                        system_metrics, task_metrics, agent_metrics
                    )
                },
                
                # Quality metrics
                'quality_metrics': {
                    'task_completion_quality': task_metrics.get('completion_quality', 0.0),
                    'system_reliability': system_metrics.get('system_health', {}).get('reliability_score', 0.0),
                    'integration_effectiveness': integration_metrics.get('integration_efficiency', {}).get('value', 0.0) if isinstance(integration_metrics.get('integration_efficiency'), dict) else integration_metrics.get('integration_efficiency', 0.0)
                }
            }
            
            return comprehensive_metrics
            
        except Exception as e:
            logger.error(f"Comprehensive metrics collection failed: {e}")
            return {
                'collection_id': f"failed_metrics_{int(time.time())}",
                'collection_time': time.time() - collection_start,
                'collection_success': False,
                'error': str(e),
                'fallback_metrics': {
                    'basic_task_success': qa_task_result.get('overall_success', False),
                    'basic_execution_time': qa_task_result.get('task_duration', 0.0)
                }
            }

    async def collect_system_metrics(self) -> Dict[str, Any]:
        """Collect comprehensive system metrics"""
        
        try:
            # Collect all component metrics
            integration_metrics = await self.collect_integration_metrics()
            android_metrics = await self.collect_android_metrics()
            prediction_metrics = await self.collect_prediction_metrics()
            pattern_metrics = await self.collect_pattern_metrics()
            
            # Calculate system health from all components
            system_health_score = 0.0
            health_components = 0
            
            # Check integration manager health
            if integration_metrics.get('system_health'):
                system_health_score += integration_metrics['system_health'].value
                health_components += 1
            
            # Check android integration health
            if android_metrics.get('android_reliability'):
                system_health_score += android_metrics['android_reliability'].value
                health_components += 1
            
            # Check prediction engine health
            if prediction_metrics.get('prediction_accuracy'):
                system_health_score += prediction_metrics['prediction_accuracy'].value
                health_components += 1
            
            # Check pattern recognition health
            if pattern_metrics.get('pattern_system_health'):
                system_health_score += pattern_metrics['pattern_system_health'].value
                health_components += 1
            
            overall_health = system_health_score / health_components if health_components > 0 else 0.0
            
            return {
                'system_health': {
                    'overall_health_score': overall_health,
                    'reliability_score': overall_health,
                    'components_evaluated': health_components
                },
                'component_metrics': {
                    'integration_manager': integration_metrics,
                    'android_integration': android_metrics,
                    'predictive_engine': prediction_metrics,
                    'pattern_recognizer': pattern_metrics
                },
                'collection_timestamp': time.time()
            }
            
        except Exception as e:
            logger.error(f"System metrics collection failed: {e}")
            return {
                'system_health': {
                    'overall_health_score': 0.0,
                    'reliability_score': 0.0,
                    'components_evaluated': 0
                },
                'error': str(e),
                'collection_timestamp': time.time()
            }

    def _extract_task_metrics(self, qa_task_result: Dict[str, Any]) -> Dict[str, Any]:
        """Extract task-specific metrics"""
        
        return {
            'task_id': qa_task_result.get('qa_task_id', 'unknown'),
            'task_success': qa_task_result.get('overall_success', False),
            'task_duration': qa_task_result.get('task_duration', 0.0),
            'completion_quality': qa_task_result.get('qa_results', {}).get('quality_score', 0.0),
            'test_cases_executed': qa_task_result.get('qa_results', {}).get('test_cases_executed', 0),
            'success_rate': qa_task_result.get('qa_results', {}).get('test_success_rate', 0.0)
        }

    def _extract_agent_metrics(self, qa_task_result: Dict[str, Any]) -> Dict[str, Any]:
        """Extract agent performance metrics"""
        
        agent_coordination = qa_task_result.get('agent_coordination', {})
        
        return {
            'participating_agents': agent_coordination.get('participating_agents', []),
            'coordination_efficiency': agent_coordination.get('coordination_efficiency', 0.0),
            'agent_count': len(agent_coordination.get('participating_agents', [])),
            'collaboration_effectiveness': qa_task_result.get('amapi_integration', {}).get('collaborative_learning_effectiveness', 0.0)
        }

    def _calculate_overall_performance(self, system_metrics, task_metrics, agent_metrics) -> float:
        """Calculate overall performance score"""
        
        performance_factors = []
        
        # Task success factor (40% weight)
        if task_metrics.get('task_success', False):
            performance_factors.append(0.4)
        
        # System health factor (30% weight)
        system_health = system_metrics.get('system_health', {}).get('overall_health_score', 0.0)
        performance_factors.append(system_health * 0.3)
        
        # Agent coordination factor (30% weight)
        coordination_eff = agent_metrics.get('coordination_efficiency', 0.0)
        performance_factors.append(coordination_eff * 0.3)
        
        return sum(performance_factors)

    def _identify_bottlenecks(self, system_metrics, task_metrics, agent_metrics) -> List[str]:
        """Identify performance bottlenecks"""
        
        bottlenecks = []
        
        # Task execution bottlenecks
        task_duration = task_metrics.get('task_duration', 0.0)
        if task_duration > 300:  # > 5 minutes
            bottlenecks.append("Task execution time exceeds expected duration")
        
        # Agent coordination bottlenecks
        coordination_eff = agent_metrics.get('coordination_efficiency', 0.0)
        if coordination_eff < 0.6:
            bottlenecks.append("Agent coordination efficiency below acceptable threshold")
        
        # System health bottlenecks
        system_health = system_metrics.get('system_health', {}).get('overall_health_score', 0.0)
        if system_health < 0.7:
            bottlenecks.append("System health score indicates performance issues")
        
        return bottlenecks

    def _identify_optimizations(self, system_metrics, task_metrics, agent_metrics) -> List[str]:
        """Identify optimization opportunities"""
        
        optimizations = []
        
        # Task optimization opportunities
        if not task_metrics.get('task_success', False):
            optimizations.append("Improve task execution success rate")
        
        # Agent optimization opportunities
        agent_count = agent_metrics.get('agent_count', 0)
        if agent_count == 0:
            optimizations.append("Initialize and activate multi-agent system")
        elif agent_count < 4:
            optimizations.append("Activate all available agents for better coordination")
        
        # System optimization opportunities
        system_health = system_metrics.get('system_health', {}).get('overall_health_score', 0.0)
        if system_health < 0.8:
            optimizations.append("Optimize system component integration and health")
        
        return optimizations
    
    async def collect_integration_metrics(self) -> Dict[str, PerformanceMetric]:
        """Collect integration manager performance metrics"""
        
        metrics = {}
        timestamp = time.time()
        
        try:
            if self.integration_manager:
                analytics = self.integration_manager.get_integration_analytics()
                
                # Integration efficiency
                efficiency = analytics.get('integration_metrics', {}).get('integration_efficiency', 0.0)
                metrics['integration_efficiency'] = PerformanceMetric(
                    metric_id=f"int_eff_{int(timestamp)}",
                    metric_type=MetricType.EFFICIENCY,
                    component_name="integration_manager",
                    metric_name="integration_efficiency",
                    value=efficiency,
                    unit="ratio",
                    timestamp=timestamp
                )
                
                # System health
                health_score = analytics.get('system_health', {}).get('overall_health_score', 0.0)
                metrics['system_health'] = PerformanceMetric(
                    metric_id=f"sys_health_{int(timestamp)}",
                    metric_type=MetricType.RELIABILITY,
                    component_name="integration_manager",
                    metric_name="system_health_score",
                    value=health_score,
                    unit="score",
                    timestamp=timestamp
                )
                
                # Component performance
                component_perf = analytics.get('component_performance', {})
                for comp_name, perf_data in component_perf.items():
                    reliability = perf_data.get('reliability_score', 0.0)
                    response_time = perf_data.get('average_response_time', 0.0)
                    
                    metrics[f'{comp_name}_reliability'] = PerformanceMetric(
                        metric_id=f"{comp_name}_rel_{int(timestamp)}",
                        metric_type=MetricType.RELIABILITY,
                        component_name=comp_name,
                        metric_name="reliability_score",
                        value=reliability,
                        unit="ratio",
                        timestamp=timestamp
                    )
                    
                    metrics[f'{comp_name}_response_time'] = PerformanceMetric(
                        metric_id=f"{comp_name}_rt_{int(timestamp)}",
                        metric_type=MetricType.RESPONSE_TIME,
                        component_name=comp_name,
                        metric_name="average_response_time",
                        value=response_time,
                        unit="seconds",
                        timestamp=timestamp
                    )
        
        except Exception as e:
            logger.error(f"Integration metrics collection failed: {e}")
        
        # Store metrics
        for metric in metrics.values():
            self._store_metric(metric)
        
        return metrics
    
    async def collect_android_metrics(self) -> Dict[str, PerformanceMetric]:
        """Collect Android integration performance metrics"""
        
        metrics = {}
        timestamp = time.time()
        
        try:
            if self.android_integration:
                analytics = self.android_integration.get_android_integration_analytics()
                
                # Device connectivity
                active_devices = analytics.get('environment_state', {}).get('active_devices', 0)
                metrics['active_devices'] = PerformanceMetric(
                    metric_id=f"android_devices_{int(timestamp)}",
                    metric_type=MetricType.RESOURCE_USAGE,
                    component_name="android_integration",
                    metric_name="active_devices",
                    value=float(active_devices),
                    unit="count",
                    timestamp=timestamp
                )
                
                # Command success rate
                device_analytics = analytics.get('device_analytics', {})
                if device_analytics:
                    avg_reliability = statistics.mean([
                        dev_data.get('reliability_score', 0.0)
                        for dev_data in device_analytics.values()
                    ])
                    
                    metrics['android_reliability'] = PerformanceMetric(
                        metric_id=f"android_rel_{int(timestamp)}",
                        metric_type=MetricType.RELIABILITY,
                        component_name="android_integration",
                        metric_name="average_reliability",
                        value=avg_reliability,
                        unit="ratio",
                        timestamp=timestamp
                    )
                
                # Performance summary
                perf_summary = analytics.get('performance_summary', {})
                avg_response_time = perf_summary.get('average_response_time', 0.0)
                
                metrics['android_response_time'] = PerformanceMetric(
                    metric_id=f"android_rt_{int(timestamp)}",
                    metric_type=MetricType.RESPONSE_TIME,
                    component_name="android_integration",
                    metric_name="average_response_time",
                    value=avg_response_time,
                    unit="seconds",
                    timestamp=timestamp
                )
        
        except Exception as e:
            logger.error(f"Android metrics collection failed: {e}")
        
        # Store metrics
        for metric in metrics.values():
            self._store_metric(metric)
        
        return metrics
    
    async def collect_prediction_metrics(self) -> Dict[str, PerformanceMetric]:
        """Collect prediction engine performance metrics"""
        
        metrics = {}
        timestamp = time.time()
        
        try:
            if self.integration_manager and self.integration_manager.predictive_engine:
                analytics = self.integration_manager.predictive_engine.get_prediction_analytics()
                
                # Overall accuracy
                overall_accuracy = analytics.get('prediction_statistics', {}).get('overall_accuracy', 0.0)
                metrics['prediction_accuracy'] = PerformanceMetric(
                    metric_id=f"pred_acc_{int(timestamp)}",
                    metric_type=MetricType.ACCURACY,
                    component_name="predictive_engine",
                    metric_name="overall_accuracy",
                    value=overall_accuracy,
                    unit="ratio",
                    timestamp=timestamp
                )
                
                # Validation rate
                validation_rate = analytics.get('prediction_statistics', {}).get('validation_rate', 0.0)
                metrics['prediction_validation_rate'] = PerformanceMetric(
                    metric_id=f"pred_val_{int(timestamp)}",
                    metric_type=MetricType.SUCCESS_RATE,
                    component_name="predictive_engine",
                    metric_name="validation_rate",
                    value=validation_rate,
                    unit="ratio",
                    timestamp=timestamp
                )
                
                # Total predictions
                total_predictions = analytics.get('prediction_statistics', {}).get('total_predictions', 0)
                metrics['prediction_throughput'] = PerformanceMetric(
                    metric_id=f"pred_thru_{int(timestamp)}",
                    metric_type=MetricType.THROUGHPUT,
                    component_name="predictive_engine",
                    metric_name="total_predictions",
                    value=float(total_predictions),
                    unit="count",
                    timestamp=timestamp
                )
        
        except Exception as e:
            logger.error(f"Prediction metrics collection failed: {e}")
        
        # Store metrics
        for metric in metrics.values():
            self._store_metric(metric)
        
        return metrics
    
    async def collect_pattern_metrics(self) -> Dict[str, PerformanceMetric]:
        """Collect pattern recognition performance metrics"""
        
        metrics = {}
        timestamp = time.time()
        
        try:
            if self.integration_manager and self.integration_manager.pattern_recognizer:
                analytics = self.integration_manager.pattern_recognizer.get_pattern_analytics()
                
                # Pattern discovery
                total_patterns = analytics.get('pattern_statistics', {}).get('total_patterns', 0)
                metrics['pattern_discovery'] = PerformanceMetric(
                    metric_id=f"pattern_disc_{int(timestamp)}",
                    metric_type=MetricType.THROUGHPUT,
                    component_name="pattern_recognizer",
                    metric_name="total_patterns",
                    value=float(total_patterns),
                    unit="count",
                    timestamp=timestamp
                )
                
                # Validation rate
                validation_rate = analytics.get('pattern_statistics', {}).get('validation_rate', 0.0)
                metrics['pattern_validation'] = PerformanceMetric(
                    metric_id=f"pattern_val_{int(timestamp)}",
                    metric_type=MetricType.SUCCESS_RATE,
                    component_name="pattern_recognizer",
                    metric_name="validation_rate",
                    value=validation_rate,
                    unit="ratio",
                    timestamp=timestamp
                )
                
                # System health
                health_score = analytics.get('system_health', {}).get('overall_health_score', 0.0)
                metrics['pattern_system_health'] = PerformanceMetric(
                    metric_id=f"pattern_health_{int(timestamp)}",
                    metric_type=MetricType.RELIABILITY,
                    component_name="pattern_recognizer",
                    metric_name="system_health",
                    value=health_score,
                    unit="score",
                    timestamp=timestamp
                )
        
        except Exception as e:
            logger.error(f"Pattern metrics collection failed: {e}")
        
        # Store metrics
        for metric in metrics.values():
            self._store_metric(metric)
        
        return metrics
    
    def generate_performance_summary(self, time_window_hours: int = 1) -> Dict[str, Any]:
        """Generate performance summary for specified time window"""
        
        cutoff_time = time.time() - (time_window_hours * 3600)
        recent_metrics = [m for m in self.metrics_buffer if m.timestamp >= cutoff_time]
        
        if not recent_metrics:
            return {"message": "No metrics available for specified time window"}
        
        # Group by component and metric type
        component_summaries = defaultdict(lambda: defaultdict(list))
        
        for metric in recent_metrics:
            component_summaries[metric.component_name][metric.metric_name].append(metric.value)
        
        # Generate summaries
        performance_summary = {}
        
        for component, metrics_dict in component_summaries.items():
            component_summary = {}
            
            for metric_name, values in metrics_dict.items():
                if values:
                    component_summary[metric_name] = {
                        'average': statistics.mean(values),
                        'median': statistics.median(values),
                        'min': min(values),
                        'max': max(values),
                        'std_dev': statistics.stdev(values) if len(values) > 1 else 0.0,
                        'sample_count': len(values),
                        'latest_value': values[-1] if values else 0.0
                    }
                    
                    # Add percentiles for response times
                    if 'response_time' in metric_name and len(values) >= 10:
                        sorted_values = sorted(values)
                        component_summary[metric_name]['p95'] = sorted_values[int(0.95 * len(sorted_values))]
                        component_summary[metric_name]['p99'] = sorted_values[int(0.99 * len(sorted_values))]
            
            performance_summary[component] = component_summary
        
        return {
            'time_window_hours': time_window_hours,
            'metrics_analyzed': len(recent_metrics),
            'components_covered': len(component_summaries),
            'performance_summary': performance_summary,
            'collection_timestamp': time.time()
        }
    
    def get_performance_trends(self, component_name: str = None, metric_name: str = None) -> Dict[str, Any]:
        """Get performance trends for specified component/metric"""
        
        if component_name and metric_name:
            # Specific metric trend
            trend_key = f"{component_name}_{metric_name}"
            trend_data = list(self.performance_trends.get(trend_key, []))
            
            if not trend_data:
                return {"message": f"No trend data for {trend_key}"}
            
            # Calculate trend
            if len(trend_data) >= 2:
                recent_avg = statistics.mean(trend_data[-10:])  # Last 10 points
                older_avg = statistics.mean(trend_data[-20:-10]) if len(trend_data) >= 20 else statistics.mean(trend_data[:-10])
                
                trend_direction = "improving" if recent_avg > older_avg else "declining" if recent_avg < older_avg else "stable"
            else:
                trend_direction = "insufficient_data"
            
            return {
                'component': component_name,
                'metric': metric_name,
                'trend_direction': trend_direction,
                'data_points': len(trend_data),
                'latest_value': trend_data[-1] if trend_data else 0.0,
                'average_value': statistics.mean(trend_data) if trend_data else 0.0,
                'trend_data': trend_data[-50:]  # Last 50 points
            }
        
        # All trends summary
        trends_summary = {}
        
        for trend_key, trend_data in self.performance_trends.items():
            if trend_data and len(trend_data) >= 5:
                component, metric = trend_key.split('_', 1)
                
                # Calculate simple trend
                recent_values = list(trend_data)[-10:]
                trend_slope = (recent_values[-1] - recent_values[0]) / len(recent_values) if len(recent_values) > 1 else 0.0
                
                trends_summary[trend_key] = {
                    'component': component,
                    'metric': metric,
                    'trend_slope': trend_slope,
                    'latest_value': recent_values[-1],
                    'data_points': len(trend_data)
                }
        
        return {
            'trends_available': len(trends_summary),
            'trends_summary': trends_summary
        }
    
    def calculate_performance_score(self, component_name: str = None) -> Dict[str, float]:
        """Calculate overall performance score"""
        
        # Define metric weights and target values
        metric_weights = {
            'reliability_score': 0.3,
            'average_response_time': 0.2,  # Lower is better
            'integration_efficiency': 0.2,
            'system_health_score': 0.15,
            'accuracy': 0.15
        }
        
        target_values = {
            'reliability_score': 0.95,
            'average_response_time': 2.0,  # 2 seconds max
            'integration_efficiency': 0.9,
            'system_health_score': 0.9,
            'accuracy': 0.85
        }
        
        if component_name:
            # Component-specific score
            component_metrics = self.component_metrics.get(component_name, [])
            recent_metrics = [m for m in component_metrics if time.time() - m.timestamp < 3600]  # Last hour
            
            if not recent_metrics:
                return {component_name: 0.0}
            
            # Calculate weighted score
            score_components = {}
            total_weight = 0.0
            
            for metric in recent_metrics:
                metric_name = metric.metric_name
                if metric_name in metric_weights:
                    weight = metric_weights[metric_name]
                    target = target_values[metric_name]
                    
                    if 'response_time' in metric_name:
                        # Lower is better for response time
                        normalized_score = max(0.0, min(1.0, target / max(metric.value, 0.1)))
                    else:
                        # Higher is better for other metrics
                        normalized_score = min(1.0, metric.value / target)
                    
                    score_components[metric_name] = normalized_score * weight
                    total_weight += weight
            
            overall_score = sum(score_components.values()) / total_weight if total_weight > 0 else 0.0
            
            return {
                component_name: overall_score,
                'score_breakdown': score_components,
                'total_weight_used': total_weight
            }
        
        # Overall system score
        component_scores = {}
        
        for comp_name in set(m.component_name for m in self.metrics_buffer):
            comp_score = self.calculate_performance_score(comp_name)
            if comp_name in comp_score:
                component_scores[comp_name] = comp_score[comp_name]
        
        overall_score = statistics.mean(component_scores.values()) if component_scores else 0.0
        
        return {
            'overall_system_score': overall_score,
            'component_scores': component_scores,
            'components_evaluated': len(component_scores)
        }
    
    def _store_metric(self, metric: PerformanceMetric):
        """Store metric in buffers and update trends"""
        
        # Add to main buffer
        self.metrics_buffer.append(metric)
        
        # Add to component-specific storage
        self.component_metrics[metric.component_name].append(metric)
        
        # Keep component metrics within limits
        if len(self.component_metrics[metric.component_name]) > 1000:
            self.component_metrics[metric.component_name] = self.component_metrics[metric.component_name][-1000:]
        
        # Update trends
        trend_key = f"{metric.component_name}_{metric.metric_name}"
        self.performance_trends[trend_key].append(metric.value)
        
        # Clean old metrics
        self._clean_old_metrics()
    
    def _clean_old_metrics(self):
        """Clean metrics older than retention period"""
        
        cutoff_time = time.time() - (self.retention_hours * 3600)
        
        # Clean main buffer (handled by deque maxlen)
        
        # Clean component metrics
        for component_name in list(self.component_metrics.keys()):
            self.component_metrics[component_name] = [
                m for m in self.component_metrics[component_name]
                if m.timestamp >= cutoff_time
            ]
            
            # Remove empty component entries
            if not self.component_metrics[component_name]:
                del self.component_metrics[component_name]
    
    async def _continuous_metrics_collection(self):
        """Background continuous metrics collection"""
        
        while True:
            try:
                # Collect integration metrics
                await self.collect_integration_metrics()
                await asyncio.sleep(self.collection_intervals['integration_metrics'])
                
                # Collect Android metrics
                await self.collect_android_metrics()
                await asyncio.sleep(self.collection_intervals['android_metrics'])
                
                # Collect prediction metrics
                await self.collect_prediction_metrics()
                await asyncio.sleep(self.collection_intervals['system_metrics'])
                
                # Collect pattern metrics
                await self.collect_pattern_metrics()
                await asyncio.sleep(self.collection_intervals['system_metrics'])
                
            except Exception as e:
                logger.error(f"Continuous metrics collection error: {e}")
                await asyncio.sleep(60.0)  # Back off on error
    
    def get_metrics_analytics(self) -> Dict[str, Any]:
        """Get comprehensive metrics analytics"""
        
        return {
            'metrics_collected': len(self.metrics_buffer),
            'components_monitored': len(self.component_metrics),
            'trends_tracked': len(self.performance_trends),
            'collection_intervals': self.collection_intervals,
            'retention_hours': self.retention_hours,
            'latest_collection_time': max((m.timestamp for m in self.metrics_buffer), default=0.0),
            'metrics_types_collected': len(set(m.metric_type for m in self.metrics_buffer)),
            'performance_baselines': len(self.performance_baselines)
        }