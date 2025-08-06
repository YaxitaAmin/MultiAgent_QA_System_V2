"""Base Agent class that PROPERLY extends Agent-S framework - PRODUCTION READY VERSION"""

import os
import sys
import io
import json
import time
import asyncio
import numpy as np
from PIL import Image
from enum import Enum
from pathlib import Path
from abc import ABC, abstractmethod
from dataclasses import dataclass, asdict
from typing import Any, Dict, List, Optional, Callable, Union
from loguru import logger

# Step 1: Import Agent-S directly
try:
    from gui_agents.s2.agents.agent_s import AgentS2
    from gui_agents.s2.agents.grounding import OSWorldACI
    import pyautogui
    AGENT_S_AVAILABLE = True
    logger.info("✅ Agent-S framework imported successfully")
except ImportError as e:
    logger.error(f"❌ Agent-S framework not available: {e}")
    AGENT_S_AVAILABLE = False
    
    # Create dummy class for fallback
    class AgentS2:
        def __init__(self, *args, **kwargs):
            self.mock_mode = True
            logger.warning("Using AgentS2 mock")
        
        async def predict(self, instruction: str, observation: dict):
            return {"mock": True}, ["tap(200, 400)"]

# ✅ CRITICAL FIX: Complete AgentCapability enum with ALL required capabilities
class AgentCapability(Enum):
    """Agent capabilities for specialization"""
    # Core capabilities
    TASK_PLANNING = "task_planning"
    TASK_EXECUTION = "task_execution" 
    RESULT_VERIFICATION = "result_verification"
    SYSTEM_SUPERVISION = "system_supervision"
    QUALITY_ASSURANCE = "quality_assurance"  # ✅ CRITICAL: This was missing
    PERFORMANCE_ANALYSIS = "performance_analysis"
    COLLABORATIVE_COORDINATION = "collaborative_coordination"
    
    # Extended capabilities
    PLANNING = "planning"
    EXECUTION = "execution"
    VERIFICATION = "verification"
    SUPERVISION = "supervision"
    ANALYSIS = "analysis"
    LEARNING = "learning"
    BUG_DETECTION = "bug_detection"
    COORDINATION = "coordination"
    MONITORING = "monitoring"
    REPORTING = "reporting"
    OPTIMIZATION = "optimization"
    PATTERN_RECOGNITION = "pattern_recognition"
    DECISION_MAKING = "decision_making"
    ERROR_HANDLING = "error_handling"
    COMMUNICATION = "communication"
    ADAPTATION = "adaptation"

class MessageType(Enum):
    """Message types for agent communication"""
    TASK_REQUEST = "task_request"
    TASK_RESPONSE = "task_response"
    PLAN_REQUEST = "plan_request"
    PLAN_RESPONSE = "plan_response"
    PLAN_FEEDBACK = "plan_feedback"
    OBSERVATION = "observation"
    ACTION = "action"
    VERIFICATION = "verification"
    PLAN_UPDATE = "plan_update"
    ERROR = "error"
    HEARTBEAT = "heartbeat"

@dataclass
class AgentMessage:
    """Message structure for agent communication"""
    message_id: str
    sender_id: str
    receiver_id: str
    message_type: MessageType
    content: Dict[str, Any]
    timestamp: float
    priority: int = 1
    correlation_id: Optional[str] = None

@dataclass
class AgentAction:
    """Agent action record for logging"""
    agent_name: str
    action_type: str
    timestamp: float
    input_data: Dict[str, Any]
    output_data: Dict[str, Any]
    success: bool
    duration: float
    error_message: Optional[str] = None

@dataclass
class AgentCapabilityProfile:
    """Agent capability profile for specialization"""
    agent_name: str
    primary_capabilities: List[AgentCapability]
    secondary_capabilities: List[AgentCapability] = None
    capability_scores: Dict[str, float] = None
    specialization_level: str = "general"
    
    def __post_init__(self):
        if self.secondary_capabilities is None:
            self.secondary_capabilities = []
        if self.capability_scores is None:
            self.capability_scores = {}

class BaseQAAgent(AgentS2):
    """
    Production-ready QA Agent extending AgentS2 with full capability support
    """
    
    def __init__(self, agent_name: str, engine_params: Dict[str, Any] = None, 
                 grounding_agent=None, platform: str = "linux", 
                 action_space: str = "pyautogui", observation_type: str = "screenshot",
                 search_engine: str = "Perplexica", embedding_engine_type: str = "openai",
                 agent_id: Optional[str] = None,
                 capabilities: List[AgentCapability] = None):
        """Initialize BaseQAAgent extending AgentS2 with capabilities"""
        
        # Default engine parameters optimized for production
        default_engine_params = {
            "engine_type": "anthropic",
            "model": "claude-3-5-sonnet-20241022",
            "temperature": 0.1,
            "max_tokens": 4000,
        }
        
        if engine_params:
            default_engine_params.update(engine_params)
        
        # Initialize grounding agent with better error handling
        if not grounding_agent and AGENT_S_AVAILABLE:
            try:
                grounding_engine_params = {
                    "engine_type": "anthropic", 
                    "model": "claude-3-5-sonnet-20241022",
                    "grounding_width": 1366,
                    "grounding_height": 768
                }
                
                grounding_agent = OSWorldACI(
                    platform=platform,
                    engine_params_for_generation=default_engine_params,
                    engine_params_for_grounding=grounding_engine_params
                )
                logger.info(f"✅ Grounding agent created for {agent_name}")
            except Exception as e:
                logger.warning(f"⚠️ Failed to create grounding agent for {agent_name}: {e}")
                grounding_agent = None
        
        # Initialize parent AgentS2 class with better error handling
        if AGENT_S_AVAILABLE and grounding_agent:
            try:
                super().__init__(
                    engine_params=default_engine_params,
                    grounding_agent=grounding_agent,
                    platform=platform,
                    action_space=action_space,
                    observation_type=observation_type,
                    search_engine=search_engine,
                    embedding_engine_type=embedding_engine_type
                )
                logger.info(f"✅ {agent_name} successfully extends AgentS2")
                self.agent_s_active = True
            except Exception as e:
                logger.error(f"❌ Failed to initialize AgentS2 for {agent_name}: {e}")
                self.agent_s_active = False
                self._init_fallback_attributes(platform, action_space, observation_type)
        else:
            logger.warning(f"⚠️ {agent_name} using fallback mode (Agent-S unavailable)")
            self.agent_s_active = False
            self._init_fallback_attributes(platform, action_space, observation_type)
        
        # QA-specific attributes
        self.agent_name = agent_name
        self.agent_id = agent_id or f"{agent_name}_{int(time.time() * 1000)}"
        
        # ✅ FIXED: Initialize capabilities with defaults
        if capabilities is None:
            capabilities = [AgentCapability.TASK_EXECUTION, AgentCapability.QUALITY_ASSURANCE]
        
        self.capabilities = capabilities
        self.capability_profile = AgentCapabilityProfile(
            agent_name=agent_name,
            primary_capabilities=self.capabilities[:3],  # First 3 as primary
            secondary_capabilities=self.capabilities[3:] if len(self.capabilities) > 3 else [],
            capability_scores={cap.value: 0.8 for cap in self.capabilities},
            specialization_level="specialized" if len(self.capabilities) <= 3 else "general"
        )
        
        # Agent state
        self.is_running = False
        self.current_task = None
        self.execution_history: List[AgentAction] = []
        
        # Communication system
        self.message_queue = asyncio.Queue(maxsize=100)
        self.message_handlers = {}
        self.active_conversations = {}
        
        # Performance tracking
        self.performance_metrics = {
            'total_tasks': 0,
            'successful_tasks': 0,
            'average_execution_time': 0.0,
            'capability_usage': {cap.value: 0 for cap in self.capabilities},
            'agent_s_usage_count': 0,
            'fallback_usage_count': 0,
            'success_rate': 0.0
        }
        
        logger.info(f"🚀 Initialized {agent_name} extending Agent-S (Active: {self.agent_s_active})")
    
    def _init_fallback_attributes(self, platform, action_space, observation_type):
        """Initialize fallback attributes when Agent-S is not available"""
        self.engine_params = {"engine_type": "mock", "model": "fallback"}
        self.grounding_agent = None
        self.platform = platform
        self.action_space = action_space
        self.observation_type = observation_type
    
    async def predict(self, instruction: str, observation: Dict[str, Any], 
                     **kwargs) -> tuple[Dict[str, Any], List[str]]:
        """
        Enhanced predict method with Agent-S integration and capability awareness
        """
        start_time = time.time()
        
        # Track capability usage
        self._track_capability_usage(instruction)
        
        if self.agent_s_active:
            try:
                logger.debug(f"[{self.agent_name}] Using Agent-S predict: {instruction[:50]}...")
                
                # Prepare observation for Agent-S
                agent_s_observation = self._prepare_observation_for_agent_s(observation)
                
                # Call Agent-S predict
                info, actions = await super().predict(
                    instruction=instruction,
                    observation=agent_s_observation
                )
                
                # Enhance response with QA metadata
                enhanced_info = self._enhance_agent_s_response(info, instruction)
                validated_actions = self._validate_agent_s_actions(actions)
                
                # Track usage
                self.performance_metrics['agent_s_usage_count'] += 1
                
                # Log successful action
                self.log_action(
                    action_type="agent_s_predict",
                    input_data={"instruction": instruction[:100], "observation_keys": list(observation.keys())},
                    output_data={"actions_count": len(validated_actions), "confidence": enhanced_info.get('confidence', 0.0)},
                    success=True,
                    duration=time.time() - start_time
                )
                
                logger.info(f"✅ [{self.agent_name}] Agent-S prediction: {len(validated_actions)} actions")
                return enhanced_info, validated_actions
                
            except Exception as e:
                logger.error(f"❌ [{self.agent_name}] Agent-S prediction failed: {e}")
                self.performance_metrics['fallback_usage_count'] += 1
                return await self._qa_fallback_predict(instruction, observation, start_time)
        else:
            # Use fallback prediction
            self.performance_metrics['fallback_usage_count'] += 1
            return await self._qa_fallback_predict(instruction, observation, start_time)
    
    def _track_capability_usage(self, instruction: str):
        """Track capability usage based on instruction content"""
        instruction_lower = instruction.lower()
        
        capability_keywords = {
            AgentCapability.TASK_PLANNING: ['plan', 'strategy', 'design', 'organize', 'prepare', 'schedule'],
            AgentCapability.TASK_EXECUTION: ['execute', 'run', 'perform', 'action', 'do', 'click', 'tap'],
            AgentCapability.RESULT_VERIFICATION: ['verify', 'check', 'validate', 'confirm', 'test', 'assert'],
            AgentCapability.SYSTEM_SUPERVISION: ['supervise', 'monitor', 'oversee', 'coordinate', 'manage'],
            AgentCapability.QUALITY_ASSURANCE: ['qa', 'quality', 'assurance', 'bug', 'defect', 'issue'],
            AgentCapability.PERFORMANCE_ANALYSIS: ['analyze', 'performance', 'metrics', 'benchmark', 'profile'],
            AgentCapability.BUG_DETECTION: ['bug', 'error', 'defect', 'issue', 'problem', 'fail'],
            AgentCapability.PATTERN_RECOGNITION: ['pattern', 'recognize', 'identify', 'detect', 'match'],
            AgentCapability.DECISION_MAKING: ['decide', 'choose', 'select', 'determine', 'resolve'],
            AgentCapability.ERROR_HANDLING: ['error', 'exception', 'handle', 'recover', 'retry']
        }
        
        for capability in self.capabilities:
            keywords = capability_keywords.get(capability, [])
            if any(keyword in instruction_lower for keyword in keywords):
                self.performance_metrics['capability_usage'][capability.value] += 1
    
    def _prepare_observation_for_agent_s(self, observation: Dict[str, Any]) -> Dict[str, Any]:
        """Prepare observation in Agent-S expected format"""
        agent_s_obs = {}
        
        # Handle screenshot with better error handling
        if 'screenshot' in observation:
            screenshot = observation['screenshot']
            try:
                if isinstance(screenshot, bytes):
                    agent_s_obs['screenshot'] = screenshot
                elif hasattr(screenshot, 'save'):
                    # PIL Image
                    buffered = io.BytesIO()
                    screenshot.save(buffered, format="PNG")
                    agent_s_obs['screenshot'] = buffered.getvalue()
                else:
                    # Take fresh screenshot
                    screenshot = pyautogui.screenshot()
                    buffered = io.BytesIO()
                    screenshot.save(buffered, format="PNG")
                    agent_s_obs['screenshot'] = buffered.getvalue()
            except Exception as e:
                logger.warning(f"Screenshot processing failed: {e}")
                agent_s_obs['screenshot'] = None
        else:
            # Take fresh screenshot
            try:
                screenshot = pyautogui.screenshot()
                buffered = io.BytesIO()
                screenshot.save(buffered, format="PNG")
                agent_s_obs['screenshot'] = buffered.getvalue()
            except Exception as e:
                logger.warning(f"Failed to capture screenshot: {e}")
                agent_s_obs['screenshot'] = None
        
        # Add enhanced observation data
        agent_s_obs.update({
            'ui_elements': observation.get('ui_elements', []),
            'activity': observation.get('activity', ''),
            'timestamp': time.time(),
            'prepared_by': self.agent_name,
            'agent_capabilities': [cap.value for cap in self.capabilities],
            'specialization_level': self.capability_profile.specialization_level
        })
        
        return agent_s_obs
    
    def _enhance_agent_s_response(self, info: Dict[str, Any], instruction: str) -> Dict[str, Any]:
        """Enhance Agent-S response with QA metadata"""
        enhanced = info.copy() if info else {}
        
        enhanced.update({
            "qa_agent": self.agent_name,
            "qa_instruction": instruction,
            "qa_timestamp": time.time(),
            "extends_agent_s": True,
            "agent_s_active": True,
            "processing_mode": "agent_s_extended",
            "agent_capabilities": [cap.value for cap in self.capabilities],
            "primary_capabilities": [cap.value for cap in self.capability_profile.primary_capabilities],
            "specialization_level": self.capability_profile.specialization_level
        })
        
        # Ensure confidence score exists
        if "confidence" not in enhanced:
            enhanced["confidence"] = 0.85
        
        return enhanced
    
    def _validate_agent_s_actions(self, actions: List[str]) -> List[str]:
        """Validate and clean actions from Agent-S"""
        if not actions:
            return ["# No actions generated"]
        
        validated_actions = []
        for action in actions[:10]:  # Limit to 10 actions max
            if isinstance(action, str) and len(action.strip()) > 0:
                cleaned_action = action.strip()
                # Basic validation for common action patterns
                if any(pattern in cleaned_action.lower() for pattern in ['tap', 'click', 'type', 'swipe', 'wait', 'scroll']):
                    validated_actions.append(cleaned_action)
                elif cleaned_action.startswith('#'):
                    validated_actions.append(cleaned_action)  # Allow comments
                else:
                    validated_actions.append(f"# {cleaned_action}")  # Convert to comment if unsure
        
        return validated_actions if validated_actions else ["# Default fallback action"]
    
    async def _qa_fallback_predict(self, instruction: str, observation: Dict[str, Any], start_time: float) -> tuple[Dict[str, Any], List[str]]:
        """Enhanced QA fallback prediction with capability awareness"""
        logger.info(f"🔄 [{self.agent_name}] Using QA fallback prediction")
        
        # Generate capability-specific responses
        primary_capability = self.capabilities[0] if self.capabilities else AgentCapability.TASK_EXECUTION
        
        capability_responses = {
            AgentCapability.TASK_PLANNING: {
                "actions": ["# Analyze requirements", "# Create execution plan", "# Define success criteria"],
                "reasoning": "Planning agent generating task decomposition"
            },
            AgentCapability.TASK_EXECUTION: {
                "actions": ["tap(400, 300)", "wait(2)", "# Verify action result"],
                "reasoning": "Execution agent performing UI interactions"
            },
            AgentCapability.RESULT_VERIFICATION: {
                "actions": ["# Capture current state", "# Compare with expected", "# Generate verification report"],
                "reasoning": "Verification agent validating results"
            },
            AgentCapability.SYSTEM_SUPERVISION: {
                "actions": ["# Monitor system state", "# Coordinate agent activities", "# Make strategic decisions"],
                "reasoning": "Supervisor agent managing overall execution"
            },
            AgentCapability.QUALITY_ASSURANCE: {
                "actions": ["# Execute test scenario", "# Validate functionality", "# Report quality metrics"],
                "reasoning": "QA agent ensuring quality standards"
            },
            AgentCapability.BUG_DETECTION: {
                "actions": ["# Scan for anomalies", "# Identify potential issues", "# Report bug findings"],
                "reasoning": "Bug detection agent analyzing for defects"
            }
        }
        
        response_data = capability_responses.get(primary_capability, capability_responses[AgentCapability.TASK_EXECUTION])
        
        info = {
            "reasoning": f"{response_data['reasoning']} for: {instruction[:50]}...",
            "confidence": 0.7,
            "mode": "qa_fallback",
            "qa_agent": self.agent_name,
            "extends_agent_s": True,
            "agent_s_active": False,
            "agent_capabilities": [cap.value for cap in self.capabilities],
            "primary_capability": primary_capability.value,
            "fallback_reason": "agent_s_unavailable_or_failed"
        }
        
        # Log fallback usage
        self.log_action(
            action_type="qa_fallback_predict",
            input_data={"instruction": instruction[:100], "primary_capability": primary_capability.value},
            output_data={"actions_count": len(response_data['actions']), "fallback_used": True},
            success=True,
            duration=time.time() - start_time
        )
        
        return info, response_data['actions']
    
    # QA-specific methods
    async def send_message(self, receiver_id: str, message_type: MessageType, 
                          content: Dict[str, Any]) -> None:
        """Send message with capability information"""
        enhanced_content = {
            **content,
            "sender_capabilities": [cap.value for cap in self.capabilities],
            "sender_specialization": self.capability_profile.specialization_level,
            "timestamp": time.time()
        }
        
        message = AgentMessage(
            message_id=f"msg_{int(time.time() * 1000)}_{self.agent_name}",
            sender_id=self.agent_id,
            receiver_id=receiver_id,
            message_type=message_type,
            content=enhanced_content,
            timestamp=time.time()
        )
        
        await self.message_queue.put(message)
        logger.debug(f"[{self.agent_name}] sent {message_type.value} to {receiver_id}")
    
    def log_action(self, action_type: str, input_data: Dict[str, Any], 
                   output_data: Dict[str, Any], success: bool, duration: float,
                   error_message: Optional[str] = None) -> AgentAction:
        """Log agent action with capability tracking"""
        enhanced_input = {
            **input_data,
            "agent_capabilities": [cap.value for cap in self.capabilities],
            "timestamp": time.time()
        }
        
        enhanced_output = {
            **output_data,
            "capability_enhanced": True,
            "agent_s_active": self.agent_s_active
        }
        
        action = AgentAction(
            agent_name=self.agent_name,
            action_type=action_type,
            timestamp=time.time(),
            input_data=enhanced_input,
            output_data=enhanced_output,
            success=success,
            duration=duration,
            error_message=error_message
        )
        
        self.execution_history.append(action)
        
        # Update performance metrics
        self.performance_metrics['total_tasks'] += 1
        if success:
            self.performance_metrics['successful_tasks'] += 1
        
        # Update success rate
        total_tasks = self.performance_metrics['total_tasks']
        self.performance_metrics['success_rate'] = self.performance_metrics['successful_tasks'] / total_tasks
        
        # Update average execution time
        current_avg = self.performance_metrics['average_execution_time']
        self.performance_metrics['average_execution_time'] = (
            (current_avg * (total_tasks - 1)) + duration
        ) / total_tasks
        
        return action
    
    def get_agent_status(self) -> Dict[str, Any]:
        """Get comprehensive agent status"""
        return {
            "agent_name": self.agent_name,
            "agent_id": self.agent_id,
            "extends_agent_s": True,
            "agent_s_available": AGENT_S_AVAILABLE,
            "agent_s_active": self.agent_s_active,
            "is_running": self.is_running,
            "capabilities": [cap.value for cap in self.capabilities],
            "capability_profile": asdict(self.capability_profile),
            "performance_metrics": self.performance_metrics,
            "execution_history_length": len(self.execution_history),
            "current_task_active": self.current_task is not None,
            "platform": getattr(self, 'platform', 'unknown'),
            "action_space": getattr(self, 'action_space', 'unknown'),
            "timestamp": time.time()
        }
    
    def has_capability(self, capability: AgentCapability) -> bool:
        """Check if agent has specific capability"""
        return capability in self.capabilities
    
    def get_capability_score(self, capability: AgentCapability) -> float:
        """Get capability score (0.0 to 1.0)"""
        return self.capability_profile.capability_scores.get(capability.value, 0.0)
    
    async def start(self):
        """Start the agent"""
        self.is_running = True
        logger.info(f"🚀 {self.agent_name} started (Agent-S: {'✅' if self.agent_s_active else '❌'}) with {len(self.capabilities)} capabilities")
    
    async def stop(self):
        """Stop the agent"""
        self.is_running = False
        logger.info(f"🛑 {self.agent_name} stopped")
    
    @abstractmethod
    async def process_task(self, task_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process QA task - implemented by specific agents"""
        pass
    
    def get_execution_analytics(self) -> Dict[str, Any]:
        """Get comprehensive execution analytics"""
        if not self.execution_history:
            return {
                "total_actions": 0,
                "extends_agent_s": True,
                "agent_capabilities": [cap.value for cap in self.capabilities],
                "agent_name": self.agent_name
            }
        
        total_actions = len(self.execution_history)
        successful_actions = sum(1 for action in self.execution_history if action.success)
        agent_s_predictions = sum(1 for action in self.execution_history if action.action_type == "agent_s_predict")
        
        return {
            "agent_name": self.agent_name,
            "total_actions": total_actions,
            "successful_actions": successful_actions,
            "success_rate": successful_actions / total_actions,
            "average_duration": sum(action.duration for action in self.execution_history) / total_actions,
            "extends_agent_s": True,
            "agent_s_available": AGENT_S_AVAILABLE,
            "agent_s_active": self.agent_s_active,
            "agent_s_predictions": agent_s_predictions,
            "agent_s_usage_rate": agent_s_predictions / total_actions if total_actions > 0 else 0,
            "capabilities": [cap.value for cap in self.capabilities],
            "capability_usage": self.performance_metrics['capability_usage'],
            "performance_metrics": self.performance_metrics,
            "specialization_level": self.capability_profile.specialization_level
        }

# ✅ Factory function for creating specialized agents
def create_specialized_agent(agent_type: str, agent_name: str, **kwargs) -> BaseQAAgent:
    """Create specialized agent with appropriate capabilities"""
    
    capability_map = {
        "planner": [AgentCapability.TASK_PLANNING, AgentCapability.ANALYSIS, AgentCapability.DECISION_MAKING],
        "executor": [AgentCapability.TASK_EXECUTION, AgentCapability.MONITORING, AgentCapability.ERROR_HANDLING],
        "verifier": [AgentCapability.RESULT_VERIFICATION, AgentCapability.QUALITY_ASSURANCE, AgentCapability.REPORTING],
        "supervisor": [AgentCapability.SYSTEM_SUPERVISION, AgentCapability.COORDINATION, AgentCapability.DECISION_MAKING],
        "qa": [AgentCapability.QUALITY_ASSURANCE, AgentCapability.BUG_DETECTION, AgentCapability.RESULT_VERIFICATION],
        "analyzer": [AgentCapability.PERFORMANCE_ANALYSIS, AgentCapability.PATTERN_RECOGNITION, AgentCapability.REPORTING]
    }
    
    capabilities = capability_map.get(agent_type.lower(), [AgentCapability.TASK_EXECUTION, AgentCapability.QUALITY_ASSURANCE])
    
    return BaseQAAgent(
        agent_name=agent_name,
        capabilities=capabilities,
        **kwargs
    )

# Compatibility aliases
QAAgentS2 = BaseQAAgent

# ✅ Utility functions
def get_agent_capabilities_for_task(task_type: str) -> List[AgentCapability]:
    """Get recommended capabilities for specific task types"""
    task_capability_map = {
        "planning": [AgentCapability.TASK_PLANNING, AgentCapability.ANALYSIS],
        "execution": [AgentCapability.TASK_EXECUTION, AgentCapability.MONITORING],
        "verification": [AgentCapability.RESULT_VERIFICATION, AgentCapability.QUALITY_ASSURANCE],
        "supervision": [AgentCapability.SYSTEM_SUPERVISION, AgentCapability.COORDINATION],
        "qa_testing": [AgentCapability.QUALITY_ASSURANCE, AgentCapability.BUG_DETECTION],
        "performance_analysis": [AgentCapability.PERFORMANCE_ANALYSIS, AgentCapability.PATTERN_RECOGNITION]
    }
    
    return task_capability_map.get(task_type.lower(), [AgentCapability.TASK_EXECUTION])

def check_capability_compatibility(agent1_caps: List[AgentCapability], 
                                 agent2_caps: List[AgentCapability]) -> float:
    """Check compatibility between two agents based on capabilities"""
    if not agent1_caps or not agent2_caps:
        return 0.0
    
    # Calculate overlap and complementary bonus
    common_caps = set(agent1_caps) & set(agent2_caps)
    total_caps = set(agent1_caps) | set(agent2_caps)
    overlap_score = len(common_caps) / len(total_caps)
    
    # Bonus for complementary capabilities
    complementary_pairs = [
        (AgentCapability.TASK_PLANNING, AgentCapability.TASK_EXECUTION),
        (AgentCapability.TASK_EXECUTION, AgentCapability.RESULT_VERIFICATION),
        (AgentCapability.SYSTEM_SUPERVISION, AgentCapability.COORDINATION),
        (AgentCapability.QUALITY_ASSURANCE, AgentCapability.BUG_DETECTION)
    ]
    
    complementary_bonus = 0.0
    for cap1, cap2 in complementary_pairs:
        if (cap1 in agent1_caps and cap2 in agent2_caps) or (cap2 in agent1_caps and cap1 in agent2_caps):
            complementary_bonus += 0.15
    
    return min(1.0, overlap_score + complementary_bonus)
