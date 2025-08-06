"""
Core module for Multi-Agent QA System
"""

# Import available components with fallbacks
try:
    from agents.base_agents import BaseQAAgent, MessageType
except ImportError:
    BaseQAAgent = None
    MessageType = None

try:
    from .attention_economics import AttentionEconomicsManager, AttentionTaskType
except ImportError:
    AttentionEconomicsManager = None
    AttentionTaskType = None

try:
    from .llm_interface import EnhancedLLMInterface
except ImportError:
    EnhancedLLMInterface = None

try:
    from .logger import log_event
except ImportError:
    log_event = None

try:
    from .pattern_recognition import EnhancedPatternRecognitionEngine
except ImportError:
    EnhancedPatternRecognitionEngine = None

try:
    from .complexity_manager import DynamicTaskComplexityManager
except ImportError:
    DynamicTaskComplexityManager = None

try:
    from .behavioral_learning import BehavioralLearningEngine
except ImportError:
    BehavioralLearningEngine = None

# Legacy agent imports with fallbacks
try:
    from agents.planner_agent import PlannerAgent
except ImportError:
    PlannerAgent = None

try:
    from agents.executor_agent import ExecutorAgent
except ImportError:
    ExecutorAgent = None

try:
    from agents.verifier_agent import VerifierAgent
except ImportError:
    VerifierAgent = None

try:
    from agents.supervisor_agent import SupervisorAgent
except ImportError:
    SupervisorAgent = None

try:
    from core.android_env_integration import AndroidEnvIntegration
except ImportError:
    AndroidEnvIntegration = None

try:
    from .llm_interface import LLMInterface, create_llm_interface
except ImportError:
    LLMInterface = None
    create_llm_interface = None

# Export available components
__all__ = [
    'BaseQAAgent', 'MessageType', 'AttentionEconomicsManager', 'AttentionTaskType',
    'EnhancedLLMInterface', 'log_event', 'EnhancedPatternRecognitionEngine',
    'DynamicTaskComplexityManager', 'BehavioralLearningEngine',
    'PlannerAgent', 'ExecutorAgent', 'VerifierAgent', 'SupervisorAgent',
    'AndroidEnvIntegration', 'LLMInterface', 'create_llm_interface'
]
