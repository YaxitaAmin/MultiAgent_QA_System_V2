"""
AMAPI Dashboard - Clean Interface for QA Task Execution and Analysis
Simple dashboard that uses your existing main.py orchestrator
"""

import streamlit as st
import asyncio
import json
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import time
from datetime import datetime
from pathlib import Path
import sys

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# Import your existing orchestrator
from main import AMAPISystemOrchestrator

# Page config
st.set_page_config(
    page_title="AMAPI QA Dashboard",
    page_icon="🧠",
    layout="wide"
)

# Session state
if "orchestrator" not in st.session_state:
    st.session_state.orchestrator = None
if "system_ready" not in st.session_state:
    st.session_state.system_ready = False
if "task_history" not in st.session_state:
    st.session_state.task_history = []
if "current_task_running" not in st.session_state:
    st.session_state.current_task_running = False

def run_async(coro):
    """Run async coroutine"""
    return asyncio.run(coro)

def main():
    st.title("🧠 AMAPI QA Dashboard")
    
    # Sidebar for system control
    with st.sidebar:
        st.header("System Control")
        
        if not st.session_state.system_ready:
            if st.button("🚀 Initialize AMAPI System", type="primary"):
                with st.spinner("Initializing AMAPI system..."):
                    orchestrator = AMAPISystemOrchestrator()
                    result = run_async(orchestrator.initialize_complete_amapi_system())
                    
                    if result.get('initialization_success'):
                        st.session_state.orchestrator = orchestrator
                        st.session_state.system_ready = True
                        st.success("✅ System Ready!")
                        st.rerun()
                    else:
                        st.error(f"❌ Init failed: {result.get('error', 'Unknown')}")
        else:
            st.success("✅ System Ready")
            
            # System status
            if st.session_state.orchestrator:
                status = st.session_state.orchestrator.get_system_status_dashboard()
                st.metric("Intelligence Level", f"{status.get('intelligence_level', 0):.3f}")
                st.metric("System Health", f"{status.get('system_health', 0):.3f}")
                
                if st.button("🔄 Refresh Status"):
                    st.rerun()
    
    # Main interface
    if not st.session_state.system_ready:
        st.info("👈 Please initialize the system first")
        return
    
    # QA Task Execution
    st.header("🎯 QA Task Execution")
    
    if st.session_state.current_task_running:
        st.warning("⏳ Task running... Please wait")
        return
    
    # Task input form
    with st.form("qa_task_form"):
        task_description = st.text_area(
            "Task Description", 
            placeholder="e.g., Test WiFi settings functionality on Android",
            height=100
        )
        
        col1, col2 = st.columns(2)
        with col1:
            task_type = st.selectbox("Task Type", [
                "functional_testing", "regression_testing", "performance_testing",
                "security_testing", "integration_testing", "mobile_testing"
            ])
            
        with col2:
            android_required = st.checkbox("Android Integration", value=True)
        
        col1, col2 = st.columns(2)
        with col1:
            show_intelligence = st.checkbox("Show Intelligence Metrics", value=True)
        with col2:
            generate_report = st.checkbox("Generate Report", value=True)
        
        execute_task = st.form_submit_button("🚀 Execute QA Task", type="primary")
    
    # Execute task
    if execute_task and task_description:
        st.session_state.current_task_running = True
        
        try:
            with st.spinner("🚀 Executing QA task..."):
                result = run_async(
                    st.session_state.orchestrator.execute_intelligent_qa_task_with_full_monitoring(
                        task_description=task_description,
                        task_type=task_type,
                        android_required=android_required,
                        show_intelligence_metrics=show_intelligence,
                        generate_comprehensive_report=generate_report
                    )
                )
            
            # Store in history
            task_record = {
                'timestamp': datetime.now().isoformat(),
                'description': task_description,
                'task_type': task_type,
                'result': result
            }
            st.session_state.task_history.append(task_record)
            
            # Display results
            display_task_results(result)
            
        except Exception as e:
            st.error(f"❌ Task failed: {e}")
        finally:
            st.session_state.current_task_running = False

def display_task_results(result):
    """Display task execution results"""
    
    st.success("✅ Task completed!")
    
    # Summary metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        success = result.get('task_success', False)
        st.metric("Success", "✅" if success else "❌")
    
    with col2:
        exec_time = result.get('task_execution_time', 0)
        st.metric("Execution Time", f"{exec_time:.2f}s")
    
    with col3:
        android_used = result.get('android_integration_used', False)
        st.metric("Android Used", "✅" if android_used else "➖")
    
    with col4:
        intelligence = result.get('intelligence_metrics', {}).get('current_system_intelligence', {}).get('overall_system_intelligence', 0)
        st.metric("Intelligence Level", f"{intelligence:.3f}")
    
    # Intelligence analysis
    intelligence_metrics = result.get('intelligence_metrics', {})
    if intelligence_metrics:
        st.subheader("🧠 Intelligence Analysis")
        
        current_intelligence = intelligence_metrics.get('current_system_intelligence', {})
        
        intel_col1, intel_col2, intel_col3 = st.columns(3)
        
        with intel_col1:
            attention = current_intelligence.get('attention_utilization', 0)
            st.metric("Attention Utilization", f"{attention:.3f}")
        
        with intel_col2:
            behavioral = current_intelligence.get('behavioral_adaptation_rate', 0)
            st.metric("Behavioral Adaptation", f"{behavioral:.3f}")
        
        with intel_col3:
            collaboration = current_intelligence.get('collaborative_efficiency', 0)
            st.metric("Collaborative Efficiency", f"{collaboration:.3f}")
        
        # Intelligence evolution
        evolution = intelligence_metrics.get('intelligence_evolution', {})
        if evolution:
            intel_change = evolution.get('overall_intelligence_change', 0)
            if intel_change != 0:
                st.info(f"Intelligence Evolution: {intel_change:+.4f}")
                
                if evolution.get('learning_achievements'):
                    st.success("Learning Achievements:")
                    for achievement in evolution['learning_achievements']:
                        st.write(f"• {achievement}")
    
    # QA execution details
    qa_results = result.get('qa_execution_results', {})
    if qa_results:
        st.subheader("📊 QA Execution Details")
        
        if qa_results.get('evaluation_success'):
            st.success("✅ QA evaluation successful")
        else:
            st.error("❌ QA evaluation failed")
            if qa_results.get('error'):
                st.error(f"Error: {qa_results['error']}")
        
        # Agent performance
        agent_performance = qa_results.get('agent_performance', {})
        if agent_performance:
            st.write("**Agent Performance:**")
            
            agent_data = []
            for agent_name, performance in agent_performance.items():
                agent_data.append({
                    'Agent': agent_name.replace('_', ' ').title(),
                    'Success Rate': f"{performance.get('success_rate', 0):.1%}",
                    'Tasks Completed': performance.get('tasks_completed', 0),
                    'Avg Response Time': f"{performance.get('avg_response_time', 0):.2f}s"
                })
            
            if agent_data:
                df = pd.DataFrame(agent_data)
                st.dataframe(df, use_container_width=True)
    
    # System health analysis
    system_health = result.get('system_health_analysis', {})
    if system_health:
        with st.expander("🏥 System Health Analysis"):
            col1, col2 = st.columns(2)
            
            with col1:
                overall_health = system_health.get('overall_system_health', 0)
                st.metric("Overall Health", f"{overall_health:.3f}")
                
                integration_eff = system_health.get('integration_effectiveness', 0)
                st.metric("Integration Effectiveness", f"{integration_eff:.3f}")
            
            with col2:
                component_health = system_health.get('component_health_status', {})
                if component_health:
                    st.write("**Component Status:**")
                    for component, status in component_health.items():
                        status_icon = "✅" if status in ['healthy', 'active'] else "❌"
                        st.write(f"{status_icon} {component.replace('_', ' ').title()}")
    
    # Download report
    col1, col2 = st.columns(2)
    with col1:
        st.download_button(
            "📥 Download JSON Report",
            json.dumps(result, indent=2, default=str),
            file_name=f"qa_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
            mime="application/json"
        )
    
    with col2:
        if st.button("📊 View Full Report"):
            with st.expander("Full Report", expanded=True):
                st.json(result)

# Task History
if st.session_state.task_history:
    st.header("📋 Task History")
    
    # Summary stats
    total_tasks = len(st.session_state.task_history)
    successful_tasks = sum(1 for t in st.session_state.task_history if t['result'].get('task_success', False))
    success_rate = (successful_tasks / total_tasks * 100) if total_tasks > 0 else 0
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Tasks", total_tasks)
    with col2:
        st.metric("Successful", successful_tasks)
    with col3:
        st.metric("Success Rate", f"{success_rate:.1f}%")
    
    # Recent tasks table
    history_data = []
    for task in reversed(st.session_state.task_history[-10:]):  # Last 10 tasks
        history_data.append({
            'Time': task['timestamp'][:19].replace('T', ' '),
            'Description': task['description'][:50] + ('...' if len(task['description']) > 50 else ''),
            'Type': task['task_type'],
            'Success': '✅' if task['result'].get('task_success', False) else '❌',
            'Duration': f"{task['result'].get('task_execution_time', 0):.1f}s",
            'Intelligence': f"{task['result'].get('intelligence_metrics', {}).get('current_system_intelligence', {}).get('overall_system_intelligence', 0):.3f}"
        })
    
    if history_data:
        df_history = pd.DataFrame(history_data)
        st.dataframe(df_history, use_container_width=True)
        
        # Success rate trend
        if len(st.session_state.task_history) > 1:
            trend_data = []
            for i, task in enumerate(st.session_state.task_history):
                trend_data.append({
                    'Task': i + 1,
                    'Success': 1 if task['result'].get('task_success', False) else 0,
                    'Intelligence': task['result'].get('intelligence_metrics', {}).get('current_system_intelligence', {}).get('overall_system_intelligence', 0)
                })
            
            df_trend = pd.DataFrame(trend_data)
            
            fig = px.line(df_trend, x='Task', y='Intelligence', 
                         title="Intelligence Level Trend")
            st.plotly_chart(fig, use_container_width=True)

if __name__ == "__main__":
    main()
