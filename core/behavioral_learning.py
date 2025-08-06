"""
Behavioral Learning Engine for AMAPI System
Learns from agent behaviors and execution patterns to improve performance
"""

import time
import asyncio
import json
import numpy as np
from typing import Dict, Any, List, Optional, Tuple, Set
from dataclasses import dataclass, field
from collections import defaultdict, deque
from enum import Enum
import statistics
from loguru import logger

from core import llm_interface

class BehaviorType(Enum):
    """Types of behaviors that can be learned"""
    TASK_EXECUTION = "task_execution"
    ERROR_HANDLING = "error_handling"
    ADAPTATION = "adaptation"
    COLLABORATION = "collaboration"
    DECISION_MAKING = "decision_making"
    RESOURCE_UTILIZATION = "resource_utilization"

class LearningPhase(Enum):
    """Phases of behavioral learning"""
    OBSERVATION = "observation"
    PATTERN_DETECTION = "pattern_detection"
    HYPOTHESIS_FORMATION = "hypothesis_formation"
    VALIDATION = "validation"
    INTEGRATION = "integration"

@dataclass
class BehaviorObservation:
    """Single behavior observation"""
    agent_id: str
    behavior_type: BehaviorType
    context: Dict[str, Any]
    action_taken: str
    outcome: str
    success: bool
    timestamp: float = field(default_factory=time.time)
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass
class BehaviorPattern:
    """Identified behavior pattern"""
    pattern_id: str
    behavior_type: BehaviorType
    pattern_description: str
    trigger_conditions: List[str]
    successful_actions: List[str]
    failure_actions: List[str]
    confidence_score: float
    observations_count: int
    success_rate: float
    learning_phase: LearningPhase

@dataclass
class BehaviorPrediction:
    """Behavior prediction for future scenarios"""
    predicted_action: str
    confidence: float
    reasoning: str
    alternative_actions: List[str]
    risk_factors: List[str]

class BehavioralLearningEngine:
    """
    Advanced behavioral learning engine that observes agent behaviors
    and learns optimal patterns for different scenarios
    """
    
    def __init__(self, 
                 observation_window: int = 1000,
                 pattern_confidence_threshold: float = 0.7,
                 learning_rate: float = 0.1):
        
        self.observation_window = observation_window
        self.confidence_threshold = pattern_confidence_threshold
        self.learning_rate = learning_rate
        self.llm_interface = llm_interface

        # Behavior observation storage
        self.behavior_observations = deque(maxlen=observation_window)
        self.agent_behavior_profiles: Dict[str, Dict] = defaultdict(lambda: {
            'total_observations': 0,
            'success_patterns': [],
            'failure_patterns': [],
            'adaptation_history': [],
            'specialization_areas': set(),
            'learning_velocity': 0.0
        })
        
        # Pattern recognition
        self.identified_patterns: Dict[str, BehaviorPattern] = {}
        self.pattern_evolution_history = deque(maxlen=500)
        
        # Learning insights
        self.behavioral_insights: Dict[str, Any] = {}
        self.cross_agent_patterns: Dict[str, List] = defaultdict(list)
        
        # Performance tracking
        self.learning_metrics = {
            'total_observations': 0,
            'patterns_identified': 0,
            'successful_predictions': 0,
            'total_predictions': 0,
            'learning_accuracy': 0.0
        }
        
        # Start background learning process
        asyncio.create_task(self._continuous_learning_loop())
        
        logger.info(f"Behavioral Learning Engine initialized")
    
    def observe_behavior(self, 
                        agent_id: str,
                        behavior_type: BehaviorType,
                        context: Dict[str, Any],
                        action_taken: str,
                        outcome: str,
                        success: bool,
                        metadata: Dict[str, Any] = None) -> None:
        """Record a behavior observation for learning"""
        
        observation = BehaviorObservation(
            agent_id=agent_id,
            behavior_type=behavior_type,
            context=context.copy(),
            action_taken=action_taken,
            outcome=outcome,
            success=success,
            metadata=metadata or {}
        )
        
        self.behavior_observations.append(observation)
        
        # Update agent profile
        profile = self.agent_behavior_profiles[agent_id]
        profile['total_observations'] += 1
        
        if success:
            profile['success_patterns'].append({
                'context': context,
                'action': action_taken,
                'timestamp': time.time()
            })
        else:
            profile['failure_patterns'].append({
                'context': context,
                'action': action_taken,
                'outcome': outcome,
                'timestamp': time.time()
            })
        
        # Update learning metrics
        self.learning_metrics['total_observations'] += 1
        
        logger.debug(f"Behavior observed: {agent_id} - {behavior_type.value} - Success: {success}")
    
    async def analyze_behavior_patterns(self, 
                                      agent_id: Optional[str] = None,
                                      behavior_type: Optional[BehaviorType] = None) -> Dict[str, Any]:
        """Analyze behavior patterns for specific agent or behavior type"""
        
        # Filter observations
        filtered_observations = list(self.behavior_observations)
        
        if agent_id:
            filtered_observations = [obs for obs in filtered_observations if obs.agent_id == agent_id]
        
        if behavior_type:
            filtered_observations = [obs for obs in filtered_observations if obs.behavior_type == behavior_type]
        
        if len(filtered_observations) < 10:
            return {"message": "Insufficient observations for pattern analysis"}
        
        # Identify patterns
        patterns = await self._identify_behavior_patterns(filtered_observations)
        
        # Generate insights
        insights = self._generate_behavioral_insights(filtered_observations, patterns)
        
        # Update pattern database
        for pattern in patterns:
            self.identified_patterns[pattern.pattern_id] = pattern
        
        return {
            'observations_analyzed': len(filtered_observations),
            'patterns_identified': len(patterns),
            'behavioral_insights': insights,
            'pattern_details': [self._pattern_to_dict(p) for p in patterns]
        }
    
    async def predict_behavior(self, 
                             agent_id: str,
                             behavior_type: BehaviorType,
                             context: Dict[str, Any]) -> BehaviorPrediction:
        """Predict optimal behavior for given context"""
        
        # Find relevant patterns
        relevant_patterns = self._find_relevant_patterns(agent_id, behavior_type, context)
        
        if not relevant_patterns:
            return BehaviorPrediction(
                predicted_action="explore_and_adapt",
                confidence=0.3,
                reasoning="No historical patterns found for this scenario",
                alternative_actions=["analyze_context", "request_guidance"],
                risk_factors=["Unknown scenario"]
            )
        
        # Select best pattern
        best_pattern = max(relevant_patterns, key=lambda p: p.confidence_score * p.success_rate)
        
        # Generate prediction
        predicted_action = self._select_optimal_action(best_pattern, context)
        confidence = self._calculate_prediction_confidence(best_pattern, context)
        
        # Generate alternatives
        alternatives = self._generate_alternative_actions(relevant_patterns, context)
        
        # Assess risks
        risks = self._assess_prediction_risks(best_pattern, context)
        
        prediction = BehaviorPrediction(
            predicted_action=predicted_action,
            confidence=confidence,
            reasoning=f"Based on pattern {best_pattern.pattern_id} with {best_pattern.success_rate:.1%} success rate",
            alternative_actions=alternatives,
            risk_factors=risks
        )
        
        # Track prediction for future validation
        self._track_prediction(agent_id, behavior_type, context, prediction)
        
        return prediction
    
    async def predict_complexity_factors(self,
                                       goal: str,
                                       task_discovery: Dict[str, Any],
                                       pattern_insights: Dict[str, Any]) -> Dict[str, Any]:
        """Predict complexity factors based on behavioral learning"""
        
        # Analyze historical complexity patterns
        complexity_observations = [
            obs for obs in self.behavior_observations
            if 'complexity' in obs.context or 'difficulty' in obs.metadata
        ]
        
        # Extract complexity indicators from task
        task_indicators = self._extract_task_complexity_indicators(goal, task_discovery)
        
        # Find similar complexity scenarios
        similar_scenarios = self._find_similar_complexity_scenarios(
            task_indicators, complexity_observations
        )
        
        # Predict complexity factors
        predicted_factors = {
            'technical_complexity': self._predict_technical_complexity(task_indicators, similar_scenarios),
            'user_interaction_complexity': self._predict_interaction_complexity(task_indicators, similar_scenarios),
            'environmental_complexity': self._predict_environmental_complexity(task_indicators, similar_scenarios),
            'temporal_complexity': self._predict_temporal_complexity(task_indicators, similar_scenarios)
        }
        
        # Calculate overall confidence
        confidence = self._calculate_complexity_prediction_confidence(similar_scenarios)
        
        return {
            'predicted_complexity_factors': predicted_factors,
            'prediction_confidence': confidence,
            'similar_scenarios_count': len(similar_scenarios),
            'behavioral_insights': self._generate_complexity_insights(similar_scenarios),
            'risk_indicators': self._identify_complexity_risks(predicted_factors)
        }
    
    def learn_from_execution_result(self,
                                  agent_id: str,
                                  predicted_behavior: BehaviorPrediction,
                                  actual_action: str,
                                  actual_outcome: str,
                                  success: bool) -> None:
        """Learn from the results of a behavior prediction"""
        
        # Validate prediction accuracy
        prediction_accurate = (predicted_behavior.predicted_action == actual_action)
        
        # Update prediction metrics
        self.learning_metrics['total_predictions'] += 1
        if prediction_accurate and success:
            self.learning_metrics['successful_predictions'] += 1
        
        # Calculate learning accuracy
        total_preds = self.learning_metrics['total_predictions']
        successful_preds = self.learning_metrics['successful_predictions']
        self.learning_metrics['learning_accuracy'] = successful_preds / total_preds if total_preds > 0 else 0
        
        # Update agent learning velocity
        agent_profile = self.agent_behavior_profiles[agent_id]
        if prediction_accurate:
            agent_profile['learning_velocity'] = min(1.0, agent_profile['learning_velocity'] + self.learning_rate)
        else:
            agent_profile['learning_velocity'] = max(0.0, agent_profile['learning_velocity'] - self.learning_rate)
        
        # Record adaptation if behavior differed from prediction
        if not prediction_accurate:
            adaptation_record = {
                'predicted_action': predicted_behavior.predicted_action,
                'actual_action': actual_action,
                'context_factors': predicted_behavior.reasoning,
                'outcome': actual_outcome,
                'success': success,
                'timestamp': time.time()
            }
            agent_profile['adaptation_history'].append(adaptation_record)
        
        logger.debug(f"Learning from execution: {agent_id} - Accurate: {prediction_accurate}, Success: {success}")
    
    async def _identify_behavior_patterns(self, observations: List[BehaviorObservation]) -> List[BehaviorPattern]:
        """Identify behavior patterns from observations"""
        
        patterns = []
        
        # Group observations by behavior type
        behavior_groups = defaultdict(list)
        for obs in observations:
            behavior_groups[obs.behavior_type].append(obs)
        
        for behavior_type, obs_list in behavior_groups.items():
            if len(obs_list) < 5:  # Need minimum observations
                continue
            
            # Identify context patterns
            context_patterns = self._analyze_context_patterns(obs_list)
            
            for pattern_data in context_patterns:
                pattern = BehaviorPattern(
                    pattern_id=f"{behavior_type.value}_{pattern_data['id']}_{int(time.time())}",
                    behavior_type=behavior_type,
                    pattern_description=pattern_data['description'],
                    trigger_conditions=pattern_data['triggers'],
                    successful_actions=pattern_data['successful_actions'],
                    failure_actions=pattern_data['failure_actions'],
                    confidence_score=pattern_data['confidence'],
                    observations_count=len(pattern_data['observations']),
                    success_rate=pattern_data['success_rate'],
                    learning_phase=LearningPhase.PATTERN_DETECTION
                )
                patterns.append(pattern)
        
        return patterns
    
    def _analyze_context_patterns(self, observations: List[BehaviorObservation]) -> List[Dict[str, Any]]:
        """Analyze context patterns within observations"""
        
        patterns = []
        
        # Group by similar contexts
        context_groups = self._group_by_similar_context(observations)
        
        for group_key, obs_group in context_groups.items():
            if len(obs_group) < 3:
                continue
            
            # Analyze actions and outcomes
            actions = [obs.action_taken for obs in obs_group]
            outcomes = [obs.outcome for obs in obs_group]
            successes = [obs.success for obs in obs_group]
            
            # Find successful patterns
            successful_actions = [actions[i] for i, success in enumerate(successes) if success]
            failure_actions = [actions[i] for i, success in enumerate(successes) if not success]
            
            success_rate = sum(successes) / len(successes)
            
            if success_rate > 0.6 or len(successful_actions) >= 2:  # Pattern worth keeping
                pattern_data = {
                    'id': group_key,
                    'description': f"Pattern for {group_key} contexts",
                    'triggers': self._extract_trigger_conditions(obs_group),
                    'successful_actions': list(set(successful_actions)),
                    'failure_actions': list(set(failure_actions)),
                    'confidence': min(1.0, len(obs_group) / 10.0),  # Confidence based on observation count
                    'observations': obs_group,
                    'success_rate': success_rate
                }
                patterns.append(pattern_data)
        
        return patterns
    
    def _group_by_similar_context(self, observations: List[BehaviorObservation]) -> Dict[str, List[BehaviorObservation]]:
        """Group observations by similar context"""
        
        groups = defaultdict(list)
        
        for obs in observations:
            # Create context signature
            context_features = []
            
            # Extract key context features
            if 'goal' in obs.context:
                goal_words = obs.context['goal'].lower().split()[:3]  # First 3 words
                context_features.extend(goal_words)
            
            if 'complexity' in obs.context:
                context_features.append(obs.context['complexity'])
            
            if 'android_context' in obs.context:
                context_features.append('android')
            
            if 'task_type' in obs.context:
                context_features.append(obs.context['task_type'])
            
            # Create group key
            group_key = "_".join(sorted(context_features)) if context_features else "generic"
            groups[group_key].append(obs)
        
        return groups
    
    def _extract_trigger_conditions(self, observations: List[BehaviorObservation]) -> List[str]:
        """Extract common trigger conditions from observations"""
        
        triggers = []
        
        # Analyze common context elements
        common_contexts = defaultdict(int)
        
        for obs in observations:
            for key, value in obs.context.items():
                if isinstance(value, (str, int, float, bool)):
                    common_contexts[f"{key}={value}"] += 1
        
        # Select triggers that appear in majority of observations
        threshold = len(observations) * 0.6  # 60% threshold
        
        for context_condition, count in common_contexts.items():
            if count >= threshold:
                triggers.append(context_condition)
        
        return triggers
    
    def _find_relevant_patterns(self, 
                               agent_id: str,
                               behavior_type: BehaviorType,
                               context: Dict[str, Any]) -> List[BehaviorPattern]:
        """Find patterns relevant to the given context"""
        
        relevant_patterns = []
        
        for pattern in self.identified_patterns.values():
            if pattern.behavior_type != behavior_type:
                continue
            
            # Check if context matches trigger conditions
            relevance_score = self._calculate_pattern_relevance(pattern, context)
            
            if relevance_score > 0.3:  # Minimum relevance threshold
                relevant_patterns.append(pattern)
        
        # Sort by relevance and confidence
        relevant_patterns.sort(key=lambda p: p.confidence_score * p.success_rate, reverse=True)
        
        return relevant_patterns[:5]  # Top 5 most relevant patterns
    
    def _calculate_pattern_relevance(self, pattern: BehaviorPattern, context: Dict[str, Any]) -> float:
        """Calculate how relevant a pattern is to the given context"""
        
        if not pattern.trigger_conditions:
            return 0.1  # Low relevance if no clear triggers
        
        matching_conditions = 0
        total_conditions = len(pattern.trigger_conditions)
        
        for trigger in pattern.trigger_conditions:
            if '=' in trigger:
                key, expected_value = trigger.split('=', 1)
                if key in context and str(context[key]) == expected_value:
                    matching_conditions += 1
            else:
                # Check if trigger keyword appears in context values
                for value in context.values():
                    if isinstance(value, str) and trigger.lower() in value.lower():
                        matching_conditions += 1
                        break
        
        return matching_conditions / total_conditions if total_conditions > 0 else 0.0
    
    def _select_optimal_action(self, pattern: BehaviorPattern, context: Dict[str, Any]) -> str:
        """Select optimal action from pattern based on context"""
        
        if pattern.successful_actions:
            # For now, return the most common successful action
            # Could be enhanced with more sophisticated selection
            action_counts = defaultdict(int)
            for action in pattern.successful_actions:
                action_counts[action] += 1
            
            return max(action_counts.items(), key=lambda x: x[1])[0]
        
        return "analyze_and_proceed"  # Default fallback
    
    def _calculate_prediction_confidence(self, pattern: BehaviorPattern, context: Dict[str, Any]) -> float:
        """Calculate confidence in the prediction"""
        
        base_confidence = pattern.confidence_score
        success_rate_boost = pattern.success_rate * 0.3
        observation_count_boost = min(0.2, pattern.observations_count / 50.0)
        
        total_confidence = base_confidence + success_rate_boost + observation_count_boost
        
        return min(1.0, total_confidence)
    
    def _generate_alternative_actions(self, patterns: List[BehaviorPattern], context: Dict[str, Any]) -> List[str]:
        """Generate alternative actions from other relevant patterns"""
        
        alternatives = set()
        
        for pattern in patterns[1:4]:  # Skip the top pattern, use next 3
            alternatives.update(pattern.successful_actions)
        
        # Add some generic alternatives
        alternatives.update(['analyze_context', 'adapt_approach', 'request_guidance'])
        
        return list(alternatives)[:3]  # Return top 3 alternatives
    
    def _assess_prediction_risks(self, pattern: BehaviorPattern, context: Dict[str, Any]) -> List[str]:
        """Assess risks associated with the prediction"""
        
        risks = []
        
        if pattern.success_rate < 0.8:
            risks.append(f"Moderate success rate ({pattern.success_rate:.1%})")
        
        if pattern.observations_count < 10:
            risks.append("Limited historical data")
        
        if pattern.failure_actions:
            risks.append(f"Known failure modes: {', '.join(pattern.failure_actions[:2])}")
        
        # Context-specific risks
        if context.get('complexity') in ['complex', 'very_complex']:
            risks.append("High complexity scenario")
        
        return risks
    
    def _track_prediction(self, 
                         agent_id: str,
                         behavior_type: BehaviorType,
                         context: Dict[str, Any],
                         prediction: BehaviorPrediction) -> None:
        """Track prediction for future validation"""
        
        prediction_record = {
            'agent_id': agent_id,
            'behavior_type': behavior_type.value,
            'context': context,
            'prediction': {
                'action': prediction.predicted_action,
                'confidence': prediction.confidence,
                'reasoning': prediction.reasoning
            },
            'timestamp': time.time(),
            'validated': False
        }
        
        # Store in agent profile for tracking
        self.agent_behavior_profiles[agent_id]['predictions'] = (
            self.agent_behavior_profiles[agent_id].get('predictions', [])
        )
        self.agent_behavior_profiles[agent_id]['predictions'].append(prediction_record)
    
    async def _continuous_learning_loop(self):
        """Background process for continuous learning"""
        
        while True:
            try:
                await asyncio.sleep(30.0)  # Learn every 30 seconds
                
                if len(self.behavior_observations) > 50:  # Need sufficient data
                    # Periodic pattern identification
                    await self.analyze_behavior_patterns()
                    
                    # Pattern evolution analysis
                    self._analyze_pattern_evolution()
                    
                    # Cross-agent learning
                    self._analyze_cross_agent_patterns()
                    
                    # Update learning metrics
                    self._update_learning_metrics()
                
            except Exception as e:
                logger.error(f"Continuous learning error: {e}")
                await asyncio.sleep(60.0)  # Back off on error
    
    def _analyze_pattern_evolution(self):
        """Analyze how patterns evolve over time"""
        
        # Track pattern performance over time
        for pattern_id, pattern in self.identified_patterns.items():
            recent_observations = [
                obs for obs in self.behavior_observations
                if obs.behavior_type == pattern.behavior_type
                and time.time() - obs.timestamp < 3600  # Last hour
            ]
            
            if len(recent_observations) >= 5:
                recent_success_rate = sum(1 for obs in recent_observations if obs.success) / len(recent_observations)
                
                # Update pattern if performance changed significantly
                if abs(recent_success_rate - pattern.success_rate) > 0.2:
                    pattern.success_rate = (pattern.success_rate + recent_success_rate) / 2.0
                    pattern.learning_phase = LearningPhase.VALIDATION
                    
                    self.pattern_evolution_history.append({
                        'pattern_id': pattern_id,
                        'old_success_rate': pattern.success_rate,
                        'new_success_rate': recent_success_rate,
                        'timestamp': time.time()
                    })
    
    def _analyze_cross_agent_patterns(self):
        """Analyze patterns across different agents"""
        
        # Find common successful patterns across agents
        agent_patterns = defaultdict(list)
        
        for pattern in self.identified_patterns.values():
            if pattern.success_rate > 0.7:  # Only successful patterns
                # Extract agents from observations
                for obs in self.behavior_observations:
                    if (obs.behavior_type == pattern.behavior_type and
                        any(action in obs.action_taken for action in pattern.successful_actions)):
                        agent_patterns[obs.agent_id].append(pattern)
        
        # Identify cross-agent commonalities
        if len(agent_patterns) >= 2:
            common_patterns = self._find_common_patterns(agent_patterns)
            self.cross_agent_patterns[time.time()] = common_patterns
    
    def _find_common_patterns(self, agent_patterns: Dict[str, List]) -> List[Dict]:
        """Find patterns common across multiple agents"""
        
        common_patterns = []
        
        # Simple implementation - can be enhanced
        all_patterns = []
        for patterns in agent_patterns.values():
            all_patterns.extend(patterns)
        
        # Group by behavior type and successful actions
        pattern_groups = defaultdict(list)
        for pattern in all_patterns:
            key = f"{pattern.behavior_type.value}_{sorted(pattern.successful_actions)}"
            pattern_groups[key].append(pattern)
        
        # Find patterns that appear across multiple agents
        for key, patterns in pattern_groups.items():
            if len(patterns) >= 2:  # At least 2 agents
                common_patterns.append({
                    'pattern_key': key,
                    'agent_count': len(set(p.pattern_id.split('_')[0] for p in patterns)),
                    'average_success_rate': statistics.mean([p.success_rate for p in patterns]),
                    'total_observations': sum(p.observations_count for p in patterns)
                })
        
        return common_patterns
    
    def _update_learning_metrics(self):
        """Update comprehensive learning metrics"""
        
        self.learning_metrics['patterns_identified'] = len(self.identified_patterns)
        
        # Calculate learning effectiveness
        if len(self.behavior_observations) > 0:
            recent_obs = [obs for obs in self.behavior_observations 
                         if time.time() - obs.timestamp < 1800]  # Last 30 minutes
            
            if recent_obs:
                recent_success_rate = sum(1 for obs in recent_obs if obs.success) / len(recent_obs)
                self.learning_metrics['recent_success_rate'] = recent_success_rate
    
    # Complexity prediction helper methods
    
    def _extract_task_complexity_indicators(self, goal: str, task_discovery: Dict[str, Any]) -> Dict[str, Any]:
        """Extract indicators that suggest task complexity"""
        
        indicators = {
            'goal_word_count': len(goal.split()),
            'goal_contains_keywords': [],
            'domain_complexity': task_discovery.get('complexity_indicators', {}).get('overall_assessment', 'moderate'),
            'requirements_count': len(task_discovery.get('requirements_discovery', {}).get('functional_requirements', [])),
            'uncertainty_factors': len(task_discovery.get('uncertainty_analysis', {}).get('ambiguous_aspects', []))
        }
        
        # Check for complexity keywords
        complexity_keywords = [
            'configure', 'setup', 'install', 'customize', 'integrate',
            'validate', 'verify', 'test', 'analyze', 'optimize'
        ]
        
        goal_lower = goal.lower()
        for keyword in complexity_keywords:
            if keyword in goal_lower:
                indicators['goal_contains_keywords'].append(keyword)
        
        return indicators
    
    def _find_similar_complexity_scenarios(self, 
                                         task_indicators: Dict[str, Any],
                                         complexity_observations: List[BehaviorObservation]) -> List[BehaviorObservation]:
        """Find historically similar complexity scenarios"""
        
        similar_scenarios = []
        
        for obs in complexity_observations:
            similarity_score = self._calculate_complexity_similarity(task_indicators, obs)
            
            if similarity_score > 0.5:  # 50% similarity threshold
                similar_scenarios.append(obs)
        
        # Sort by similarity and recency
        similar_scenarios.sort(
            key=lambda obs: (
                self._calculate_complexity_similarity(task_indicators, obs),
                obs.timestamp
            ),
            reverse=True
        )
        
        return similar_scenarios[:20]  # Top 20 most similar scenarios
    
    def _calculate_complexity_similarity(self, task_indicators: Dict[str, Any], observation: BehaviorObservation) -> float:
        """Calculate similarity between task indicators and historical observation"""
        
        similarity_factors = []
        
        # Word count similarity
        obs_word_count = len(observation.context.get('goal', '').split())
        if obs_word_count > 0:
            word_count_similarity = 1.0 - abs(task_indicators['goal_word_count'] - obs_word_count) / max(task_indicators['goal_word_count'], obs_word_count)
            similarity_factors.append(word_count_similarity)
        
        # Keyword overlap
        obs_keywords = set(observation.context.get('keywords', []))
        task_keywords = set(task_indicators['goal_contains_keywords'])
        
        if task_keywords or obs_keywords:
            keyword_overlap = len(task_keywords.intersection(obs_keywords)) / len(task_keywords.union(obs_keywords)) if task_keywords.union(obs_keywords) else 0
            similarity_factors.append(keyword_overlap)
        
        # Domain complexity similarity
        obs_complexity = observation.context.get('complexity', 'moderate')
        task_complexity = task_indicators['domain_complexity']
        
        complexity_levels = ['simple', 'moderate', 'complex', 'very_complex']
        if obs_complexity in complexity_levels and task_complexity in complexity_levels:
            obs_level = complexity_levels.index(obs_complexity)
            task_level = complexity_levels.index(task_complexity)
            complexity_similarity = 1.0 - abs(obs_level - task_level) / (len(complexity_levels) - 1)
            similarity_factors.append(complexity_similarity)
        
        return statistics.mean(similarity_factors) if similarity_factors else 0.0
    
    def _predict_technical_complexity(self, 
                                    task_indicators: Dict[str, Any],
                                    similar_scenarios: List[BehaviorObservation]) -> Dict[str, float]:
        """Predict technical complexity factors"""
        
        if not similar_scenarios:
            return {'prediction': 0.5, 'confidence': 0.3}
        
        # Analyze technical complexity from similar scenarios
        technical_complexities = []
        
        for scenario in similar_scenarios:
            tech_complexity = scenario.metadata.get('technical_complexity', 0.5)
            if isinstance(tech_complexity, (int, float)):
                technical_complexities.append(float(tech_complexity))
        
        if not technical_complexities:
            return {'prediction': 0.5, 'confidence': 0.3}
        
        predicted_complexity = statistics.mean(technical_complexities)
        confidence = min(1.0, len(technical_complexities) / 10.0)
        
        return {
            'prediction': predicted_complexity,
            'confidence': confidence,
            'factors_analyzed': len(technical_complexities)
        }
    
    def _predict_interaction_complexity(self, 
                                      task_indicators: Dict[str, Any],
                                      similar_scenarios: List[BehaviorObservation]) -> Dict[str, float]:
        """Predict user interaction complexity"""
        
        # Similar implementation to technical complexity
        interaction_complexities = [
            scenario.metadata.get('interaction_complexity', 0.5)
            for scenario in similar_scenarios
            if 'interaction_complexity' in scenario.metadata
        ]
        
        if not interaction_complexities:
            # Estimate based on task indicators
            estimated = 0.3 + (len(task_indicators['goal_contains_keywords']) * 0.1)
            return {'prediction': min(1.0, estimated), 'confidence': 0.4}
        
        return {
            'prediction': statistics.mean(interaction_complexities),
            'confidence': min(1.0, len(interaction_complexities) / 8.0)
        }
    
    def _predict_environmental_complexity(self, 
                                        task_indicators: Dict[str, Any],
                                        similar_scenarios: List[BehaviorObservation]) -> Dict[str, float]:
        """Predict environmental complexity (device, network, etc.)"""
        
        environmental_factors = [
            scenario.metadata.get('environmental_complexity', 0.5)
            for scenario in similar_scenarios
            if 'environmental_complexity' in scenario.metadata
        ]
        
        if not environmental_factors:
            return {'prediction': 0.4, 'confidence': 0.3}
        
        return {
            'prediction': statistics.mean(environmental_factors),
            'confidence': min(1.0, len(environmental_factors) / 6.0)
        }
    
    def _predict_temporal_complexity(self, 
                                   task_indicators: Dict[str, Any],
                                   similar_scenarios: List[BehaviorObservation]) -> Dict[str, float]:
        """Predict time-related complexity (timing, sequences, etc.)"""
        
        temporal_factors = []
        
        for scenario in similar_scenarios:
            # Look for timing-related metadata
            if 'execution_time' in scenario.metadata:
                exec_time = scenario.metadata['execution_time']
                if exec_time > 30:  # Long execution suggests temporal complexity
                    temporal_factors.append(0.7)
                elif exec_time > 10:
                    temporal_factors.append(0.5)
                else:
                    temporal_factors.append(0.3)
        
        if not temporal_factors:
            # Estimate based on task word count
            estimated = 0.2 + (task_indicators['goal_word_count'] * 0.05)
            return {'prediction': min(1.0, estimated), 'confidence': 0.3}
        
        return {
            'prediction': statistics.mean(temporal_factors),
            'confidence': min(1.0, len(temporal_factors) / 5.0)
        }
    
    def _calculate_complexity_prediction_confidence(self, similar_scenarios: List[BehaviorObservation]) -> float:
        """Calculate overall confidence in complexity predictions"""
        
        if not similar_scenarios:
            return 0.2
        
        # Factors that influence confidence
        scenario_count_factor = min(1.0, len(similar_scenarios) / 15.0)
        recency_factor = self._calculate_recency_factor(similar_scenarios)
        success_rate_factor = sum(1 for s in similar_scenarios if s.success) / len(similar_scenarios)
        
        overall_confidence = (scenario_count_factor + recency_factor + success_rate_factor) / 3.0
        
        return overall_confidence
    
    def _calculate_recency_factor(self, scenarios: List[BehaviorObservation]) -> float:
        """Calculate recency factor for confidence calculation"""
        
        current_time = time.time()
        recent_threshold = 86400  # 24 hours
        
        recent_scenarios = [
            s for s in scenarios
            if current_time - s.timestamp < recent_threshold
        ]
        
        return len(recent_scenarios) / len(scenarios) if scenarios else 0.0
    
    def _generate_complexity_insights(self, similar_scenarios: List[BehaviorObservation]) -> List[str]:
        """Generate insights about complexity prediction"""
        
        insights = []
        
        if not similar_scenarios:
            insights.append("No historical data available for this task type")
            return insights
        
        # Success rate insights
        success_rate = sum(1 for s in similar_scenarios if s.success) / len(similar_scenarios)
        if success_rate > 0.8:
            insights.append(f"High success rate ({success_rate:.1%}) for similar tasks")
        elif success_rate < 0.5:
            insights.append(f"Low success rate ({success_rate:.1%}) indicates challenging task type")
        
        # Timing insights
        execution_times = [
            s.metadata.get('execution_time', 0)
            for s in similar_scenarios
            if 'execution_time' in s.metadata
        ]
        
        if execution_times:
            avg_time = statistics.mean(execution_times)
            if avg_time > 60:
                insights.append(f"Similar tasks typically take {avg_time:.0f}s - plan for longer execution")
            elif avg_time < 10:
                insights.append(f"Similar tasks typically quick ({avg_time:.0f}s)")
        
        # Common failure patterns
        failure_scenarios = [s for s in similar_scenarios if not s.success]
        if len(failure_scenarios) > 0:
            failure_rate = len(failure_scenarios) / len(similar_scenarios)
            insights.append(f"Watch for common failure patterns ({failure_rate:.1%} failure rate)")
        
        return insights
    
    def _identify_complexity_risks(self, predicted_factors: Dict[str, Dict]) -> List[str]:
        """Identify risks based on predicted complexity factors"""
        
        risks = []
        
        for factor_name, factor_data in predicted_factors.items():
            prediction = factor_data.get('prediction', 0.5)
            confidence = factor_data.get('confidence', 0.5)
            
            if prediction > 0.7:
                risks.append(f"High {factor_name.replace('_', ' ')} ({prediction:.1%})")
            
            if confidence < 0.4:
                risks.append(f"Low confidence in {factor_name.replace('_', ' ')} prediction")
        
        return risks
    
    def get_learning_analytics(self) -> Dict[str, Any]:
        """Get comprehensive behavioral learning analytics"""
        
        total_observations = len(self.behavior_observations)
        if total_observations == 0:
            return {"message": "No behavioral observations recorded"}
        
        # Agent-specific analytics
        agent_analytics = {}
        for agent_id, profile in self.agent_behavior_profiles.items():
            success_patterns_count = len(profile['success_patterns'])
            total_obs = profile['total_observations']
            success_rate = success_patterns_count / total_obs if total_obs > 0 else 0
            
            agent_analytics[agent_id] = {
                'total_observations': total_obs,
                'success_rate': success_rate,
                'learning_velocity': profile['learning_velocity'],
                'specialization_areas': list(profile['specialization_areas']),
                'adaptation_events': len(profile.get('adaptation_history', []))
            }
        
        # Pattern analytics
        pattern_analytics = {
            'total_patterns': len(self.identified_patterns),
            'high_confidence_patterns': len([p for p in self.identified_patterns.values() if p.confidence_score > 0.7]),
            'cross_agent_patterns': len(self.cross_agent_patterns)
        }
        
        return {
            'learning_metrics': self.learning_metrics,
            'agent_analytics': agent_analytics,
            'pattern_analytics': pattern_analytics,
            'behavioral_insights': self.behavioral_insights,
            'system_learning_health': self._calculate_learning_health()
        }
    
    def _calculate_learning_health(self) -> Dict[str, Any]:
        """Calculate overall health of the learning system"""
        
        health_factors = []
        
        # Data sufficiency
        obs_count = len(self.behavior_observations)
        data_sufficiency = min(1.0, obs_count / 500.0)  # Optimal at 500+ observations
        health_factors.append(data_sufficiency)
        
        # Pattern quality
        if self.identified_patterns:
            avg_pattern_confidence = statistics.mean([
                p.confidence_score for p in self.identified_patterns.values()
            ])
            health_factors.append(avg_pattern_confidence)
        else:
            health_factors.append(0.3)  # No patterns yet
        
        # Prediction accuracy
        prediction_accuracy = self.learning_metrics.get('learning_accuracy', 0.5)
        health_factors.append(prediction_accuracy)
        
        overall_health = statistics.mean(health_factors)
        
        return {
            'overall_health_score': overall_health,
            'data_sufficiency': data_sufficiency,
            'pattern_quality': health_factors[1] if len(health_factors) > 1 else 0.3,
            'prediction_accuracy': prediction_accuracy,
            'recommendations': self._generate_learning_recommendations(overall_health)
        }
    
    def _generate_learning_recommendations(self, health_score: float) -> List[str]:
        """Generate recommendations to improve learning"""
        
        recommendations = []
        
        if health_score < 0.5:
            recommendations.append("Increase observation collection frequency")
            recommendations.append("Focus on diverse task scenarios")
        
        if len(self.identified_patterns) < 5:
            recommendations.append("Need more behavioral data for pattern recognition")
        
        if self.learning_metrics.get('learning_accuracy', 0) < 0.6:
            recommendations.append("Improve prediction algorithms")
            recommendations.append("Validate patterns more frequently")
        
        return recommendations
    
    def _pattern_to_dict(self, pattern: BehaviorPattern) -> Dict[str, Any]:
        """Convert BehaviorPattern to dictionary for serialization"""
        
        return {
            'pattern_id': pattern.pattern_id,
            'behavior_type': pattern.behavior_type.value,
            'description': pattern.pattern_description,
            'trigger_conditions': pattern.trigger_conditions,
            'successful_actions': pattern.successful_actions,
            'failure_actions': pattern.failure_actions,
            'confidence_score': pattern.confidence_score,
            'observations_count': pattern.observations_count,
            'success_rate': pattern.success_rate,
            'learning_phase': pattern.learning_phase.value
        }
    
    def _generate_behavioral_insights(self, 
                                    observations: List[BehaviorObservation],
                                    patterns: List[BehaviorPattern]) -> Dict[str, Any]:
        """Generate insights from behavioral analysis"""
        
        insights = {}
        
        # Success rate analysis
        total_obs = len(observations)
        successful_obs = sum(1 for obs in observations if obs.success)
        insights['overall_success_rate'] = successful_obs / total_obs if total_obs > 0 else 0
        
        # Behavior type distribution
        behavior_distribution = defaultdict(int)
        for obs in observations:
            behavior_distribution[obs.behavior_type.value] += 1
        insights['behavior_type_distribution'] = dict(behavior_distribution)
        
        # Agent performance insights
        agent_performance = defaultdict(lambda: {'successes': 0, 'total': 0})
        for obs in observations:
            agent_performance[obs.agent_id]['total'] += 1
            if obs.success:
                agent_performance[obs.agent_id]['successes'] += 1
        
        agent_success_rates = {
            agent: perf['successes'] / perf['total'] if perf['total'] > 0 else 0
            for agent, perf in agent_performance.items()
        }
        insights['agent_success_rates'] = agent_success_rates
        
        # Pattern insights
        if patterns:
            insights['pattern_confidence_avg'] = statistics.mean([p.confidence_score for p in patterns])
            insights['pattern_success_rate_avg'] = statistics.mean([p.success_rate for p in patterns])
        
        return insights
