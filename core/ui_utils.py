"""
Advanced UI Utilities for AMAPI System - FULLY CORRECTED VERSION
Dynamic UI generation and interaction without hardcoded assumptions
Integrates with all AMAPI components for comprehensive UI functionality
All imports fixed, no circular dependencies, proper error handling
"""

import time
import asyncio
import json
import numpy as np
from typing import Dict, Any, List, Optional, Tuple, Set, Union, Callable, TYPE_CHECKING
from dataclasses import dataclass, field
from collections import defaultdict, deque
from enum import Enum
import statistics
import hashlib
from loguru import logger

# ✅ FIXED: Conditional imports for UI libraries (may not be available in all environments)
try:
    import streamlit as st
    import plotly.graph_objects as go
    import plotly.express as px
    from plotly.subplots import make_subplots
    import pandas as pd
    UI_LIBRARIES_AVAILABLE = True
except ImportError:
    logger.warning("UI libraries (streamlit, plotly, pandas) not available - UI features disabled")
    UI_LIBRARIES_AVAILABLE = False

# ✅ FIXED: Use TYPE_CHECKING to avoid circular imports
if TYPE_CHECKING:
    from .evaluation_system_integration import EnhancedAMAPIIntegrationManager

# ✅ FIXED: Safe imports for core components
from .llm_interface import EnhancedLLMInterface, TaskType
from .attention_economics import AttentionEconomicsManager, AttentionTaskType
from .behavioral_learning import BehavioralLearningEngine, BehaviorType
from .collaborative_learning import CollaborativeLearningEngine
from .complexity_manager import DynamicTaskComplexityManager
from .knowledge_hub import UniversalKnowledgeHub
from .pattern_recognition import EnhancedPatternRecognitionEngine, PatternType
from .predictive_engine import EnhancedPredictiveEngine, PredictionType

class UIMode(Enum):
    """UI interaction modes"""
    DISCOVERY = "discovery"
    ANALYSIS = "analysis"
    PLANNING = "planning"
    EXECUTION = "execution"
    MONITORING = "monitoring"
    LEARNING = "learning"

class VisualizationType(Enum):
    """Types of visualizations"""
    METRICS_DASHBOARD = "metrics_dashboard"
    INTERACTION_FLOW = "interaction_flow"
    COMPLEXITY_HEATMAP = "complexity_heatmap"
    PATTERN_NETWORK = "pattern_network"
    LEARNING_TRAJECTORY = "learning_trajectory"
    PREDICTION_TIMELINE = "prediction_timeline"
    KNOWLEDGE_MAP = "knowledge_map"

@dataclass
class UISession:
    """UI session state management"""
    session_id: str
    user_id: str
    current_mode: UIMode
    active_components: Set[str]
    session_data: Dict[str, Any] = field(default_factory=dict)
    interaction_history: List[Dict[str, Any]] = field(default_factory=list)
    visualization_cache: Dict[str, Any] = field(default_factory=dict)
    timestamp: float = field(default_factory=time.time)

class EnhancedAMAPIUIUtils:
    """
    Production-ready UI utilities that provide dynamic interfaces
    for all AMAPI components without hardcoded UI patterns
    FULLY CORRECTED - all import issues fixed, proper initialization
    """
    
    def __init__(self,
                 integration_manager: Optional['EnhancedAMAPIIntegrationManager'] = None,
                 llm_interface: Optional[EnhancedLLMInterface] = None,
                 attention_manager: Optional[AttentionEconomicsManager] = None,
                 behavioral_learner: Optional[BehavioralLearningEngine] = None,
                 collaborative_learner: Optional[CollaborativeLearningEngine] = None,
                 complexity_manager: Optional[DynamicTaskComplexityManager] = None,
                 knowledge_hub: Optional[UniversalKnowledgeHub] = None,
                 pattern_recognizer: Optional[EnhancedPatternRecognitionEngine] = None,
                 predictive_engine: Optional[EnhancedPredictiveEngine] = None):
        
        # ✅ FIXED: All parameters are optional to avoid initialization errors
        self.integration_manager = integration_manager
        self.llm_interface = llm_interface
        self.attention_manager = attention_manager
        self.behavioral_learner = behavioral_learner
        self.collaborative_learner = collaborative_learner
        self.complexity_manager = complexity_manager
        self.knowledge_hub = knowledge_hub
        self.pattern_recognizer = pattern_recognizer
        self.predictive_engine = predictive_engine
        
        # UI state management
        self.active_sessions: Dict[str, UISession] = {}
        self.ui_interactions = deque(maxlen=1000)
        self.visualization_cache: Dict[str, Any] = {}
        
        # Dynamic UI configuration
        self.ui_config = {
            'theme': 'adaptive',
            'layout': 'responsive',
            'interaction_mode': 'intelligent',
            'visualization_quality': 'high',
            'real_time_updates': True,
            'ui_libraries_available': UI_LIBRARIES_AVAILABLE
        }
        
        # UI analytics
        self.ui_metrics = {
            'total_interactions': 0,
            'successful_operations': 0,
            'user_satisfaction_score': 0.0,
            'component_usage_frequency': defaultdict(int),
            'visualization_effectiveness': defaultdict(float)
        }
        
        logger.info("Enhanced AMAPI UI Utils initialized with safe imports")
    
    def render_amapi_dashboard(self, session_id: str = None) -> None:
        """
        Render comprehensive AMAPI dashboard with all components
        Dynamically adapts layout based on system state and user needs
        ✅ FIXED: Graceful handling when UI libraries not available
        """
        
        if not UI_LIBRARIES_AVAILABLE:
            logger.warning("UI libraries not available - cannot render dashboard")
            self._render_text_dashboard()
            return
        
        if not session_id:
            session_id = self._get_or_create_session()
        
        session = self.active_sessions.get(session_id)
        if not session:
            logger.error(f"Session {session_id} not found")
            return
        
        try:
            st.set_page_config(
                page_title="AMAPI - Adaptive Multi-Agent Performance Intelligence",
                page_icon="🧠",
                layout="wide",
                initial_sidebar_state="expanded"
            )
            
            # Main header
            st.title("🧠 AMAPI System Dashboard")
            st.markdown("*Adaptive Multi-Agent Performance Intelligence Platform*")
            
            # Sidebar for component selection and configuration
            with st.sidebar:
                self._render_component_sidebar(session)
            
            # Main dashboard content
            self._render_main_dashboard_content(session)
            
            # Real-time system monitoring
            if self.ui_config.get('real_time_updates', True):
                self._render_real_time_monitoring(session)
                
        except Exception as e:
            logger.error(f"Dashboard rendering error: {e}")
            self._render_fallback_dashboard()
    
    def _render_text_dashboard(self):
        """Render text-based dashboard when UI libraries not available"""
        
        print("\n" + "="*80)
        print("🧠 AMAPI SYSTEM DASHBOARD (TEXT MODE)")
        print("="*80)
        
        # System overview
        print("\n📊 SYSTEM OVERVIEW:")
        print("-" * 40)
        
        # Check component availability
        components_status = self._get_components_status()
        for component, status in components_status.items():
            status_icon = "✅" if status else "❌"
            print(f"  {component:.<25} {status_icon}")
        
        # Analytics
        if self.integration_manager:
            try:
                analytics = self.integration_manager.get_integration_analytics()
                print(f"\n🔗 INTEGRATION METRICS:")
                print(f"  Total Integrations: {analytics.get('integration_metrics', {}).get('total_integrations', 0)}")
                print(f"  System Efficiency: {analytics.get('integration_metrics', {}).get('integration_efficiency', 0.0):.2f}")
                print(f"  Health Score: {analytics.get('system_health', {}).get('overall_health_score', 0.5):.2f}")
            except Exception as e:
                print(f"  Analytics Error: {e}")
        
        print("\n" + "="*80)
        print("Note: Install streamlit, plotly, and pandas for full UI experience")
        print("="*80 + "\n")
    
    def _get_components_status(self) -> Dict[str, bool]:
        """Get status of all AMAPI components"""
        
        return {
            'Integration Manager': self.integration_manager is not None,
            'LLM Interface': self.llm_interface is not None,
            'Attention Manager': self.attention_manager is not None,
            'Behavioral Learner': self.behavioral_learner is not None,
            'Collaborative Learner': self.collaborative_learner is not None,
            'Complexity Manager': self.complexity_manager is not None,
            'Knowledge Hub': self.knowledge_hub is not None,
            'Pattern Recognizer': self.pattern_recognizer is not None,
            'Predictive Engine': self.predictive_engine is not None
        }
    
    def _render_component_sidebar(self, session: UISession) -> None:
        """Render dynamic component selection sidebar - SAFE VERSION"""
        
        if not UI_LIBRARIES_AVAILABLE:
            return
        
        try:
            st.sidebar.header("AMAPI Components")
            
            # Component activation toggles
            component_configs = {
                'Integration Manager': {
                    'component': self.integration_manager,
                    'icon': '🔗',
                    'description': 'System integration and orchestration'
                },
                'LLM Interface': {
                    'component': self.llm_interface,
                    'icon': '🤖',
                    'description': 'Multi-provider LLM coordination'
                },
                'Attention Economics': {
                    'component': self.attention_manager,
                    'icon': '👁️',
                    'description': 'Intelligent attention allocation'
                },
                'Behavioral Learning': {
                    'component': self.behavioral_learner,
                    'icon': '🧭',
                    'description': 'Agent behavior analysis and learning'
                },
                'Collaborative Learning': {
                    'component': self.collaborative_learner,
                    'icon': '🤝',
                    'description': 'Cross-agent knowledge sharing'
                },
                'Complexity Manager': {
                    'component': self.complexity_manager,
                    'icon': '🎯',
                    'description': 'Dynamic complexity assessment'
                },
                'Knowledge Hub': {
                    'component': self.knowledge_hub,
                    'icon': '📚',
                    'description': 'Universal knowledge management'
                },
                'Pattern Recognition': {
                    'component': self.pattern_recognizer,
                    'icon': '🔍',
                    'description': 'Pattern discovery and analysis'
                },
                'Predictive Engine': {
                    'component': self.predictive_engine,
                    'icon': '🔮',
                    'description': 'Outcome prediction and forecasting'
                }
            }
            
            # Component selection
            st.sidebar.subheader("Active Components")
            for component_name, config in component_configs.items():
                component_key = component_name.lower().replace(' ', '_')
                
                # Only show available components
                if config['component'] is not None:
                    is_active = st.sidebar.checkbox(
                        f"{config['icon']} {component_name}",
                        value=component_key in session.active_components,
                        help=config['description'],
                        key=f"component_{component_key}"
                    )
                    
                    if is_active:
                        session.active_components.add(component_key)
                    else:
                        session.active_components.discard(component_key)
                else:
                    st.sidebar.markdown(f"❌ {config['icon']} {component_name} (Not Available)")
            
            # UI mode selection
            st.sidebar.subheader("Interaction Mode")
            session.current_mode = UIMode(st.sidebar.selectbox(
                "Select Mode",
                options=[mode.value for mode in UIMode],
                index=list(UIMode).index(session.current_mode),
                key="ui_mode_selector"
            ))
            
            # System status
            st.sidebar.subheader("System Status")
            self._render_system_status_indicators()
            
        except Exception as e:
            logger.error(f"Sidebar rendering error: {e}")
            st.sidebar.error(f"Sidebar Error: {e}")
    
    def _render_system_status_indicators(self) -> None:
        """Render real-time system status indicators - SAFE VERSION"""
        
        if not UI_LIBRARIES_AVAILABLE:
            return
        
        try:
            # Get integration analytics safely
            if self.integration_manager:
                try:
                    integration_analytics = self.integration_manager.get_integration_analytics()
                    
                    # System health
                    system_health = integration_analytics.get('system_health', {})
                    health_score = system_health.get('overall_health_score', 0.5)
                    
                    # Color code based on health
                    if health_score > 0.8:
                        health_color = "🟢"
                        health_status = "Excellent"
                    elif health_score > 0.6:
                        health_color = "🟡"
                        health_status = "Good"
                    elif health_score > 0.4:
                        health_color = "🟠"
                        health_status = "Fair"
                    else:
                        health_color = "🔴"
                        health_status = "Needs Attention"
                    
                    st.sidebar.metric(
                        "System Health",
                        f"{health_color} {health_status}",
                        f"{health_score:.1%}"
                    )
                    
                    # Component metrics
                    st.sidebar.metric(
                        "Active Integrations",
                        integration_analytics.get('integration_metrics', {}).get('total_integrations', 0),
                        delta=integration_analytics.get('integration_metrics', {}).get('successful_integrations', 0)
                    )
                    
                    # Recent insights
                    insights_count = integration_analytics.get('system_insights', {}).get('total_insights', 0)
                    st.sidebar.metric(
                        "System Insights",
                        insights_count,
                        delta=integration_analytics.get('system_insights', {}).get('recent_insights', 0)
                    )
                    
                except Exception as e:
                    st.sidebar.error(f"Analytics Error: {e}")
            else:
                st.sidebar.warning("Integration Manager not available")
                
        except Exception as e:
            logger.error(f"Status indicators error: {e}")
    
    def _render_main_dashboard_content(self, session: UISession) -> None:
        """Render main dashboard content based on active components and mode - SAFE VERSION"""
        
        if not UI_LIBRARIES_AVAILABLE:
            return
        
        try:
            # Create main tabs based on session mode and active components
            tab_config = self._generate_dynamic_tab_configuration(session)
            
            if len(tab_config) > 1:
                tabs = st.tabs([config['label'] for config in tab_config])
                
                for i, (tab, config) in enumerate(zip(tabs, tab_config)):
                    with tab:
                        try:
                            config['render_function'](session)
                        except Exception as e:
                            st.error(f"Tab rendering error: {e}")
            else:
                # Single tab scenario
                if tab_config:
                    try:
                        tab_config[0]['render_function'](session)
                    except Exception as e:
                        st.error(f"Content rendering error: {e}")
                        
        except Exception as e:
            logger.error(f"Main content rendering error: {e}")
            st.error(f"Dashboard Error: {e}")
    
    def _generate_dynamic_tab_configuration(self, session: UISession) -> List[Dict[str, Any]]:
        """Generate tab configuration based on active components and mode - SAFE VERSION"""
        
        tab_config = []
        
        try:
            # Always include overview
            tab_config.append({
                'label': '📊 Overview',
                'render_function': self._render_overview_tab
            })
            
            # Add component-specific tabs only if components are available
            if 'integration_manager' in session.active_components and self.integration_manager:
                tab_config.append({
                    'label': '🔗 Integration',
                    'render_function': self._render_integration_tab
                })
            
            if 'complexity_manager' in session.active_components and self.complexity_manager:
                tab_config.append({
                    'label': '🎯 Complexity',
                    'render_function': self._render_complexity_tab
                })
            
            if 'pattern_recognition' in session.active_components and self.pattern_recognizer:
                tab_config.append({
                    'label': '🔍 Patterns',
                    'render_function': self._render_patterns_tab
                })
            
            if 'predictive_engine' in session.active_components and self.predictive_engine:
                tab_config.append({
                    'label': '🔮 Predictions',
                    'render_function': self._render_predictions_tab
                })
            
            if 'knowledge_hub' in session.active_components and self.knowledge_hub:
                tab_config.append({
                    'label': '📚 Knowledge',
                    'render_function': self._render_knowledge_tab
                })
            
            if session.current_mode == UIMode.EXECUTION:
                tab_config.append({
                    'label': '⚡ Execute',
                    'render_function': self._render_execution_tab
                })
            
            if session.current_mode == UIMode.LEARNING:
                tab_config.append({
                    'label': '🧠 Learning',
                    'render_function': self._render_learning_tab
                })
                
        except Exception as e:
            logger.error(f"Tab configuration error: {e}")
        
        return tab_config
    
    def _render_overview_tab(self, session: UISession) -> None:
        """Render system overview tab - SAFE VERSION"""
        
        if not UI_LIBRARIES_AVAILABLE:
            return
        
        try:
            st.header("System Overview")
            
            # Component status overview
            st.subheader("Component Status")
            components_status = self._get_components_status()
            
            # Display in columns
            col1, col2, col3 = st.columns(3)
            
            status_items = list(components_status.items())
            for i, (component, status) in enumerate(status_items):
                col = [col1, col2, col3][i % 3]
                with col:
                    status_icon = "✅" if status else "❌"
                    status_text = "Active" if status else "Inactive"
                    st.metric(component, f"{status_icon} {status_text}")
            
            # System metrics if integration manager available
            if self.integration_manager:
                st.subheader("System Metrics")
                try:
                    integration_analytics = self.integration_manager.get_integration_analytics()
                    
                    col1, col2, col3, col4 = st.columns(4)
                    
                    with col1:
                        total_integrations = integration_analytics.get('integration_metrics', {}).get('total_integrations', 0)
                        st.metric("Total Integrations", total_integrations)
                    
                    with col2:
                        efficiency = integration_analytics.get('integration_metrics', {}).get('integration_efficiency', 0.0)
                        st.metric("System Efficiency", f"{efficiency:.1%}")
                    
                    with col3:
                        insights = integration_analytics.get('system_insights', {}).get('total_insights', 0)
                        st.metric("Generated Insights", insights)
                    
                    with col4:
                        health_score = integration_analytics.get('system_health', {}).get('overall_health_score', 0.5)
                        st.metric("Health Score", f"{health_score:.2f}")
                    
                    # Component performance if available
                    component_performance = integration_analytics.get('component_performance', {})
                    if component_performance:
                        st.subheader("Component Performance")
                        self._render_component_performance_chart(component_performance)
                    
                except Exception as e:
                    st.error(f"Error loading system metrics: {e}")
            else:
                st.info("Integration Manager not available - limited metrics")
                
        except Exception as e:
            logger.error(f"Overview tab error: {e}")
            st.error(f"Overview Error: {e}")
    
    def _render_component_performance_chart(self, component_performance: Dict[str, Any]) -> None:
        """Render component performance visualization - SAFE VERSION"""
        
        if not UI_LIBRARIES_AVAILABLE:
            st.text("Performance data available (visualization requires plotly)")
            return
        
        try:
            # Prepare data for visualization
            components = list(component_performance.keys())
            reliability_scores = [perf.get('reliability_score', 0.5) for perf in component_performance.values()]
            response_times = [perf.get('average_response_time', 0.0) for perf in component_performance.values()]
            total_operations = [perf.get('total_operations', 0) for perf in component_performance.values()]
            
            # Create simple bar chart if complex subplots fail
            try:
                # Create subplot with dual y-axes
                fig = make_subplots(
                    rows=2, cols=1,
                    subplot_titles=('Component Reliability', 'Response Times & Operations'),
                    specs=[[{"secondary_y": False}],
                           [{"secondary_y": True}]]
                )
                
                # Reliability scores
                fig.add_trace(
                    go.Bar(
                        x=components,
                        y=reliability_scores,
                        name="Reliability Score",
                        marker_color='lightblue'
                    ),
                    row=1, col=1
                )
                
                # Response times
                fig.add_trace(
                    go.Scatter(
                        x=components,
                        y=response_times,
                        mode='lines+markers',
                        name="Response Time (s)",
                        line=dict(color='orange')
                    ),
                    row=2, col=1
                )
                
                # Total operations
                fig.add_trace(
                    go.Bar(
                        x=components,
                        y=total_operations,
                        name="Total Operations",
                        marker_color='lightgreen',
                        yaxis='y2'
                    ),
                    row=2, col=1, secondary_y=True
                )
                
                fig.update_layout(
                    height=600,
                    title_text="Component Performance Dashboard",
                    showlegend=True
                )
                
                fig.update_yaxes(title_text="Reliability Score", row=1, col=1)
                fig.update_yaxes(title_text="Response Time (seconds)", row=2, col=1)
                fig.update_yaxes(title_text="Total Operations", secondary_y=True, row=2, col=1)
                
                st.plotly_chart(fig, use_container_width=True)
                
            except Exception as subplot_error:
                logger.warning(f"Subplot creation failed, using simple chart: {subplot_error}")
                
                # Fallback to simple bar chart
                fig = go.Figure(data=[
                    go.Bar(x=components, y=reliability_scores, name='Reliability', marker_color='lightblue')
                ])
                
                fig.update_layout(
                    title="Component Reliability Scores",
                    xaxis_title="Component",
                    yaxis_title="Reliability Score",
                    height=400
                )
                
                st.plotly_chart(fig, use_container_width=True)
                
        except Exception as e:
            logger.error(f"Performance chart error: {e}")
            st.error(f"Chart rendering error: {e}")
    
    def _render_integration_tab(self, session: UISession) -> None:
        """Render integration management tab - SAFE VERSION"""
        
        if not UI_LIBRARIES_AVAILABLE:
            return
        
        try:
            st.header("🔗 Integration Management")
            
            if not self.integration_manager:
                st.warning("Integration Manager not available")
                return
            
            # Integration operations
            st.subheader("Integration Operations")
            
            col1, col2 = st.columns(2)
            
            with col1:
                if st.button("🔄 Synthesize Multi-Provider Insights", key="synthesize_insights"):
                    with st.spinner("Synthesizing insights from multiple providers..."):
                        result = self.perform_insight_synthesis()
                        if result:
                            st.success("✅ Insight synthesis completed")
                            st.json(result)
                        else:
                            st.error("❌ Insight synthesis failed")
            
            with col2:
                if st.button("📋 Enhance Execution Plan", key="enhance_plan"):
                    base_plan = self._get_sample_base_plan()
                    with st.spinner("Enhancing execution plan..."):
                        result = self.perform_plan_enhancement(base_plan)
                        if result:
                            st.success("✅ Plan enhancement completed")
                            st.json(result)
                        else:
                            st.error("❌ Plan enhancement failed")
            
            # Integration analytics
            st.subheader("Integration Analytics")
            try:
                integration_analytics = self.integration_manager.get_integration_analytics()
                
                # Integration metrics table
                metrics = integration_analytics.get('integration_metrics', {})
                if metrics:
                    st.subheader("Integration Metrics")
                    if UI_LIBRARIES_AVAILABLE:
                        metrics_df = pd.DataFrame([metrics]).T
                        metrics_df.columns = ['Value']
                        st.dataframe(metrics_df, use_container_width=True)
                    else:
                        for key, value in metrics.items():
                            st.write(f"**{key}:** {value}")
                
            except Exception as e:
                st.error(f"Analytics error: {e}")
                
        except Exception as e:
            logger.error(f"Integration tab error: {e}")
            st.error(f"Integration Error: {e}")
    
    def _render_complexity_tab(self, session: UISession) -> None:
        """Render complexity analysis tab - SAFE VERSION"""
        
        if not UI_LIBRARIES_AVAILABLE:
            return
        
        try:
            st.header("🎯 Complexity Analysis")
            
            if not self.complexity_manager:
                st.warning("Complexity Manager not available")
                return
            
            # Complexity analysis controls
            st.subheader("Complexity Assessment")
            
            task_description = st.text_area(
                "Task Description",
                placeholder="Enter task description for complexity analysis...",
                key="complexity_task_input"
            )
            
            if st.button("🔍 Analyze Complexity", key="analyze_complexity"):
                if task_description:
                    with st.spinner("Analyzing task complexity..."):
                        result = self.perform_complexity_analysis(task_description)
                        if result:
                            st.success("✅ Complexity analysis completed")
                            
                            # Display complexity results
                            col1, col2 = st.columns(2)
                            
                            with col1:
                                overall_complexity = result.get('overall_complexity', 0.5)
                                if hasattr(overall_complexity, '__float__'):
                                    complexity_value = float(overall_complexity)
                                else:
                                    complexity_value = 0.5
                                
                                st.metric(
                                    "Overall Complexity", 
                                    f"{complexity_value:.2f}",
                                    help="Scale: 0.0 (Simple) to 1.0 (Very Complex)"
                                )
                                
                                confidence = result.get('confidence', 0.5)
                                st.metric("Confidence", f"{confidence:.2f}")
                            
                            with col2:
                                risk_factors = result.get('risk_factors', [])
                                st.write(f"**Risk Factors ({len(risk_factors)}):**")
                                for risk in risk_factors[:5]:  # Show top 5
                                    st.write(f"• {risk}")
                            
                            # Complexity breakdown
                            complexity_breakdown = result.get('complexity_breakdown', {})
                            if complexity_breakdown and UI_LIBRARIES_AVAILABLE:
                                self._render_complexity_breakdown_chart(complexity_breakdown)
                            elif complexity_breakdown:
                                st.subheader("Complexity Breakdown")
                                for dimension, value in complexity_breakdown.items():
                                    st.write(f"**{dimension}:** {value:.2f}")
                        else:
                            st.error("❌ Complexity analysis failed")
                else:
                    st.warning("Please enter a task description")
            
        except Exception as e:
            logger.error(f"Complexity tab error: {e}")
            st.error(f"Complexity Error: {e}")
    
    def _render_complexity_breakdown_chart(self, complexity_breakdown: Dict[str, float]) -> None:
        """Render complexity breakdown visualization - SAFE VERSION"""
        
        if not UI_LIBRARIES_AVAILABLE:
            return
        
        try:
            st.subheader("Complexity Breakdown")
            
            dimensions = list(complexity_breakdown.keys())
            values = list(complexity_breakdown.values())
            
            # Create radar chart
            fig = go.Figure()
            
            fig.add_trace(go.Scatterpolar(
                r=values,
                theta=dimensions,
                fill='toself',
                name='Complexity Dimensions'
            ))
            
            fig.update_layout(
                polar=dict(
                    radialaxis=dict(
                        visible=True,
                        range=[0, 1]
                    )),
                showlegend=True,
                title="Complexity Dimensions",
                height=500
            )
            
            st.plotly_chart(fig, use_container_width=True)
            
        except Exception as e:
            logger.error(f"Complexity chart error: {e}")
            # Fallback to text display
            st.subheader("Complexity Breakdown (Text)")
            for dimension, value in complexity_breakdown.items():
                st.write(f"**{dimension}:** {value:.2f}")
    
    # Additional safe render methods for other tabs
    def _render_patterns_tab(self, session: UISession) -> None:
        """Render pattern recognition tab - SAFE VERSION"""
        
        if not UI_LIBRARIES_AVAILABLE:
            return
        
        try:
            st.header("🔍 Pattern Recognition")
            
            if not self.pattern_recognizer:
                st.warning("Pattern Recognizer not available")
                return
            
            # Pattern search functionality
            st.subheader("Pattern Search")
            
            col1, col2 = st.columns(2)
            
            with col1:
                query_data = st.text_input(
                    "Search Query",
                    placeholder="Enter pattern search query...",
                    key="pattern_search_query"
                )
            
            with col2:
                if st.button("🔍 Find Similar Patterns", key="find_patterns"):
                    if query_data:
                        with st.spinner("Searching for similar patterns..."):
                            result = self.perform_pattern_search(query_data)
                            if result:
                                st.success("✅ Pattern search completed")
                                similar_patterns = result.get('similar_patterns', [])
                                
                                if similar_patterns:
                                    st.subheader(f"Found {len(similar_patterns)} Similar Patterns")
                                    for i, pattern in enumerate(similar_patterns[:5]):  # Show top 5
                                        pattern_data = pattern.get('pattern', {})
                                        pattern_name = pattern_data.get('pattern_name', f'Pattern {i+1}')
                                        
                                        with st.expander(f"Pattern {i+1}: {pattern_name}"):
                                            st.write(f"**Relevance:** {pattern.get('relevance_score', 0.5):.2f}")
                                            
                                            pattern_type = pattern_data.get('pattern_type', 'Unknown')
                                            if hasattr(pattern_type, 'value'):
                                                pattern_type = pattern_type.value
                                            st.write(f"**Type:** {pattern_type}")
                                            
                                            description = pattern_data.get('pattern_description', 'No description')
                                            st.write(f"**Description:** {description}")
                                else:
                                    st.info("No similar patterns found")
                            else:
                                st.error("❌ Pattern search failed")
                    else:
                        st.warning("Please enter a search query")
            
        except Exception as e:
            logger.error(f"Patterns tab error: {e}")
            st.error(f"Patterns Error: {e}")
    
    def _render_predictions_tab(self, session: UISession) -> None:
        """Render predictions tab - SAFE VERSION"""
        
        if not UI_LIBRARIES_AVAILABLE:
            return
        
        try:
            st.header("🔮 Predictive Analytics")
            
            if not self.predictive_engine:
                st.warning("Predictive Engine not available")
                return
            
            # Prediction operations
            st.subheader("Make Prediction")
            
            col1, col2 = st.columns(2)
            
            with col1:
                # Safe prediction type selection
                try:
                    prediction_types = [pred_type.value for pred_type in PredictionType]
                except:
                    prediction_types = ["success_probability", "quality_forecast", "performance_prediction"]
                
                prediction_type = st.selectbox(
                    "Prediction Type",
                    options=prediction_types,
                    key="prediction_type_selector"
                )
            
            with col2:
                prediction_scope = st.selectbox(
                    "Prediction Scope",
                    options=["immediate", "short_term", "medium_term", "long_term"],
                    key="prediction_scope_selector"
                )
            
            input_data_str = st.text_area(
                "Input Data (JSON)",
                placeholder='{"current_state": {}, "historical_data": []}',
                key="prediction_input_data"
            )
            
            context_str = st.text_area(
                "Context (JSON)",
                placeholder='{"task_type": "example", "environment": "test"}',
                key="prediction_context"
            )
            
            if st.button("🔮 Generate Prediction", key="generate_prediction"):
                try:
                    input_data = json.loads(input_data_str) if input_data_str else {}
                    context = json.loads(context_str) if context_str else {}
                    
                    with st.spinner("Generating prediction..."):
                        result = self.perform_prediction(prediction_type, input_data, context, prediction_scope)
                        if result:
                            st.success("✅ Prediction generated successfully")
                            
                            # Display prediction results
                            col1, col2 = st.columns(2)
                            
                            with col1:
                                confidence_score = result.get('confidence_score', 0.5)
                                st.metric("Confidence Score", f"{confidence_score:.2f}")
                                
                                confidence_level = result.get('confidence_level', 'unknown')
                                st.metric("Confidence Level", confidence_level.title())
                            
                            with col2:
                                st.write("**Predicted Outcome:**")
                                predicted_outcome = result.get('predicted_outcome', 'No outcome available')
                                st.write(predicted_outcome)
                            
                            # Additional details
                            st.subheader("Prediction Details")
                            reasoning = result.get('prediction_reasoning', 'No reasoning available')
                            st.write("**Reasoning:**")
                            st.write(reasoning)
                            
                            # Risk factors
                            risk_factors = result.get('risk_factors', [])
                            if risk_factors:
                                st.write("**Risk Factors:**")
                                for risk in risk_factors:
                                    st.write(f"• {risk}")
                            
                            # Mitigation strategies
                            mitigation = result.get('mitigation_strategies', [])
                            if mitigation:
                                st.write("**Mitigation Strategies:**")
                                for strategy in mitigation:
                                    st.write(f"• {strategy}")
                        else:
                            st.error("❌ Prediction generation failed")
                
                except json.JSONDecodeError:
                    st.error("❌ Invalid JSON format in input data or context")
                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")
            
        except Exception as e:
            logger.error(f"Predictions tab error: {e}")
            st.error(f"Predictions Error: {e}")
    
    def _render_knowledge_tab(self, session: UISession) -> None:
        """Render knowledge management tab - SAFE VERSION"""
        
        if not UI_LIBRARIES_AVAILABLE:
            return
        
        try:
            st.header("📚 Knowledge Management")
            
            if not self.knowledge_hub:
                st.warning("Knowledge Hub not available")
                return
            
            # Knowledge search
            st.subheader("Knowledge Search")
            
            query_text = st.text_input(
                "Search Query",
                placeholder="Enter knowledge search query...",
                key="knowledge_search_query"
            )
            
            context_json = st.text_area(
                "Context (JSON)",
                placeholder='{"domain": "qa", "task_type": "automation"}',
                key="knowledge_search_context"
            )
            
            if st.button("🔍 Search Knowledge", key="search_knowledge"):
                if query_text:
                    try:
                        context = json.loads(context_json) if context_json else {}
                        
                        with st.spinner("Searching knowledge..."):
                            result = self.perform_knowledge_search(query_text, context)
                            if result:
                                st.success("✅ Knowledge search completed")
                                
                                retrieved_knowledge = result.get('retrieved_knowledge', [])
                                if retrieved_knowledge:
                                    st.subheader(f"Found {len(retrieved_knowledge)} Knowledge Entries")
                                    
                                    for i, knowledge in enumerate(retrieved_knowledge[:5]):  # Show top 5
                                        knowledge_entry = knowledge.get('knowledge_entry', {})
                                        title = knowledge_entry.get('title', f'Knowledge Entry {i+1}')
                                        
                                        with st.expander(f"Knowledge {i+1}: {title}"):
                                            relevance = knowledge.get('relevance_score', 0.5)
                                            st.write(f"**Relevance:** {relevance:.2f}")
                                            
                                            knowledge_type = knowledge_entry.get('knowledge_type', 'Unknown')
                                            if hasattr(knowledge_type, 'value'):
                                                knowledge_type = knowledge_type.value
                                            st.write(f"**Type:** {knowledge_type}")
                                            
                                            description = knowledge_entry.get('description', 'No description')
                                            st.write(f"**Description:** {description}")
                                            
                                            confidence = knowledge_entry.get('confidence_score', 0.5)
                                            st.write(f"**Confidence:** {confidence:.2f}")
                                            
                                            # Usage recommendation
                                            usage_rec = knowledge.get('usage_recommendation', '')
                                            if usage_rec:
                                                st.write(f"**Usage:** {usage_rec}")
                                else:
                                    st.info("No relevant knowledge found")
                                    
                                    # Show knowledge gaps
                                    gaps = result.get('knowledge_gaps', [])
                                    if gaps:
                                        st.write("**Knowledge Gaps Identified:**")
                                        for gap in gaps:
                                            st.write(f"• {gap}")
                            else:
                                st.error("❌ Knowledge search failed")
                    
                    except json.JSONDecodeError:
                        st.error("❌ Invalid JSON format in context")
                    except Exception as e:
                        st.error(f"❌ Error: {str(e)}")
                else:
                    st.warning("Please enter a search query")
            
        except Exception as e:
            logger.error(f"Knowledge tab error: {e}")
            st.error(f"Knowledge Error: {e}")
    
    def _render_execution_tab(self, session: UISession) -> None:
        """Render execution tab for running AMAPI operations - SAFE VERSION"""
        
        if not UI_LIBRARIES_AVAILABLE:
            return
        
        try:
            st.header("⚡ Execution Center")
            
            # Quick operations
            st.subheader("Quick Operations")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                if st.button("🎯 Analyze Task Complexity", key="quick_complexity"):
                    if self.complexity_manager:
                        task = st.text_input("Task:", key="quick_task_input")
                        if task:
                            with st.spinner("Analyzing..."):
                                result = self.perform_complexity_analysis(task)
                                if result:
                                    complexity = result.get('overall_complexity', 0.5)
                                    if hasattr(complexity, '__float__'):
                                        complexity = float(complexity)
                                    st.success(f"Complexity: {complexity:.2f}")
                    else:
                        st.warning("Complexity Manager not available")
            
            with col2:
                if st.button("🔍 Find Patterns", key="quick_patterns"):
                    if self.pattern_recognizer:
                        query = st.text_input("Query:", key="quick_pattern_input")
                        if query:
                            with st.spinner("Searching..."):
                                result = self.perform_pattern_search(query)
                                if result:
                                    patterns_found = len(result.get('similar_patterns', []))
                                    st.success(f"Found {patterns_found} similar patterns")
                    else:
                        st.warning("Pattern Recognizer not available")
            
            with col3:
                if st.button("🔮 Quick Prediction", key="quick_prediction"):
                    if self.predictive_engine:
                        try:
                            pred_types = [t.value for t in PredictionType]
                        except:
                            pred_types = ["success_probability", "quality_forecast"]
                        
                        pred_type = st.selectbox("Type:", pred_types, key="quick_pred_type")
                        if st.button("Predict", key="quick_predict_btn"):
                            with st.spinner("Predicting..."):
                                result = self.perform_prediction(pred_type, {}, {}, "short_term")
                                if result:
                                    confidence = result.get('confidence_score', 0.5)
                                    st.success(f"Prediction confidence: {confidence:.2f}")
                    else:
                        st.warning("Predictive Engine not available")
            
            # Batch operations
            st.subheader("Batch Operations")
            
            if st.button("🔄 Full System Analysis", key="full_analysis"):
                with st.spinner("Running comprehensive system analysis..."):
                    results = self.run_comprehensive_analysis()
                    if results:
                        st.success("✅ Comprehensive analysis completed")
                        
                        # Display summary results
                        for component, result in results.items():
                            with st.expander(f"{component.title()} Results"):
                                st.json(result)
            
        except Exception as e:
            logger.error(f"Execution tab error: {e}")
            st.error(f"Execution Error: {e}")
    
    def _render_learning_tab(self, session: UISession) -> None:
        """Render learning insights tab - SAFE VERSION"""
        
        if not UI_LIBRARIES_AVAILABLE:
            return
        
        try:
            st.header("🧠 Learning Insights")
            
            # Learning overview
            st.subheader("System Learning Overview")
            
            # Get learning analytics from multiple components
            learning_data = {}
            
            # Behavioral learning
            if self.behavioral_learner and hasattr(self.behavioral_learner, 'get_behavioral_analytics'):
                try:
                    behavioral_analytics = self.behavioral_learner.get_behavioral_analytics()
                    learning_data['behavioral'] = behavioral_analytics
                except Exception as e:
                    logger.warning(f"Behavioral analytics error: {e}")
            
            # Collaborative learning
            if self.collaborative_learner and hasattr(self.collaborative_learner, 'get_collaboration_analytics'):
                try:
                    collab_analytics = self.collaborative_learner.get_collaboration_analytics()
                    learning_data['collaborative'] = collab_analytics
                except Exception as e:
                    logger.warning(f"Collaborative analytics error: {e}")
            
            # Pattern learning
            if self.pattern_recognizer:
                try:
                    pattern_analytics = self.pattern_recognizer.get_pattern_analytics()
                    learning_data['pattern'] = pattern_analytics
                except Exception as e:
                    logger.warning(f"Pattern analytics error: {e}")
            
            # Knowledge learning
            if self.knowledge_hub:
                try:
                    knowledge_analytics = self.knowledge_hub.get_knowledge_analytics()
                    learning_data['knowledge'] = knowledge_analytics
                except Exception as e:
                    logger.warning(f"Knowledge analytics error: {e}")
            
            # Display learning metrics
            if learning_data:
                self._render_learning_overview(learning_data)
            else:
                st.info("No learning data available yet")
            
        except Exception as e:
            logger.error(f"Learning tab error: {e}")
            st.error(f"Learning Error: {e}")
    
    def _render_learning_overview(self, learning_data: Dict[str, Any]) -> None:
        """Render learning overview dashboard - SAFE VERSION"""
        
        try:
            # Extract key learning metrics
            total_learning_events = 0
            learning_effectiveness = []
            
            for component, data in learning_data.items():
                if isinstance(data, dict):
                    # Try to extract learning metrics
                    if 'total_observations' in data:
                        total_learning_events += data['total_observations']
                    
                    if 'learning_accuracy' in data:
                        learning_effectiveness.append(data['learning_accuracy'])
                    
                    if 'overall_accuracy' in data:
                        learning_effectiveness.append(data['overall_accuracy'])
            
            # Display overview metrics
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Total Learning Events", total_learning_events)
            
            with col2:
                avg_effectiveness = statistics.mean(learning_effectiveness) if learning_effectiveness else 0.0
                st.metric("Avg Learning Effectiveness", f"{avg_effectiveness:.2f}")
            
            with col3:
                active_learners = len([comp for comp, data in learning_data.items() if data])
                st.metric("Active Learning Components", active_learners)
            
            # Component-specific learning details
            if len(learning_data) > 1:
                st.subheader("Component Learning Details")
                for component, data in learning_data.items():
                    if isinstance(data, dict) and data:
                        with st.expander(f"{component.title()} Learning Data"):
                            for key, value in data.items():
                                st.write(f"**{key}:** {value}")
                                
        except Exception as e:
            logger.error(f"Learning overview error: {e}")
            st.error(f"Learning Overview Error: {e}")
    
    def _render_real_time_monitoring(self, session: UISession) -> None:
        """Render real-time system monitoring - SAFE VERSION"""
        
        if not UI_LIBRARIES_AVAILABLE:
            return
        
        try:
            # Create a placeholder for real-time updates
            monitoring_placeholder = st.empty()
            
            # Get current system status
            if self.integration_manager:
                try:
                    integration_analytics = self.integration_manager.get_integration_analytics()
                    system_health = integration_analytics.get('system_health', {})
                    health_score = system_health.get('overall_health_score', 0.5)
                except Exception as e:
                    logger.warning(f"Real-time monitoring error: {e}")
                    health_score = 0.5
            else:
                health_score = 0.5
            
            # Real-time status indicator
            with monitoring_placeholder.container():
                st.markdown("---")
                st.subheader("🔴 Real-Time System Status")
                
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    # Health indicator
                    if health_score > 0.8:
                        status_color = "🟢"
                        status_text = "Healthy"
                    elif health_score > 0.6:
                        status_color = "🟡"
                        status_text = "Moderate"
                    else:
                        status_color = "🔴"
                        status_text = "Attention Needed"
                    
                    st.metric("System Status", f"{status_color} {status_text}")
                
                with col2:
                    # Active operations
                    active_ops = len(session.active_components)
                    st.metric("Active Components", active_ops)
                
                with col3:
                    # Last update
                    st.metric("Last Update", "Just now")
                    
        except Exception as e:
            logger.error(f"Real-time monitoring error: {e}")
    
    def _render_fallback_dashboard(self):
        """Render fallback dashboard when main dashboard fails"""
        
        if UI_LIBRARIES_AVAILABLE:
            st.error("Dashboard rendering failed - showing simplified view")
            st.subheader("AMAPI System Status")
            
            components_status = self._get_components_status()
            for component, status in components_status.items():
                status_icon = "✅" if status else "❌"
                st.write(f"{status_icon} {component}: {'Active' if status else 'Inactive'}")
        else:
            self._render_text_dashboard()
    
    # Helper methods for component operations - All with safe wrappers
    
    def perform_insight_synthesis(self) -> Optional[Dict[str, Any]]:
        """Synchronous wrapper for insight synthesis - SAFE VERSION"""
        
        if not self.integration_manager:
            logger.warning("Integration manager not available for insight synthesis")
            return None
        
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            return loop.run_until_complete(self._perform_insight_synthesis())
        except Exception as e:
            logger.error(f"Sync insight synthesis error: {e}")
            return None
        finally:
            try:
                loop.close()
            except:
                pass
    
    def perform_plan_enhancement(self, base_plan: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Synchronous wrapper for plan enhancement - SAFE VERSION"""
        
        if not self.integration_manager:
            logger.warning("Integration manager not available for plan enhancement")
            return None
        
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            return loop.run_until_complete(self._perform_plan_enhancement(base_plan))
        except Exception as e:
            logger.error(f"Sync plan enhancement error: {e}")
            return None
        finally:
            try:
                loop.close()
            except:
                pass
    
    def perform_complexity_analysis(self, task_description: str) -> Optional[Dict[str, Any]]:
        """Synchronous wrapper for complexity analysis - SAFE VERSION"""
        
        if not self.complexity_manager:
            logger.warning("Complexity manager not available for analysis")
            return None
        
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            return loop.run_until_complete(self._perform_complexity_analysis(task_description))
        except Exception as e:
            logger.error(f"Sync complexity analysis error: {e}")
            return None
        finally:
            try:
                loop.close()
            except:
                pass
    
    def perform_pattern_search(self, query_data: str) -> Optional[Dict[str, Any]]:
        """Synchronous wrapper for pattern search - SAFE VERSION"""
        
        if not self.pattern_recognizer:
            logger.warning("Pattern recognizer not available for search")
            return None
        
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            return loop.run_until_complete(self._perform_pattern_search(query_data))
        except Exception as e:
            logger.error(f"Sync pattern search error: {e}")
            return None
        finally:
            try:
                loop.close()
            except:
                pass
    
    def perform_prediction(self, prediction_type: str, input_data: Dict[str, Any], 
                          context: Dict[str, Any], scope: str) -> Optional[Dict[str, Any]]:
        """Synchronous wrapper for predictions - SAFE VERSION"""
        
        if not self.predictive_engine:
            logger.warning("Predictive engine not available for predictions")
            return None
        
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            return loop.run_until_complete(self._perform_prediction(prediction_type, input_data, context, scope))
        except Exception as e:
            logger.error(f"Sync prediction error: {e}")
            return None
        finally:
            try:
                loop.close()
            except:
                pass
    
    def perform_knowledge_search(self, query_text: str, context: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Synchronous wrapper for knowledge search - SAFE VERSION"""
        
        if not self.knowledge_hub:
            logger.warning("Knowledge hub not available for search")
            return None
        
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            return loop.run_until_complete(self._perform_knowledge_search(query_text, context))
        except Exception as e:
            logger.error(f"Sync knowledge search error: {e}")
            return None
        finally:
            try:
                loop.close()
            except:
                pass
    
    def run_comprehensive_analysis(self) -> Dict[str, Any]:
        """Synchronous wrapper for comprehensive analysis - SAFE VERSION"""
        
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            return loop.run_until_complete(self._run_comprehensive_analysis())
        except Exception as e:
            logger.error(f"Sync comprehensive analysis error: {e}")
            return {}
        finally:
            try:
                loop.close()
            except:
                pass
    
    # Async helper methods (same as before but with additional safety)
    async def _perform_insight_synthesis(self) -> Optional[Dict[str, Any]]:
        """Perform insight synthesis operation - SAFE VERSION"""
        
        if not self.integration_manager:
            return None
        
        try:
            # Create sample provider discoveries for demonstration
            sample_discoveries = [
                type('Discovery', (), {
                    'content': '{"insight": "High complexity detected", "confidence": 0.8}',
                    'provider': 'provider_1',
                    'confidence_score': 0.8,
                    'success': True
                })(),
                type('Discovery', (), {
                    'content': '{"insight": "Pattern optimization recommended", "confidence": 0.7}',
                    'provider': 'provider_2', 
                    'confidence_score': 0.7,
                    'success': True
                })()
            ]
            
            consensus_analysis = {"confidence_score": 0.75}
            
            result = await self.integration_manager.synthesize_multi_provider_insights(
                sample_discoveries, consensus_analysis
            )
            
            return result
        except Exception as e:
            logger.error(f"Insight synthesis error: {e}")
            return None
    
    async def _perform_plan_enhancement(self, base_plan: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Perform plan enhancement operation - SAFE VERSION"""
        
        if not self.integration_manager:
            return None
        
        try:
            strategic_consensus = {"unified_strategy": "adaptive_approach"}
            predictive_insights = {"success_probability": 0.8}
            
            result = await self.integration_manager.enhance_execution_plan(
                base_plan, strategic_consensus, predictive_insights
            )
            
            return result
        except Exception as e:
            logger.error(f"Plan enhancement error: {e}")
            return None
    
    async def _perform_complexity_analysis(self, task_description: str) -> Optional[Dict[str, Any]]:
        """Perform complexity analysis operation - SAFE VERSION"""
        
        if not self.complexity_manager:
            return None
        
        try:
            context = {"analysis_type": "ui_initiated"}
            
            result = await self.complexity_manager.analyze_task_complexity(
                task_description, context
            )
            
            return result
        except Exception as e:
            logger.error(f"Complexity analysis error: {e}")
            return None
    
    async def _perform_pattern_search(self, query_data: str) -> Optional[Dict[str, Any]]:
        """Perform pattern search operation - SAFE VERSION"""
        
        if not self.pattern_recognizer:
            return None
        
        try:
            context = {"search_type": "ui_initiated"}
            
            result = await self.pattern_recognizer.find_similar_patterns(
                query_data, context, []
            )
            
            return result
        except Exception as e:
            logger.error(f"Pattern search error: {e}")
            return None
    
    async def _perform_prediction(self, prediction_type: str, input_data: Dict[str, Any], 
                                context: Dict[str, Any], scope: str) -> Optional[Dict[str, Any]]:
        """Perform prediction operation - SAFE VERSION"""
        
        if not self.predictive_engine:
            return None
        
        try:
            result = await self.predictive_engine.make_dynamic_prediction(
                prediction_type, input_data, context, scope
            )
            
            return result
        except Exception as e:
            logger.error(f"Prediction error: {e}")
            return None
    
    async def _perform_knowledge_search(self, query_text: str, context: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Perform knowledge search operation - SAFE VERSION"""
        
        if not self.knowledge_hub:
            return None
        
        try:
            result = await self.knowledge_hub.retrieve_relevant_knowledge(
                query_text, context, None
            )
            
            return result
        except Exception as e:
            logger.error(f"Knowledge search error: {e}")
            return None
    
    async def _run_comprehensive_analysis(self) -> Dict[str, Any]:
        """Run comprehensive analysis across all components - SAFE VERSION"""
        
        results = {}
        
        try:
            # Complexity analysis
            if self.complexity_manager:
                complexity_result = await self._perform_complexity_analysis("Comprehensive system analysis")
                if complexity_result:
                    results['complexity'] = complexity_result
            
            # Pattern search
            if self.pattern_recognizer:
                pattern_result = await self._perform_pattern_search("system analysis patterns")
                if pattern_result:
                    results['patterns'] = pattern_result
            
            # Prediction
            if self.predictive_engine:
                prediction_result = await self._perform_prediction(
                    "system_performance", {}, {"analysis_type": "comprehensive"}, "short_term"
                )
                if prediction_result:
                    results['predictions'] = prediction_result
            
            # Knowledge search
            if self.knowledge_hub:
                knowledge_result = await self._perform_knowledge_search(
                    "system optimization", {"domain": "analysis"}
                )
                if knowledge_result:
                    results['knowledge'] = knowledge_result
            
            return results
            
        except Exception as e:
            logger.error(f"Comprehensive analysis error: {e}")
            return {}
    
    def _get_sample_base_plan(self) -> Dict[str, Any]:
        """Get sample base plan for demonstration"""
        return {
            "planning_methodology": "adaptive_planning",
            "adaptive_steps": [
                {"description": "Initialize system", "priority": 1},
                {"description": "Execute main task", "priority": 2},
                {"description": "Validate results", "priority": 3}
            ],
            "success_probability": 0.7
        }
    
    def _get_or_create_session(self) -> str:
        """Get or create UI session - SAFE VERSION"""
        
        try:
            # Try to get session from Streamlit if available
            if UI_LIBRARIES_AVAILABLE and 'amapi_session_id' not in st.session_state:
                session_id = f"session_{int(time.time())}_{hash(str(time.time())) % 10000}"
                st.session_state.amapi_session_id = session_id
                
                # Create new session
                session = UISession(
                    session_id=session_id,
                    user_id="default_user",
                    current_mode=UIMode.DISCOVERY,
                    active_components={"integration_manager", "complexity_manager"}
                )
                
                self.active_sessions[session_id] = session
            elif UI_LIBRARIES_AVAILABLE:
                session_id = st.session_state.amapi_session_id
                
                # Ensure session exists
                if session_id not in self.active_sessions:
                    session = UISession(
                        session_id=session_id,
                        user_id="default_user", 
                        current_mode=UIMode.DISCOVERY,
                        active_components={"integration_manager", "complexity_manager"}
                    )
                    self.active_sessions[session_id] = session
            else:
                # Fallback when UI libraries not available
                session_id = f"fallback_session_{int(time.time())}"
                session = UISession(
                    session_id=session_id,
                    user_id="default_user",
                    current_mode=UIMode.DISCOVERY,
                    active_components={"integration_manager", "complexity_manager"}
                )
                self.active_sessions[session_id] = session
            
            return session_id
            
        except Exception as e:
            logger.error(f"Session creation error: {e}")
            # Ultimate fallback
            session_id = f"error_fallback_{int(time.time())}"
            session = UISession(
                session_id=session_id,
                user_id="error_user",
                current_mode=UIMode.DISCOVERY,
                active_components=set()
            )
            self.active_sessions[session_id] = session
            return session_id

# ✅ FIXED: Utility functions with proper error handling and safe imports

def create_amapi_ui(integration_manager: Optional['EnhancedAMAPIIntegrationManager'] = None, 
                   **component_kwargs) -> EnhancedAMAPIUIUtils:
    """
    Factory function to create AMAPI UI with all components - SAFE VERSION
    """
    
    if not integration_manager:
        logger.warning("Creating UI without integration manager - limited functionality")
        return EnhancedAMAPIUIUtils()
    
    try:
        # Extract components from integration manager safely
        llm_interface = getattr(integration_manager, 'llm_interface', None)
        attention_manager = getattr(integration_manager, 'attention_manager', None)
        behavioral_learner = getattr(integration_manager, 'behavioral_learner', None)
        collaborative_learner = getattr(integration_manager, 'collaborative_learner', None)
        complexity_manager = getattr(integration_manager, 'complexity_manager', None)
        knowledge_hub = getattr(integration_manager, 'knowledge_hub', None)
        pattern_recognizer = getattr(integration_manager, 'pattern_recognizer', None)
        predictive_engine = getattr(integration_manager, 'predictive_engine', None)
        
        return EnhancedAMAPIUIUtils(
            integration_manager=integration_manager,
            llm_interface=llm_interface,
            attention_manager=attention_manager,
            behavioral_learner=behavioral_learner,
            collaborative_learner=collaborative_learner,
            complexity_manager=complexity_manager,
            knowledge_hub=knowledge_hub,
            pattern_recognizer=pattern_recognizer,
            predictive_engine=predictive_engine
        )
        
    except Exception as e:
        logger.error(f"UI creation error: {e}")
        # Return basic UI without components
        return EnhancedAMAPIUIUtils()

def launch_amapi_dashboard(integration_manager: Optional['EnhancedAMAPIIntegrationManager'] = None) -> Optional[EnhancedAMAPIUIUtils]:
    """
    Quick launch function for AMAPI dashboard - SAFE VERSION
    """
    
    try:
        ui_utils = create_amapi_ui(integration_manager)
        ui_utils.render_amapi_dashboard()
        return ui_utils
    except Exception as e:
        logger.error(f"Dashboard launch error: {e}")
        print(f"Dashboard launch failed: {e}")
        return None

# Example usage script
def main():
    """
    Example of how to use the AMAPI UI utilities - SAFE VERSION
    """
    
    print("AMAPI UI Utils - Text Mode Demo")
    print("="*40)
    
    # Create UI without integration manager for demo
    ui_utils = EnhancedAMAPIUIUtils()
    
    # Show text dashboard
    ui_utils._render_text_dashboard()
    
    print("\nTo use full UI features:")
    print("1. Install: pip install streamlit plotly pandas")
    print("2. Initialize with integration manager")
    print("3. Call: launch_amapi_dashboard(integration_manager)")

if __name__ == "__main__":
    main()
