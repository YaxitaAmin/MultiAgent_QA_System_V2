"""
Fully Dynamic Planner Agent - Zero Hardcoded QA Tasks
Uses LLM Interface as heart content for any QA scenario
"""

import asyncio
import time
import json
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field, asdict
from loguru import logger

from .base_agents import BaseQAAgent, MessageType, AgentCapability
from core.llm_interface import EnhancedLLMInterface, TaskType, LLMResponse
from core.attention_economics import AttentionEconomicsManager, AttentionTaskType
from core.pattern_recognition import EnhancedPatternRecognitionEngine
from core.complexity_manager import DynamicTaskComplexityManager
from core.knowledge_hub import UniversalKnowledgeHub
from core.logger import log_event

@dataclass
class QASubgoal:
    """Dynamic QA subgoal - all content from LLM"""
    id: str
    description: str
    action_type: str
    target_element: Optional[str] = None
    expected_outcome: str = ""
    dependencies: List[str] = field(default_factory=list)
    priority: int = 1
    estimated_duration: float = 3.0
    confidence: float = 0.8
    context_requirements: Dict[str, Any] = field(default_factory=dict)
    verification_criteria: List[str] = field(default_factory=list)
    fallback_strategies: List[str] = field(default_factory=list)
    status: str = "pending"
    llm_reasoning: str = ""

@dataclass
class PlanningResult:
    """LLM-generated planning result"""
    subgoals: List[QASubgoal]
    planning_strategy: str
    complexity_assessment: str
    success_probability: float
    estimated_total_time: float
    risk_factors: List[str]
    contingency_plans: Dict[str, List[QASubgoal]]
    llm_reasoning: str
    confidence_score: float
    provider_used: str = ""

class FullyDynamicPlannerAgent(BaseQAAgent):
    """
    Fully Dynamic Planner Agent using LLM Interface
    Zero hardcoded QA tasks - handles any QA scenario through pure LLM intelligence
    """
    
    def __init__(self,
                 attention_manager: AttentionEconomicsManager,
                 llm_interface: EnhancedLLMInterface,
                 pattern_recognizer: EnhancedPatternRecognitionEngine,
                 complexity_manager: DynamicTaskComplexityManager,
                 knowledge_hub: UniversalKnowledgeHub,
                 agent_name: str = "FullyDynamicPlannerAgent"):
        
        super().__init__(agent_name=agent_name)
        
        self.attention_manager = attention_manager
        self.llm_interface = llm_interface
        self.pattern_recognizer = pattern_recognizer
        self.complexity_manager = complexity_manager
        self.knowledge_hub = knowledge_hub
        
        self.capabilities = [
            AgentCapability.PLANNING,
            AgentCapability.ANALYSIS,
            AgentCapability.LEARNING
        ]
        
        # Pure LLM-driven learning
        self.planning_history: List[Dict[str, Any]] = []
        self.llm_insights: Dict[str, Any] = {}
        
        # Performance tracking
        self.planning_metrics = {
            'total_plans': 0,
            'successful_plans': 0,
            'average_planning_time': 0.0,
            'llm_provider_performance': {},
            'learning_evolution': 0
        }
        
        logger.info(f"Dynamic Planner Agent initialized: {agent_name}")
    
    async def create_comprehensive_plan(self, 
                                      goal: str, 
                                      context: Dict[str, Any] = None) -> PlanningResult:
        """Create comprehensive plan using pure LLM intelligence"""
        
        planning_start = time.time()
        context = context or {}
        
        logger.info(f"Creating LLM-driven plan for: {goal}")
        
        # Request attention allocation
        success, attention_cost = self.attention_manager.allocate_attention(
            self.agent_id, AttentionTaskType.COMPLEX_ANALYSIS, {'goal': goal}
        )
        
        if not success:
            logger.warning("Insufficient attention budget for planning")
            return await self._create_emergency_llm_plan(goal, context)
        
        try:
            # Phase 1: LLM analyzes unknown task
            task_analysis = await self._llm_analyze_task(goal, context)
            
            # Phase 2: LLM discovers relevant patterns
            pattern_insights = await self._llm_discover_patterns(goal, task_analysis)
            
            # Phase 3: LLM creates strategic approach
            strategic_plan = await self._llm_create_strategy(goal, task_analysis, pattern_insights)
            
            # Phase 4: LLM generates detailed execution plan
            detailed_plan = await self._llm_generate_detailed_plan(goal, strategic_plan)
            
            # Phase 5: LLM validates and optimizes
            final_plan = await self._llm_validate_plan(detailed_plan, task_analysis)
            
            # Complete planning
            planning_time = time.time() - planning_start
            await self._learn_from_llm_planning(goal, final_plan, planning_time)
            
            self.attention_manager.complete_task(
                self.agent_id, AttentionTaskType.COMPLEX_ANALYSIS,
                success=True, actual_time=planning_time
            )
            
            logger.info(f"LLM plan completed: {len(final_plan.subgoals)} subgoals, {planning_time:.2f}s")
            return final_plan
            
        except Exception as e:
            planning_time = time.time() - planning_start
            logger.error(f"LLM planning failed: {e}")
            
            self.attention_manager.complete_task(
                self.agent_id, AttentionTaskType.COMPLEX_ANALYSIS,
                success=False, actual_time=planning_time
            )
            
            return await self._create_emergency_llm_plan(goal, context)
    
    async def _llm_analyze_task(self, goal: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Use LLM to analyze completely unknown QA task"""
        
        analysis_prompt = f"""Analyze this QA task completely from scratch. Do not make assumptions about what type of app or system this is for.

QA TASK: {goal}
CONTEXT: {json.dumps(context, indent=2)}

Your job is to understand:
1. What exactly needs to be tested or accomplished
2. What domain/application this might involve
3. What complexity factors are present
4. What capabilities will be required

Provide your analysis in JSON format:
{{
    "task_understanding": {{
        "primary_goal": "Main objective in clear terms",
        "secondary_goals": ["Any additional objectives"],
        "domain_assessment": "What type of system/app this likely involves",
        "user_journey": "User perspective of this task"
    }},
    "complexity_analysis": {{
        "ui_complexity": "simple|moderate|complex|very_complex",
        "logic_complexity": "simple|moderate|complex|very_complex",
        "integration_complexity": "simple|moderate|complex|very_complex",
        "overall_complexity": "simple|moderate|complex|very_complex"
    }},
    "required_capabilities": [
        "List specific testing capabilities needed"
    ],
    "potential_challenges": [
        "Challenges you foresee"
    ],
    "success_criteria": [
        "How to determine if task succeeded"
    ],
    "risk_factors": {{
        "high_risk_areas": ["Areas most likely to fail"],
        "mitigation_approaches": ["How to reduce risks"]
    }},
    "confidence_assessment": 0.0-1.0
}}

Analyze this unknown task:"""

        response = await self.llm_interface.generate_response_async(
            prompt=analysis_prompt,
            task_type=TaskType.ANALYSIS,
            agent_id=self.agent_id,
            context=context,
            require_json_response=True,
            temperature=0.1
        )
        
        return self._parse_llm_json_response(response, "task_analysis")
    
    async def _llm_discover_patterns(self, goal: str, task_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Use LLM to discover relevant patterns from planning history"""
        
        discovery_prompt = f"""Analyze planning history to discover patterns relevant to this new task.

CURRENT TASK: {goal}
TASK ANALYSIS: {json.dumps(task_analysis, indent=2)}
PLANNING HISTORY: {json.dumps(self.planning_history[-15:], indent=2)}

Discover relevant patterns, but only if genuine connections exist. Do not force patterns.

{{
    "pattern_analysis": {{
        "relevant_patterns": [
            {{
                "pattern_type": "workflow|ui_interaction|verification|error_handling",
                "description": "What pattern you found",
                "relevance_score": 0.0-1.0,
                "adaptation_strategy": "How to adapt this pattern"
            }}
        ],
        "novel_aspects": [
            "What is completely new about this task"
        ],
        "learning_opportunities": [
            "What new insights this task could provide"
        ]
    }},
    "historical_insights": {{
        "similar_task_count": 0,
        "success_patterns": ["Patterns from successful tasks"],
        "failure_patterns": ["Patterns from failed tasks"]
    }},
    "pattern_confidence": 0.0-1.0
}}

Discover patterns:"""

        response = await self.llm_interface.generate_response_async(
            prompt=discovery_prompt,
            task_type=TaskType.RESEARCH,
            agent_id=self.agent_id,
            context={"goal": goal, "task_analysis": task_analysis},
            require_json_response=True,
            research_mode=True,
            temperature=0.15
        )
        
        return self._parse_llm_json_response(response, "pattern_discovery")
    
    async def _llm_create_strategy(self, goal: str, task_analysis: Dict[str, Any], patterns: Dict[str, Any]) -> Dict[str, Any]:
        """Use LLM to create strategic testing approach"""
        
        strategy_prompt = f"""Create a strategic approach for this QA task based on your analysis.

TASK: {goal}
ANALYSIS: {json.dumps(task_analysis, indent=2)}
PATTERNS: {json.dumps(patterns, indent=2)}

Think like a senior QA engineer planning this test. Consider real-world constraints and challenges.

{{
    "strategic_approach": {{
        "overall_strategy": "High-level testing approach",
        "execution_phases": [
            {{
                "phase_name": "Phase name",
                "objective": "What this phase accomplishes",
                "approach": "How to execute this phase",
                "estimated_time": "seconds as number"
            }}
        ],
        "critical_success_factors": ["What must go right"],
        "failure_prevention": ["How to prevent common failures"],
        "adaptation_strategy": "How to adapt when unexpected things happen"
    }},
    "quality_approach": {{
        "verification_strategy": "How to verify each step",
        "error_detection": "How to detect failures quickly",
        "recovery_strategy": "How to recover from errors"
    }},
    "risk_management": {{
        "primary_risks": ["Main risks identified"],
        "mitigation_strategies": ["How to mitigate each risk"]
    }},
    "innovation_opportunities": [
        "New approaches to try"
    ],
    "strategy_confidence": 0.0-1.0
}}

Create strategic approach:"""

        response = await self.llm_interface.generate_response_async(
            prompt=strategy_prompt,
            task_type=TaskType.PLANNING,
            agent_id=self.agent_id,
            context={"goal": goal, "analysis": task_analysis, "patterns": patterns},
            require_json_response=True,
            temperature=0.1
        )
        
        return self._parse_llm_json_response(response, "strategic_plan")
    
    async def _llm_generate_detailed_plan(self, goal: str, strategic_plan: Dict[str, Any]) -> PlanningResult:
        """Use LLM to generate detailed step-by-step plan"""
        
        planning_prompt = f"""Create a detailed, executable plan for this QA task.

TASK: {goal}
STRATEGIC PLAN: {json.dumps(strategic_plan, indent=2)}

Generate specific, actionable steps that can be executed by automation. Each step should be clear and measurable.

{{
    "execution_plan": {{
        "planning_approach": "Brief description of your planning method",
        "complexity_rating": "simple|moderate|complex|very_complex",
        "success_probability": 0.0-1.0,
        "total_estimated_time": "total seconds as number",
        "identified_risks": ["Specific risks for this task"],
        "detailed_steps": [
            {{
                "id": "step_1",
                "description": "Specific, actionable description of what to do",
                "action_type": "navigate|tap|type|scroll|verify|wait|analyze|check",
                "target_element": "What to interact with (null if not applicable)",
                "expected_result": "What should happen after this step",
                "priority": 1-5,
                "estimated_seconds": "time as number",
                "confidence": 0.0-1.0,
                "prerequisites": {{"any": "requirements for this step"}},
                "verification_method": ["How to verify this step worked"],
                "fallback_options": ["What to do if this step fails"],
                "dependencies": ["IDs of steps that must complete first"],
                "reasoning": "Why this step is necessary"
            }}
        ],
        "contingency_plans": {{
            "ui_changes": [
                {{
                    "description": "Alternative step if UI is different",
                    "action_type": "appropriate_action",
                    "confidence": 0.0-1.0
                }}
            ],
            "system_errors": [
                {{
                    "description": "Step to handle system errors",
                    "action_type": "error_recovery",
                    "confidence": 0.0-1.0
                }}
            ],
            "timeout_issues": [
                {{
                    "description": "Step to handle timeouts",
                    "action_type": "wait_and_retry",
                    "confidence": 0.0-1.0
                }}
            ]
        }},
        "quality_checkpoints": [
            {{
                "after_step": "step_id",
                "check_description": "What to verify",
                "failure_action": "What to do if check fails"
            }}
        ]
    }},
    "llm_reasoning": "Detailed explanation of your planning decisions and approach",
    "confidence_score": 0.0-1.0
}}

Generate detailed plan:"""

        response = await self.llm_interface.generate_response_async(
            prompt=planning_prompt,
            task_type=TaskType.PLANNING,
            agent_id=self.agent_id,
            context={"goal": goal, "strategy": strategic_plan},
            require_json_response=True,
            max_tokens=4000,
            temperature=0.05
        )
        
        parsed_data = self._parse_llm_json_response(response, "execution_plan")
        return self._convert_to_planning_result(parsed_data, goal, response.provider)
    
    async def _llm_validate_plan(self, plan: PlanningResult, task_analysis: Dict[str, Any]) -> PlanningResult:
        """Use LLM to validate and optimize the generated plan"""
        
        validation_prompt = f"""Review and optimize this execution plan for real-world robustness.

ORIGINAL TASK: {plan.subgoals[0].description if plan.subgoals else "Unknown"}
CURRENT PLAN: {asdict(plan)}
TASK ANALYSIS: {json.dumps(task_analysis, indent=2)}

Review for:
1. Missing critical steps
2. Unrealistic time estimates  
3. Insufficient error handling
4. Unclear instructions
5. Missing dependencies
6. Optimization opportunities

Provide improved plan in the same JSON structure, but enhanced for real execution challenges.

Focus on practical execution where systems behave unexpectedly.

{{
    "execution_plan": {{
        "planning_approach": "optimized approach description",
        "complexity_rating": "simple|moderate|complex|very_complex", 
        "success_probability": 0.0-1.0,
        "total_estimated_time": "optimized total seconds",
        "identified_risks": ["updated risk list"],
        "detailed_steps": [
            "optimized step array with same structure as original"
        ],
        "contingency_plans": {{
            "optimized contingency plans"
        }},
        "quality_checkpoints": [
            "enhanced quality checkpoints"
        ]
    }},
    "optimization_notes": [
        "List of optimizations made"
    ],
    "llm_reasoning": "Explanation of validation and optimization decisions",
    "confidence_score": 0.0-1.0
}}

Optimize the plan:"""

        response = await self.llm_interface.generate_response_async(
            prompt=validation_prompt,
            task_type=TaskType.ANALYSIS,
            agent_id=self.agent_id,
            context={"original_plan": asdict(plan), "task_analysis": task_analysis},
            require_json_response=True,
            max_tokens=4000,
            temperature=0.02
        )
        
        optimized_data = self._parse_llm_json_response(response, "optimized_plan")
        
        if optimized_data and optimized_data.get('execution_plan'):
            optimized_plan = self._convert_to_planning_result(optimized_data, "optimized", response.provider)
            return optimized_plan if optimized_plan.subgoals else plan
        
        return plan
    
    def _convert_to_planning_result(self, parsed_data: Dict[str, Any], goal: str, provider: str) -> PlanningResult:
        """Convert LLM response to PlanningResult structure"""
        
        plan_data = parsed_data.get('execution_plan', parsed_data)
        
        # Create subgoals from LLM data
        subgoals = []
        for step_data in plan_data.get('detailed_steps', []):
            subgoal = QASubgoal(
                id=str(step_data.get('id', len(subgoals) + 1)),
                description=step_data.get('description', ''),
                action_type=step_data.get('action_type', 'tap'),
                target_element=step_data.get('target_element'),
                expected_outcome=step_data.get('expected_result', ''),
                priority=int(step_data.get('priority', 1)),
                estimated_duration=float(step_data.get('estimated_seconds', 3.0)),
                confidence=float(step_data.get('confidence', 0.8)),
                context_requirements=step_data.get('prerequisites', {}),
                verification_criteria=step_data.get('verification_method', []),
                fallback_strategies=step_data.get('fallback_options', []),
                dependencies=step_data.get('dependencies', []),
                llm_reasoning=step_data.get('reasoning', '')
            )
            subgoals.append(subgoal)
        
        # Create contingency plans
        contingency_plans = {}
        for scenario, contingency_steps in plan_data.get('contingency_plans', {}).items():
            contingency_subgoals = []
            for step_data in contingency_steps:
                if isinstance(step_data, dict):
                    contingency_subgoal = QASubgoal(
                        id=f"cont_{len(contingency_subgoals) + 1}",
                        description=step_data.get('description', ''),
                        action_type=step_data.get('action_type', 'tap'),
                        confidence=float(step_data.get('confidence', 0.6))
                    )
                    contingency_subgoals.append(contingency_subgoal)
            contingency_plans[scenario] = contingency_subgoals
        
        return PlanningResult(
            subgoals=subgoals,
            planning_strategy=plan_data.get('planning_approach', 'LLM-generated plan'),
            complexity_assessment=plan_data.get('complexity_rating', 'moderate'),
            success_probability=float(plan_data.get('success_probability', 0.7)),
            estimated_total_time=float(plan_data.get('total_estimated_time', sum(sg.estimated_duration for sg in subgoals))),
            risk_factors=plan_data.get('identified_risks', []),
            contingency_plans=contingency_plans,
            llm_reasoning=parsed_data.get('llm_reasoning', ''),
            confidence_score=float(parsed_data.get('confidence_score', 0.7)),
            provider_used=provider
        )
    
    async def _create_emergency_llm_plan(self, goal: str, context: Dict[str, Any]) -> PlanningResult:
        """Create emergency plan when main LLM planning fails"""
        
        emergency_prompt = f"""EMERGENCY: Create minimal executable plan for: {goal}

Context: {json.dumps(context, indent=2)}

Provide basic but functional plan in JSON:
{{
    "execution_plan": {{
        "planning_approach": "emergency planning",
        "complexity_rating": "moderate",
        "success_probability": 0.5,
        "total_estimated_time": 15,
        "detailed_steps": [
            {{
                "id": "emergency_1",
                "description": "emergency action description",
                "action_type": "analyze",
                "confidence": 0.5,
                "estimated_seconds": 15,
                "reasoning": "emergency fallback"
            }}
        ]
    }},
    "llm_reasoning": "Emergency planning due to system constraints",
    "confidence_score": 0.4
}}"""

        try:
            response = await self.llm_interface.generate_response_async(
                prompt=emergency_prompt,
                task_type=TaskType.PLANNING,
                agent_id=self.agent_id,
                context=context,
                require_json_response=True,
                temperature=0.3
            )
            
            parsed_data = self._parse_llm_json_response(response, "emergency_plan")
            return self._convert_to_planning_result(parsed_data, goal, response.provider)
        except:
            # Ultimate fallback
            subgoal = QASubgoal(
                "1",
                f"Analyze and execute: {goal}",
                "analyze",
                estimated_duration=10.0,
                confidence=0.3,
                llm_reasoning="Ultimate fallback - system analysis required"
            )
            
            return PlanningResult(
                subgoals=[subgoal],
                planning_strategy="Ultimate fallback",
                complexity_assessment="unknown",
                success_probability=0.3,
                estimated_total_time=10.0,
                risk_factors=["Emergency planning mode"],
                contingency_plans={},
                llm_reasoning="Ultimate fallback due to all planning failures",
                confidence_score=0.3,
                provider_used="emergency"
            )
    
    def _parse_llm_json_response(self, response: LLMResponse, context: str) -> Dict[str, Any]:
        """Parse JSON response from LLM with error handling"""
        
        if not response.success:
            logger.error(f"LLM response failed for {context}: {response.content}")
            return {}
        
        try:
            # Extract JSON from response content
            content = response.content.strip()
            
            # Find JSON boundaries
            start_idx = content.find('{')
            end_idx = content.rfind('}') + 1
            
            if start_idx == -1 or end_idx <= start_idx:
                logger.error(f"No JSON found in LLM response for {context}")
                return {}
            
            json_str = content[start_idx:end_idx]
            return json.loads(json_str)
            
        except json.JSONDecodeError as e:
            logger.error(f"JSON parsing failed for {context}: {e}")
            return {}
        except Exception as e:
            logger.error(f"LLM response parsing failed for {context}: {e}")
            return {}
    
    async def _learn_from_llm_planning(self, goal: str, plan: PlanningResult, planning_time: float):
        """Learn from LLM planning insights for future improvement"""
        
        learning_record = {
            'timestamp': time.time(),
            'goal': goal,
            'provider_used': plan.provider_used,
            'planning_time': planning_time,
            'subgoals_count': len(plan.subgoals),
            'complexity': plan.complexity_assessment,
            'confidence': plan.confidence_score,
            'success_probability': plan.success_probability,
            'llm_reasoning': plan.llm_reasoning,
            'risk_factors': plan.risk_factors
        }
        
        self.planning_history.append(learning_record)
        
        # Update metrics
        self.planning_metrics['total_plans'] += 1
        
        current_avg = self.planning_metrics['average_planning_time']
        total_plans = self.planning_metrics['total_plans']
        self.planning_metrics['average_planning_time'] = (
            current_avg * (total_plans - 1) + planning_time
        ) / total_plans
        
        # Track provider performance
        provider = plan.provider_used
        if provider not in self.planning_metrics['llm_provider_performance']:
            self.planning_metrics['llm_provider_performance'][provider] = {
                'usage_count': 0,
                'avg_confidence': 0.0,
                'avg_time': 0.0
            }
        
        provider_stats = self.planning_metrics['llm_provider_performance'][provider]
        provider_stats['usage_count'] += 1
        provider_stats['avg_confidence'] = (
            provider_stats['avg_confidence'] * (provider_stats['usage_count'] - 1) + plan.confidence_score
        ) / provider_stats['usage_count']
        provider_stats['avg_time'] = (
            provider_stats['avg_time'] * (provider_stats['usage_count'] - 1) + planning_time
        ) / provider_stats['usage_count']
        
        # Evolution tracking
        self.planning_metrics['learning_evolution'] = len(self.planning_history)
        
        logger.debug(f"LLM learning captured for: {goal[:50]}")
    
    async def handle_message(self, message: Dict[str, Any]) -> None:
        """Handle inter-agent messages"""
        
        if message.get("type") == MessageType.PLAN_REQUEST:
            goal = message["content"]["goal"]
            context = message["content"].get("context", {})
            
            plan = await self.create_comprehensive_plan(goal, context)
            
            response = {
                "type": MessageType.PLAN_RESPONSE,
                "content": {
                    "goal": goal,
                    "planning_result": asdict(plan),
                    "agent_id": self.agent_id
                }
            }
            
            await self.send_message(response)
            
        elif message.get("type") == MessageType.PLAN_FEEDBACK:
            await self._process_execution_feedback(message["content"])
            
        else:
            logger.warning(f"Unhandled message type: {message.get('type')}")
    
    async def _process_execution_feedback(self, feedback: Dict[str, Any]):
        """Process execution feedback to improve LLM planning"""
        
        goal = feedback.get("goal")
        success = feedback.get("success", False)
        execution_results = feedback.get("execution_results", [])
        
        feedback_prompt = f"""Analyze execution feedback to improve future planning:

ORIGINAL GOAL: {goal}
EXECUTION SUCCESS: {success}
EXECUTION RESULTS: {json.dumps(execution_results, indent=2)}

What insights can improve future planning? Provide analysis in JSON:

{{
    "execution_analysis": {{
        "success_factors": ["What contributed to success/failure"],
        "planning_accuracy": "How accurate was the original plan",
        "unexpected_challenges": ["Challenges not anticipated in planning"]
    }},
    "improvement_insights": {{
        "planning_adjustments": ["How to plan better for similar tasks"],
        "risk_assessment_improvements": ["Better risk identification"],
        "time_estimation_adjustments": ["Time estimation improvements"]
    }},
    "pattern_insights": {{
        "new_patterns_discovered": ["Patterns learned from this execution"],
        "pattern_validation": ["Existing patterns confirmed or refuted"]
    }},
    "future_recommendations": [
        "Specific recommendations for future similar tasks"
    ],
    "confidence_in_analysis": 0.0-1.0
}}

Analyze feedback:"""

        try:
            response = await self.llm_interface.generate_response_async(
                prompt=feedback_prompt,
                task_type=TaskType.ANALYSIS,
                agent_id=self.agent_id,
                context={"goal": goal, "feedback": feedback},
                require_json_response=True,
                research_mode=True,
                temperature=0.15
            )
            
            insights = self._parse_llm_json_response(response, "feedback_analysis")
            
            if insights:
                self.llm_insights[goal] = {
                    'timestamp': time.time(),
                    'success': success,
                    'insights': insights,
                    'provider': response.provider
                }
                
                if success:
                    self.planning_metrics['successful_plans'] += 1
                
                logger.info(f"LLM feedback analysis completed for: {goal}")
            
        except Exception as e:
            logger.error(f"LLM feedback analysis failed: {e}")
    
    def get_performance_metrics(self) -> Dict[str, Any]:
        """Get comprehensive performance metrics"""
        
        total_plans = self.planning_metrics['total_plans']
        if total_plans == 0:
            return {"total_plans": 0, "message": "No plans created yet"}
        
        success_rate = self.planning_metrics['successful_plans'] / total_plans
        
        return {
            "total_plans": total_plans,
            "success_rate": success_rate,
            "average_planning_time": self.planning_metrics['average_planning_time'],
            "llm_provider_performance": self.planning_metrics['llm_provider_performance'],
            "learning_evolution": self.planning_metrics['learning_evolution'],
            "llm_insights_count": len(self.llm_insights),
            "planning_history_size": len(self.planning_history)
        }
