"""
Attention Economics Manager for AMAPI System
Manages cognitive resource allocation across agents dynamically
Production-ready implementation with comprehensive analytics and monitoring
"""

import time
import asyncio
from typing import Dict, Any, List, Optional, Tuple, Union
from dataclasses import dataclass, field
from enum import Enum
from collections import defaultdict, deque
import numpy as np
from loguru import logger
import statistics
import threading
from concurrent.futures import ThreadPoolExecutor

class AttentionTaskType(Enum):
    """Types of attention-requiring tasks"""
    SIMPLE_ACTION = "simple_action"
    MEDIUM_TASK = "medium_task" 
    COMPLEX_ANALYSIS = "complex_analysis"
    RESEARCH_TASK = "research_task"
    LEARNING_TASK = "learning_task"
    COORDINATION = "coordination"
    ANDROID_AUTOMATION = "android_automation"
    PATTERN_ANALYSIS = "pattern_analysis"
    PREDICTION_TASK = "prediction_task"

class AttentionPriority(Enum):
    """Attention priority levels"""
    LOW = 0.5
    MEDIUM = 1.0
    HIGH = 1.5
    CRITICAL = 2.0
    EMERGENCY = 3.0

@dataclass
class AttentionRequest:
    """Attention allocation request"""
    request_id: str
    agent_id: str
    task_type: AttentionTaskType
    context: Dict[str, Any]
    priority: float = 1.0
    estimated_duration: float = 5.0
    max_wait_time: float = 30.0
    timestamp: float = field(default_factory=time.time)
    
@dataclass
class AttentionAllocation:
    """Attention allocation result"""
    allocation_id: str
    agent_id: str
    task_type: AttentionTaskType
    allocated_resources: float
    allocation_time: float
    expected_completion: float
    actual_priority: float
    constraints: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass
class AgentPerformanceMetrics:
    """Agent performance tracking"""
    total_requests: int = 0
    successful_completions: int = 0
    failed_completions: int = 0
    average_duration: float = 0.0
    efficiency_score: float = 1.0
    reliability_score: float = 1.0
    specialization_scores: Dict[AttentionTaskType, float] = field(default_factory=lambda: defaultdict(float))
    recent_performance: deque = field(default_factory=lambda: deque(maxlen=50))
    total_attention_consumed: float = 0.0
    peak_attention_usage: float = 0.0

class AttentionEconomicsManager:
    """
    Production-ready Attention Economics Manager
    Manages cognitive resource allocation across the multi-agent system
    Ensures optimal resource distribution based on task complexity and agent capabilities
    """
    
    def __init__(self, 
                 llm_interface=None,
                 total_attention_budget: float = 100.0,
                 attention_recovery_rate: float = 10.0,
                 max_concurrent_tasks: int = 10,
                 enable_adaptive_allocation: bool = True,
                 enable_predictive_allocation: bool = True):
        
        # Core configuration
        self.llm_interface = llm_interface
        self.total_budget = total_attention_budget
        self.recovery_rate = attention_recovery_rate
        self.current_available = total_attention_budget
        self.max_concurrent_tasks = max_concurrent_tasks
        self.enable_adaptive_allocation = enable_adaptive_allocation
        self.enable_predictive_allocation = enable_predictive_allocation
        self.current_budget = total_attention_budget

        # Dynamic tracking
        self.active_allocations: Dict[str, AttentionAllocation] = {}
        self.pending_requests: deque = deque()
        self.allocation_history: deque = deque(maxlen=2000)
        self.agent_performance: Dict[str, AgentPerformanceMetrics] = defaultdict(AgentPerformanceMetrics)
        
        # Task complexity costs (dynamic, will be optimized based on performance)
        self.base_task_costs = {
            AttentionTaskType.SIMPLE_ACTION: 5.0,
            AttentionTaskType.MEDIUM_TASK: 15.0,
            AttentionTaskType.COMPLEX_ANALYSIS: 35.0,
            AttentionTaskType.RESEARCH_TASK: 25.0,
            AttentionTaskType.LEARNING_TASK: 20.0,
            AttentionTaskType.COORDINATION: 10.0,
            AttentionTaskType.ANDROID_AUTOMATION: 30.0,
            AttentionTaskType.PATTERN_ANALYSIS: 25.0,
            AttentionTaskType.PREDICTION_TASK: 20.0
        }
        
        # System metrics
        self.system_metrics = {
            'total_allocations': 0,
            'successful_allocations': 0,
            'failed_allocations': 0,
            'average_allocation_time': 0.0,
            'peak_utilization': 0.0,
            'system_efficiency': 1.0,
            'uptime_start': time.time()
        }
        
        # Background task management
        self._background_task = None
        self._task_started = False
        self._shutdown_event = threading.Event()
        
        # Threading support
        self._thread_pool = ThreadPoolExecutor(max_workers=3, thread_name_prefix="attention_mgr")
        
        # Optimization parameters
        self.optimization_interval = 300.0  # 5 minutes
        self.last_optimization = time.time()
        
        # Start background processes safely
        self._start_background_tasks()
        
        logger.info(f"Attention Economics Manager initialized - Budget: {total_attention_budget}, Recovery: {attention_recovery_rate}/min")

    def allocate_attention(self, agent_id: str, task_type: str, requested_amount: float) -> float:
        """Allocate attention to an agent for a specific task! 🧠💡"""
        try:
            # Use existing _try_allocate_attention method
            allocated = self._try_allocate_attention(agent_id, task_type, requested_amount)
            return allocated
        except Exception as e:
            self.logger.error(f"Attention allocation failed: {e} ❌")
            return 0.0

    def _start_background_tasks(self):
        """Safely start background tasks"""
        try:
            # Try to get current event loop
            loop = asyncio.get_running_loop()
            if not self._task_started:
                self._background_task = loop.create_task(self._comprehensive_background_loop())
                self._task_started = True
                logger.debug("Background attention management tasks started")
        except RuntimeError:
            # No event loop running - will start when one becomes available
            logger.debug("No event loop running - background tasks will start when available")
    
    def ensure_background_tasks(self):
        """Ensure background tasks are running - call this from async context"""
        if not self._task_started:
            try:
                self._background_task = asyncio.create_task(self._comprehensive_background_loop())
                self._task_started = True
                logger.debug("Background attention management tasks started")
            except Exception as e:
                logger.warning(f"Could not start background tasks: {e}")
    
    async def request_attention(self,
                               agent_id: str,
                               task_type: AttentionTaskType,
                               context: Dict[str, Any],
                               priority: Union[float, AttentionPriority] = AttentionPriority.MEDIUM,
                               estimated_duration: float = None,
                               max_wait_time: float = 30.0) -> Tuple[bool, Optional[str], float]:
        """
        Request attention allocation for an agent
        Returns (success, allocation_id, allocated_amount)
        """
        
        # Ensure background tasks are running
        self.ensure_background_tasks()
        
        # Convert priority if needed
        if isinstance(priority, AttentionPriority):
            priority_value = priority.value
        else:
            priority_value = float(priority)
        
        # Create allocation request
        request_id = f"req_{agent_id}_{int(time.time())}_{len(self.pending_requests)}"
        
        # Estimate duration if not provided
        if estimated_duration is None:
            estimated_duration = self._estimate_task_duration(task_type, context, agent_id)
        
        attention_request = AttentionRequest(
            request_id=request_id,
            agent_id=agent_id,
            task_type=task_type,
            context=context,
            priority=priority_value,
            estimated_duration=estimated_duration,
            max_wait_time=max_wait_time
        )
        
        # Try immediate allocation
        allocation_result = await self._try_allocate_attention(attention_request)
        
        if allocation_result[0]:  # Successful immediate allocation
            return allocation_result
        
        # Add to pending queue if immediate allocation failed
        self.pending_requests.append(attention_request)
        logger.debug(f"Added attention request to queue: {agent_id} - {task_type.value}")
        
        # Wait for allocation or timeout
        return await self._wait_for_allocation(request_id, max_wait_time)
    
    async def _try_allocate_attention(self, request: AttentionRequest) -> Tuple[bool, Optional[str], float]:
        """Try to allocate attention resources immediately"""
        
        # Calculate dynamic cost
        base_cost = self.base_task_costs.get(request.task_type, 15.0)
        agent_metrics = self.agent_performance[request.agent_id]
        
        # Context complexity assessment
        context_complexity = self._assess_context_complexity(request.context)
        
        # Agent efficiency factor
        agent_efficiency = max(0.1, agent_metrics.efficiency_score)
        
        # Priority multiplier
        priority_multiplier = request.priority
        
        # Adaptive cost calculation
        if self.enable_adaptive_allocation:
            # Consider current system load
            system_load = 1.0 - (self.current_available / self.total_budget)
            load_multiplier = 1.0 + (system_load * 0.5)  # Up to 50% increase under high load
            
            # Consider agent specialization
            specialization = agent_metrics.specialization_scores.get(request.task_type, 0.5)
            specialization_discount = max(0.7, specialization)  # Up to 30% discount for specialization
            
            actual_cost = (base_cost * context_complexity * priority_multiplier * load_multiplier) / (agent_efficiency * specialization_discount)
        else:
            actual_cost = base_cost * context_complexity * priority_multiplier / agent_efficiency
        
        # Check availability and concurrency limits
        if (actual_cost > self.current_available or 
            len(self.active_allocations) >= self.max_concurrent_tasks):
            return False, None, 0.0
        
        # Allocate resources
        allocation_id = f"alloc_{request.agent_id}_{int(time.time())}_{len(self.active_allocations)}"
        
        allocation = AttentionAllocation(
            allocation_id=allocation_id,
            agent_id=request.agent_id,
            task_type=request.task_type,
            allocated_resources=actual_cost,
            allocation_time=time.time(),
            expected_completion=time.time() + request.estimated_duration,
            actual_priority=request.priority,
            constraints={
                'max_duration': request.estimated_duration * 1.5,  # 50% buffer
                'priority_level': request.priority
            },
            metadata={
                'request_id': request.request_id,
                'context_complexity': context_complexity,
                'original_cost_estimate': base_cost
            }
        )
        
        # Update system state
        self.current_available -= actual_cost
        self.active_allocations[allocation_id] = allocation
        
        # Update metrics
        agent_metrics.total_requests += 1
        agent_metrics.total_attention_consumed += actual_cost
        agent_metrics.peak_attention_usage = max(agent_metrics.peak_attention_usage, actual_cost)
        
        self.system_metrics['total_allocations'] += 1
        self.system_metrics['successful_allocations'] += 1
        
        # Update peak utilization
        current_utilization = 1.0 - (self.current_available / self.total_budget)
        self.system_metrics['peak_utilization'] = max(self.system_metrics['peak_utilization'], current_utilization)
        
        logger.debug(f"Allocated {actual_cost:.1f} attention units to {request.agent_id} for {request.task_type.value}")
        
        return True, allocation_id, actual_cost
    
    async def _wait_for_allocation(self, request_id: str, max_wait_time: float) -> Tuple[bool, Optional[str], float]:
        """Wait for pending allocation to be processed"""
        
        start_time = time.time()
        check_interval = 0.1  # Check every 100ms
        
        while (time.time() - start_time) < max_wait_time:
            # Check if allocation was made
            for allocation in self.active_allocations.values():
                if allocation.metadata.get('request_id') == request_id:
                    return True, allocation.allocation_id, allocation.allocated_resources
            
            await asyncio.sleep(check_interval)
        
        # Timeout - remove from pending queue
        self.pending_requests = deque([req for req in self.pending_requests if req.request_id != request_id])
        self.system_metrics['failed_allocations'] += 1
        
        logger.warning(f"Attention allocation timeout for request: {request_id}")
        return False, None, 0.0
    
    def complete_task(self,
                     allocation_id: str,
                     success: bool,
                     actual_duration: float = None,
                     performance_metrics: Dict[str, Any] = None) -> bool:
        """
        Mark task completion and update performance metrics
        Returns True if completion was processed successfully
        """
        
        if allocation_id not in self.active_allocations:
            logger.warning(f"Attempting to complete unknown allocation: {allocation_id}")
            return False
        
        allocation = self.active_allocations.pop(allocation_id)
        
        # Calculate actual duration if not provided
        if actual_duration is None:
            actual_duration = time.time() - allocation.allocation_time
        
        # Return unused attention if completed early
        expected_duration = allocation.expected_completion - allocation.allocation_time
        time_saved = max(0, expected_duration - actual_duration)
        if expected_duration > 0:
            attention_returned = allocation.allocated_resources * (time_saved / expected_duration)
            self.current_available += attention_returned
        else:
            attention_returned = 0.0
        
        # Update agent performance metrics
        agent_metrics = self.agent_performance[allocation.agent_id]
        
        if success:
            agent_metrics.successful_completions += 1
        else:
            agent_metrics.failed_completions += 1
        
        # Update average duration
        total_completions = agent_metrics.successful_completions + agent_metrics.failed_completions
        if total_completions > 1:
            current_avg = agent_metrics.average_duration
            agent_metrics.average_duration = ((current_avg * (total_completions - 1)) + actual_duration) / total_completions
        else:
            agent_metrics.average_duration = actual_duration
        
        # Update efficiency score
        if agent_metrics.total_requests > 0:
            success_rate = agent_metrics.successful_completions / agent_metrics.total_requests
            time_efficiency = min(1.0, expected_duration / max(actual_duration, 0.1)) if expected_duration > 0 else 1.0
            agent_metrics.efficiency_score = (success_rate * 0.7) + (time_efficiency * 0.3)
        
        # Update reliability score
        recent_successes = sum(1 for perf in list(agent_metrics.recent_performance)[-10:] if perf.get('success', False))
        recent_total = min(10, len(agent_metrics.recent_performance))
        agent_metrics.reliability_score = recent_successes / max(1, recent_total)
        
        # Update task-type specialization
        current_spec = agent_metrics.specialization_scores[allocation.task_type]
        learning_rate = 0.1
        agent_metrics.specialization_scores[allocation.task_type] = (
            current_spec * (1 - learning_rate) + (1.0 if success else 0.0) * learning_rate
        )
        
        # Add to recent performance history
        performance_data = {
            'timestamp': time.time(),
            'task_type': allocation.task_type.value,
            'success': success,
            'duration': actual_duration,
            'allocated_resources': allocation.allocated_resources,
            'efficiency': time_efficiency if 'time_efficiency' in locals() else 1.0,
            'attention_returned': attention_returned
        }
        
        if performance_metrics:
            performance_data.update(performance_metrics)
        
        agent_metrics.recent_performance.append(performance_data)
        
        # Record in system history
        self.allocation_history.append({
            'allocation_id': allocation_id,
            'agent_id': allocation.agent_id,
            'task_type': allocation.task_type.value,
            'success': success,
            'current_budget': self.current_budget,
            'allocated_resources': allocation.allocated_resources,
            'actual_duration': actual_duration,
            'expected_duration': expected_duration,
            'attention_returned': attention_returned,
            'priority': allocation.actual_priority,
            'completion_timestamp': time.time(),
            'performance_data': performance_data
        })
        
        # Update system metrics
        if success:
            self.system_metrics['successful_allocations'] += 1
        else:
            self.system_metrics['failed_allocations'] += 1
        
        logger.debug(f"Task completed - Agent: {allocation.agent_id}, Success: {success}, Duration: {actual_duration:.2f}s")
        
        return True
    
    def get_agent_specialization(self, agent_id: str) -> Dict[AttentionTaskType, float]:
        """Get agent's specialization scores for different task types"""
        if agent_id not in self.agent_performance:
            return {task_type: 0.5 for task_type in AttentionTaskType}
        
        return dict(self.agent_performance[agent_id].specialization_scores)
    
    def get_optimal_agent_for_task(self, 
                                 task_type: AttentionTaskType,
                                 available_agents: List[str],
                                 context: Dict[str, Any] = None) -> Optional[Dict[str, Any]]:
        """
        Find the best agent for a specific task type
        Returns detailed agent recommendation with reasoning
        """
        
        if not available_agents:
            return None
        
        agent_scores = []
        
        for agent_id in available_agents:
            agent_metrics = self.agent_performance[agent_id]
            
            # Initialize specialization if not exists
            if task_type not in agent_metrics.specialization_scores:
                agent_metrics.specialization_scores[task_type] = 0.5
            
            # Calculate composite score
            specialization = agent_metrics.specialization_scores[task_type]
            efficiency = agent_metrics.efficiency_score
            reliability = agent_metrics.reliability_score
            current_load = self._calculate_agent_load(agent_id)
            
            # Context-aware scoring
            context_bonus = 0.0
            if context:
                # Bonus for agents with relevant experience
                if 'android' in str(context).lower() and task_type == AttentionTaskType.ANDROID_AUTOMATION:
                    context_bonus += 0.1
                
                # Priority handling bonus
                if context.get('priority', 1.0) > 1.5 and reliability > 0.8:
                    context_bonus += 0.05
            
            # Composite score calculation
            availability_factor = 1.0 - (current_load * 0.4)  # Reduce score for busy agents
            composite_score = (
                specialization * 0.4 +
                efficiency * 0.25 +
                reliability * 0.25 +
                availability_factor * 0.1 +
                context_bonus
            )
            
            agent_scores.append({
                'agent_id': agent_id,
                'composite_score': composite_score,
                'specialization': specialization,
                'efficiency': efficiency,
                'reliability': reliability,
                'current_load': current_load,
                'context_bonus': context_bonus
            })
        
        # Sort by composite score
        agent_scores.sort(key=lambda x: x['composite_score'], reverse=True)
        
        if agent_scores:
            best_agent = agent_scores[0]
            return {
                'recommended_agent': best_agent['agent_id'],
                'confidence': best_agent['composite_score'],
                'reasoning': {
                    'specialization_score': best_agent['specialization'],
                    'efficiency_score': best_agent['efficiency'],
                    'reliability_score': best_agent['reliability'],
                    'load_factor': best_agent['current_load'],
                    'context_alignment': best_agent['context_bonus']
                },
                'alternatives': agent_scores[1:3]  # Top 2 alternatives
            }
        
        return None
    
    def _assess_context_complexity(self, context: Dict[str, Any]) -> float:
        """Assess complexity multiplier based on context with enhanced analysis"""
        if not context:
            return 1.0
            
        complexity_factors = []
        
        # Task description complexity
        task_description = context.get('goal', context.get('task_description', context.get('description', '')))
        if task_description:
            word_count = len(str(task_description).split())
            complexity_factors.append(min(2.5, 1.0 + (word_count / 20.0)))
        
        # Context-specific complexity factors
        complexity_keywords = {
            'android': 1.2, 'mobile': 1.1, 'automation': 1.15,
            'complex': 1.3, 'analyze': 1.2, 'research': 1.25,
            'multi-step': 1.3, 'integration': 1.2, 'advanced': 1.15,
            'optimization': 1.2, 'prediction': 1.1, 'learning': 1.15
        }
        
        context_text = str(context).lower()
        for keyword, multiplier in complexity_keywords.items():
            if keyword in context_text:
                complexity_factors.append(multiplier)
        
        # Multi-provider complexity
        providers = context.get('providers', context.get('llm_providers', []))
        if providers and len(providers) > 1:
            complexity_factors.append(1.0 + (len(providers) * 0.05))
        
        # Data volume complexity
        data_size = context.get('data_size', context.get('input_size', 0))
        if data_size > 1000:  # Large data processing
            complexity_factors.append(1.1 + min(0.3, data_size / 10000))
        
        # Time constraints complexity
        deadline = context.get('deadline', context.get('urgency'))
        if deadline == 'urgent' or deadline == 'immediate':
            complexity_factors.append(1.2)
        elif deadline == 'critical':
            complexity_factors.append(1.4)
        
        # Calculate final complexity
        if complexity_factors:
            base_complexity = np.mean(complexity_factors)
            # Add some randomness for real-world variation
            return max(0.8, min(3.0, base_complexity * np.random.uniform(0.95, 1.05)))
        
        return 1.0
    
    def _estimate_task_duration(self, task_type: AttentionTaskType, context: Dict[str, Any], agent_id: str) -> float:
        """Estimate task duration based on type, context, and agent performance"""
        
        base_durations = {
            AttentionTaskType.SIMPLE_ACTION: 2.0,
            AttentionTaskType.MEDIUM_TASK: 8.0,
            AttentionTaskType.COMPLEX_ANALYSIS: 20.0,
            AttentionTaskType.RESEARCH_TASK: 15.0,
            AttentionTaskType.LEARNING_TASK: 12.0,
            AttentionTaskType.COORDINATION: 5.0,
            AttentionTaskType.ANDROID_AUTOMATION: 25.0,
            AttentionTaskType.PATTERN_ANALYSIS: 18.0,
            AttentionTaskType.PREDICTION_TASK: 10.0
        }
        
        base_duration = base_durations.get(task_type, 10.0)
        
        # Apply complexity multiplier
        complexity_multiplier = self._assess_context_complexity(context)
        
        # Apply agent efficiency
        agent_metrics = self.agent_performance[agent_id]
        efficiency_factor = max(0.5, agent_metrics.efficiency_score)
        
        # Apply specialization factor
        specialization = agent_metrics.specialization_scores.get(task_type, 0.5)
        specialization_factor = max(0.7, specialization)
        
        estimated_duration = (base_duration * complexity_multiplier) / (efficiency_factor * specialization_factor)
        
        return max(1.0, estimated_duration)  # Minimum 1 second
    
    def _calculate_agent_load(self, agent_id: str) -> float:
        """Calculate current attention load for an agent (0.0 to 1.0)"""
        current_allocations = [
            alloc for alloc in self.active_allocations.values()
            if alloc.agent_id == agent_id
        ]
        
        total_allocated = sum(alloc.allocated_resources for alloc in current_allocations)
        
        # Dynamic max capacity based on agent performance
        agent_metrics = self.agent_performance[agent_id]
        base_capacity = 50.0
        efficiency_bonus = (agent_metrics.efficiency_score - 1.0) * 20.0
        max_capacity = base_capacity + efficiency_bonus
        
        return min(1.0, total_allocated / max_capacity)
    
    async def _comprehensive_background_loop(self):
        """Comprehensive background management loop"""
        logger.debug("Comprehensive background attention management started")
        
        try:
            while not self._shutdown_event.is_set():
                await asyncio.sleep(1.0)
                
                # Recovery and cleanup
                await self._attention_recovery_and_cleanup()
                
                # Process pending requests
                await self._process_pending_requests()
                
                # Periodic optimization
                if time.time() - self.last_optimization > self.optimization_interval:
                    await self._optimize_system_performance()
                    self.last_optimization = time.time()
                
                # Update system metrics
                self._update_system_metrics()
                
        except asyncio.CancelledError:
            logger.debug("Background attention management cancelled")
        except Exception as e:
            logger.error(f"Background attention management error: {e}")
            await asyncio.sleep(5.0)  # Back off on error
    
    async def _attention_recovery_and_cleanup(self):
        """Recover attention budget and clean up expired allocations"""
        
        # Recover attention
        recovery_amount = self.recovery_rate / 60.0  # Per second recovery
        self.current_available = min(
            self.total_budget,
            self.current_available + recovery_amount
        )
        
        # Clean up expired allocations
        current_time = time.time()
        expired_allocations = []
        
        for allocation_id, allocation in self.active_allocations.items():
            # Check if allocation has exceeded maximum allowed time
            max_duration = allocation.constraints.get('max_duration', 
                                                    allocation.expected_completion - allocation.allocation_time + 30.0)
            
            if current_time > allocation.allocation_time + max_duration:
                expired_allocations.append(allocation_id)
        
        # Process expired allocations
        for allocation_id in expired_allocations:
            expired_alloc = self.active_allocations.pop(allocation_id)
            
            # Return partial attention (assuming partial completion)
            partial_return = expired_alloc.allocated_resources * 0.3
            self.current_available += partial_return
            
            # Mark as failed completion
            agent_metrics = self.agent_performance[expired_alloc.agent_id]
            agent_metrics.failed_completions += 1
            
            # Update system metrics
            self.system_metrics['failed_allocations'] += 1
            
            logger.warning(f"Expired allocation cleaned up: {expired_alloc.agent_id} - {expired_alloc.task_type.value}")
    
    async def _process_pending_requests(self):
        """Process pending attention requests"""
        
        if not self.pending_requests:
            return
        
        # Sort pending requests by priority
        sorted_requests = sorted(self.pending_requests, key=lambda x: x.priority, reverse=True)
        
        processed_requests = []
        
        for request in sorted_requests:
            # Check if request has timed out
            if time.time() - request.timestamp > request.max_wait_time:
                processed_requests.append(request)
                self.system_metrics['failed_allocations'] += 1
                continue
            
            # Try to allocate
            allocation_result = await self._try_allocate_attention(request)
            
            if allocation_result[0]:  # Successful allocation
                processed_requests.append(request)
                logger.debug(f"Processed pending request: {request.agent_id} - {request.task_type.value}")
        
        # Remove processed requests
        for request in processed_requests:
            try:
                self.pending_requests.remove(request)
            except ValueError:
                pass  # Request already removed
    
    async def _optimize_system_performance(self):
        """Optimize system performance based on historical data"""
        
        if len(self.allocation_history) < 100:
            return  # Need sufficient data
        
        logger.debug("Running system performance optimization")
        
        # Analyze recent performance
        recent_history = list(self.allocation_history)[-200:]
        
        # Optimize task costs based on success rates
        task_performance = defaultdict(lambda: {'successes': 0, 'failures': 0, 'total_time': 0.0})
        
        for record in recent_history:
            task_type_str = record['task_type']
            try:
                task_type = AttentionTaskType(task_type_str)
                perf = task_performance[task_type]
                
                if record['success']:
                    perf['successes'] += 1
                else:
                    perf['failures'] += 1
                
                perf['total_time'] += record.get('actual_duration', 0)
            except ValueError:
                continue  # Invalid task type
        
        # Adjust base costs
        for task_type, perf in task_performance.items():
            total_attempts = perf['successes'] + perf['failures']
            if total_attempts < 10:  # Need enough data
                continue
            
            success_rate = perf['successes'] / total_attempts
            
            # Adjust cost based on success rate
            if success_rate < 0.6:
                # Increase cost for tasks with low success rates
                self.base_task_costs[task_type] = min(100.0, self.base_task_costs[task_type] * 1.05)
            elif success_rate > 0.9:
                # Decrease cost for highly successful tasks
                self.base_task_costs[task_type] = max(1.0, self.base_task_costs[task_type] * 0.98)
        
        # Optimize recovery rate based on system utilization
        recent_utilization = []
        for i in range(min(60, len(recent_history))):  # Last 60 allocations
            record = recent_history[-(i+1)]
            if 'system_utilization' in record:
                recent_utilization.append(record['system_utilization'])
        
        if recent_utilization:
            avg_utilization = np.mean(recent_utilization)
            if avg_utilization > 0.8:  # High utilization
                self.recovery_rate = min(20.0, self.recovery_rate * 1.02)
            elif avg_utilization < 0.4:  # Low utilization
                self.recovery_rate = max(5.0, self.recovery_rate * 0.99)
        
        logger.debug("System performance optimization completed")
    
    def _update_system_metrics(self):
        """Update comprehensive system metrics"""
        
        current_utilization = 1.0 - (self.current_available / self.total_budget)
        uptime = time.time() - self.system_metrics['uptime_start']
        
        # Update efficiency metric
        total_allocations = self.system_metrics['successful_allocations'] + self.system_metrics['failed_allocations']
        if total_allocations > 0:
            success_rate = self.system_metrics['successful_allocations'] / total_allocations
            utilization_efficiency = min(1.0, current_utilization / 0.8)  # Optimal at 80% utilization
            self.system_metrics['system_efficiency'] = (success_rate * 0.7) + (utilization_efficiency * 0.3)
        
        # Store current utilization for optimization
        if self.allocation_history:
            latest_record = list(self.allocation_history)[-1]
            latest_record['system_utilization'] = current_utilization
    
    def get_attention_analytics(self) -> Dict[str, Any]:
        """Get comprehensive attention analytics for dashboard"""
        
        # Basic metrics
        metrics = self.get_system_metrics()
        
        # Attention distribution by agent
        attention_distribution = {}
        for allocation in self.active_allocations.values():
            agent_id = allocation.agent_id
            if agent_id not in attention_distribution:
                attention_distribution[agent_id] = 0.0
            attention_distribution[agent_id] += allocation.allocated_resources
        
        # Task type distribution
        task_type_distribution = {}
        for allocation in self.active_allocations.values():
            task_type = allocation.task_type.value
            if task_type not in task_type_distribution:
                task_type_distribution[task_type] = 0.0
            task_type_distribution[task_type] += allocation.allocated_resources
        
        # Attention flow metrics
        attention_metrics = {
            'total_budget_utilization': 1.0 - (self.current_available / self.total_budget),
            'average_allocation_size': np.mean([alloc.allocated_resources for alloc in self.active_allocations.values()]) if self.active_allocations else 0.0,
            'recovery_efficiency': self.recovery_rate / self.total_budget,
            'system_responsiveness': len(self.active_allocations) / max(1, self.total_budget / 10.0),
            'pending_requests': len(self.pending_requests),
            'allocation_success_rate': self._calculate_recent_success_rate()
        }
        
        return {
            'attention_distribution': attention_distribution,
            'task_type_distribution': task_type_distribution,
            'attention_metrics': attention_metrics,
            'system_performance': metrics['system_performance'],
            'agent_specializations': {
                agent_id: dict(metrics.specialization_scores)
                for agent_id, metrics in self.agent_performance.items()
            },
            'system_health': {
                'background_task_active': self._task_started,
                'current_utilization': 1.0 - (self.current_available / self.total_budget),
                'system_efficiency': self.system_metrics['system_efficiency'],
                'uptime_hours': (time.time() - self.system_metrics['uptime_start']) / 3600
            }
        }
    
    def get_attention_flow_data(self, time_window: int = 300) -> List[Dict[str, Any]]:
        """Get attention flow data for real-time monitoring"""
        
        current_time = time.time()
        cutoff_time = current_time - time_window
        
        # Get recent allocation history
        recent_allocations = [
            record for record in self.allocation_history 
            if record.get('completion_timestamp', 0) >= cutoff_time
        ]
        
        # Generate flow data points
        flow_data = []
        for record in recent_allocations[-100:]:  # Last 100 points
            flow_data.append({
                'timestamp': record.get('completion_timestamp', current_time),
                'attention_level': min(1.0, record['allocated_resources'] / 50.0),  # Normalized to 0-1
                'task_priority': min(1.0, record.get('priority', 1.0) / 2.0),  # Normalized priority
                'agent_efficiency': record.get('performance_data', {}).get('efficiency', 0.5),
                'task_type': record['task_type'],
                'success': record['success'],
                'agent_id': record['agent_id']
            })
        
        return sorted(flow_data, key=lambda x: x['timestamp'])
    
    def get_system_metrics(self) -> Dict[str, Any]:
        """Get comprehensive system metrics"""
        
        total_requests = sum(metrics.total_requests for metrics in self.agent_performance.values())
        total_successful = sum(metrics.successful_completions for metrics in self.agent_performance.values())
        total_failed = sum(metrics.failed_completions for metrics in self.agent_performance.values())
        
        efficiency_scores = [
            metrics.efficiency_score for metrics in self.agent_performance.values()
            if metrics.total_requests > 0
        ]
        avg_efficiency = np.mean(efficiency_scores) if efficiency_scores else 1.0
        
        return {
            'attention_budget': {
                'total_budget': self.total_budget,
                'current_available': self.current_available,
                'utilization_rate': 1.0 - (self.current_available / self.total_budget),
                'recovery_rate': self.recovery_rate
            },
            'system_performance': {
                'total_requests': total_requests,
                'successful_completions': total_successful,
                'failed_completions': total_failed,
                'success_rate': total_successful / max(1, total_successful + total_failed),
                'average_efficiency': avg_efficiency,
                'active_allocations': len(self.active_allocations),
                'pending_requests': len(self.pending_requests),
                'system_efficiency': self.system_metrics['system_efficiency']
            },
            'agent_performance': {
                agent_id: {
                    'total_requests': metrics.total_requests,
                    'success_rate': metrics.successful_completions / max(1, metrics.total_requests),
                    'efficiency_score': metrics.efficiency_score,
                    'reliability_score': metrics.reliability_score,
                    'average_duration': metrics.average_duration,
                    'total_attention_consumed': metrics.total_attention_consumed,
                    'current_load': self._calculate_agent_load(agent_id),
                    'specializations': dict(metrics.specialization_scores)
                }
                for agent_id, metrics in self.agent_performance.items()
            },
            'task_distribution': self._calculate_task_distribution(),
            'background_task_status': 'running' if self._task_started else 'not_started'
        }
    
    def _calculate_task_distribution(self) -> Dict[str, int]:
        """Calculate distribution of tasks across types"""
        distribution = defaultdict(int)
        
        for record in self.allocation_history:
            distribution[record['task_type']] += 1
        
        return dict(distribution)
    
    def _calculate_recent_success_rate(self) -> float:
        """Calculate recent allocation success rate"""
        recent_count = 50
        recent_records = list(self.allocation_history)[-recent_count:]
        
        if not recent_records:
            return 1.0
        
        successful = sum(1 for record in recent_records if record['success'])
        return successful / len(recent_records)
    
    def get_attention_insights(self) -> Dict[str, Any]:
        """Generate comprehensive insights about attention usage patterns"""
        
        if not self.allocation_history:
            return {"message": "No allocation history available", "insights": []}
        
        recent_records = list(self.allocation_history)[-500:]  # More data for better insights
        
        # Success rate analysis
        total_tasks = len(recent_records)
        successful_tasks = sum(1 for r in recent_records if r['success'])
        success_rate = successful_tasks / total_tasks if total_tasks > 0 else 0
        
        # Efficiency analysis
        efficiency_scores = [
            r.get('performance_data', {}).get('efficiency', 0.5) 
            for r in recent_records 
            if 'performance_data' in r
        ]
        avg_efficiency = np.mean(efficiency_scores) if efficiency_scores else 0.5
        
        # Agent workload analysis
        agent_workloads = defaultdict(int)
        agent_success_rates = defaultdict(lambda: {'success': 0, 'total': 0})
        
        for record in recent_records:
            agent_id = record['agent_id']
            agent_workloads[agent_id] += 1
            
            agent_success_rates[agent_id]['total'] += 1
            if record['success']:
                agent_success_rates[agent_id]['success'] += 1
        
        # Task type analysis
        task_type_performance = defaultdict(lambda: {'success': 0, 'total': 0, 'avg_duration': 0.0})
        for record in recent_records:
            task_type = record['task_type']
            task_perf = task_type_performance[task_type]
            task_perf['total'] += 1
            if record['success']:
                task_perf['success'] += 1
            
            current_avg = task_perf['avg_duration']
            task_perf['avg_duration'] = ((current_avg * (task_perf['total'] - 1)) + record.get('actual_duration', 0)) / task_perf['total']
        
        # Generate insights
        insights = []
        
        if success_rate > 0.9:
            insights.append("Excellent system performance with >90% success rate")
        elif success_rate < 0.7:
            insights.append("System performance needs improvement - success rate below 70%")
        
        if avg_efficiency > 0.8:
            insights.append("High agent efficiency detected - consider increasing task complexity")
        elif avg_efficiency < 0.6:
            insights.append("Low agent efficiency - review task allocation strategy")
        
        # Top performing agent
        best_agent = None
        best_success_rate = 0
        for agent_id, stats in agent_success_rates.items():
            if stats['total'] >= 5:  # Minimum sample size
                agent_success_rate = stats['success'] / stats['total']
                if agent_success_rate > best_success_rate:
                    best_success_rate = agent_success_rate
                    best_agent = agent_id
        
        if best_agent:
            insights.append(f"Top performing agent: {best_agent} ({best_success_rate:.1%} success rate)")
        
        # System recommendations
        recommendations = []
        
        current_utilization = 1.0 - (self.current_available / self.total_budget)
        if current_utilization > 0.9:
            recommendations.append("Consider increasing attention budget - system running at >90% utilization")
        elif current_utilization < 0.3:
            recommendations.append("Attention budget may be oversized - system utilization <30%")
        
        if len(self.pending_requests) > 5:
            recommendations.append("High number of pending requests - consider optimizing allocation strategy")
        
        return {
            'success_rate': success_rate,
            'average_efficiency': avg_efficiency,
            'total_tasks_analyzed': total_tasks,
            'agent_workload_distribution': dict(agent_workloads),
            'agent_success_rates': {
                agent_id: stats['success'] / stats['total'] if stats['total'] > 0 else 0
                for agent_id, stats in agent_success_rates.items()
            },
            'task_type_performance': {
                task_type: {
                    'success_rate': perf['success'] / perf['total'] if perf['total'] > 0 else 0,
                    'average_duration': perf['avg_duration'],
                    'total_executions': perf['total']
                }
                for task_type, perf in task_type_performance.items()
            },
            'most_active_agent': max(agent_workloads.items(), key=lambda x: x[1])[0] if agent_workloads else None,
            'best_performing_agent': best_agent,
            'task_type_costs': {k.value: v for k, v in self.base_task_costs.items()},
            'current_system_load': current_utilization,
            'background_task_active': self._task_started,
            'pending_requests_count': len(self.pending_requests),
            'insights': insights,
            'recommendations': recommendations
        }
    
    def optimize_attention_allocation(self):
        """Dynamically optimize attention allocation based on performance history"""
        asyncio.create_task(self._optimize_system_performance())
    
    def cleanup(self):
        """Clean up resources and stop background tasks"""
        logger.info("Cleaning up Attention Economics Manager...")
        
        # Signal shutdown
        self._shutdown_event.set()
        
        # Cancel background task
        if self._background_task and not self._background_task.done():
            self._background_task.cancel()
            logger.debug("Background task cancelled")
        
        # Shutdown thread pool
        self._thread_pool.shutdown(wait=True)
        
        logger.info("Attention Economics Manager cleanup completed")

    def __del__(self):
        """Destructor to ensure cleanup"""
        try:
            self.cleanup()
        except:
            pass  # Ignore cleanup errors during destruction
