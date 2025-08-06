"""
Collaborative Learning Engine for AMAPI System
Enables agents to learn from each other's experiences and share knowledge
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
import hashlib
from loguru import logger

from core import llm_interface

class CollaborationType(Enum):
    """Types of collaborative learning"""
    KNOWLEDGE_SHARING = "knowledge_sharing"
    STRATEGY_CONSENSUS = "strategy_consensus"
    ERROR_PROPAGATION = "error_propagation"
    SKILL_TRANSFER = "skill_transfer"
    COLLECTIVE_PROBLEM_SOLVING = "collective_problem_solving"
    PERFORMANCE_BENCHMARKING = "performance_benchmarking"

class LearningExchangeType(Enum):
    """Types of learning exchanges between agents"""
    SUCCESS_PATTERN = "success_pattern"
    FAILURE_ANALYSIS = "failure_analysis"
    ADAPTATION_STRATEGY = "adaptation_strategy"
    CONTEXT_INSIGHT = "context_insight"
    PERFORMANCE_TIP = "performance_tip"

@dataclass
class CollaborativeLearningEvent:
    """Record of a collaborative learning event"""
    event_id: str
    collaboration_type: CollaborationType
    source_agent: str
    target_agents: List[str]
    knowledge_shared: Dict[str, Any]
    learning_outcome: str
    success: bool
    timestamp: float = field(default_factory=time.time)
    impact_score: float = 0.0

@dataclass
class KnowledgeExchange:
    """Knowledge exchange between agents"""
    exchange_id: str
    exchange_type: LearningExchangeType
    sender_agent: str
    receiver_agent: str
    knowledge_payload: Dict[str, Any]
    context: Dict[str, Any]
    relevance_score: float
    adoption_success: bool
    timestamp: float = field(default_factory=time.time)

@dataclass
class CollectiveInsight:
    """Insight generated from collective agent experiences"""
    insight_id: str
    insight_description: str
    contributing_agents: Set[str]
    evidence_sources: List[Dict[str, Any]]
    confidence_level: float
    applicability_scope: str
    validation_status: str
    timestamp: float = field(default_factory=time.time)

class CollaborativeLearningEngine:
    """
    Enables agents to learn collaboratively, share knowledge,
    and develop collective intelligence for QA tasks
    """
    
    def __init__(self, 
                 knowledge_retention_period: float = 86400.0,  # 24 hours
                 collaboration_threshold: float = 0.6,
                 llm_interface=None):
        self.llm_interface = llm_interface
        self.retention_period = knowledge_retention_period
        self.collaboration_threshold = collaboration_threshold
        
        # Knowledge sharing infrastructure
        self.knowledge_exchanges = deque(maxlen=2000)
        self.agent_knowledge_profiles: Dict[str, Dict] = defaultdict(lambda: {
            'expertise_areas': set(),
            'successful_strategies': [],
            'failure_learnings': [],
            'collaboration_history': [],
            'knowledge_contribution_score': 0.0,
            'learning_receptivity': 1.0
        })
        
        # Collective intelligence
        self.collective_insights = {}
        self.collaborative_patterns = defaultdict(list)
        self.cross_agent_consensus = {}
        
        # Performance tracking
        self.collaboration_metrics = {
            'total_exchanges': 0,
            'successful_adoptions': 0,
            'collective_insights_generated': 0,
            'knowledge_propagation_rate': 0.0,
            'collaboration_effectiveness': 0.0
        }
        
        # Active collaborations
        self.active_collaborations: Dict[str, Dict] = {}
        
        # Start background processes
        asyncio.create_task(self._knowledge_maintenance_loop())
        asyncio.create_task(self._collective_insight_generation_loop())
        
        logger.info("Collaborative Learning Engine initialized")
    
    async def share_knowledge(self,
                            sender_agent: str,
                            knowledge_type: LearningExchangeType,
                            knowledge_payload: Dict[str, Any],
                            context: Dict[str, Any],
                            target_agents: Optional[List[str]] = None) -> Dict[str, Any]:
        """Share knowledge from one agent to others"""
        
        # Identify optimal target agents if not specified
        if not target_agents:
            target_agents = await self._identify_optimal_recipients(
                sender_agent, knowledge_type, knowledge_payload, context
            )
        
        # Create knowledge exchanges
        exchanges = []
        for target_agent in target_agents:
            exchange = await self._create_knowledge_exchange(
                sender_agent, target_agent, knowledge_type, 
                knowledge_payload, context
            )
            exchanges.append(exchange)
        
        # Process exchanges
        results = []
        for exchange in exchanges:
            result = await self._process_knowledge_exchange(exchange)
            results.append(result)
        
        # Update collaboration metrics
        await self._update_collaboration_metrics(exchanges, results)
        
        # Generate collaboration event
        event = CollaborativeLearningEvent(
            event_id=f"collab_{int(time.time())}_{sender_agent}",
            collaboration_type=CollaborationType.KNOWLEDGE_SHARING,
            source_agent=sender_agent,
            target_agents=target_agents,
            knowledge_shared=knowledge_payload,
            learning_outcome=f"Shared {knowledge_type.value} with {len(target_agents)} agents",
            success=any(r['adopted'] for r in results),
            impact_score=sum(r['impact_score'] for r in results) / len(results) if results else 0.0
        )
        
        return {
            'collaboration_event': event,
            'exchanges_created': len(exchanges),
            'successful_adoptions': sum(1 for r in results if r['adopted']),
            'total_impact_score': sum(r['impact_score'] for r in results),
            'exchange_results': results
        }
    
    async def analyze_strategic_approaches(self,
                                         provider_strategies: List[Any],
                                         consensus_analysis: Dict[str, Any],
                                         task_discovery: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze multiple strategic approaches collaboratively"""
        
        if not provider_strategies or len(provider_strategies) < 2:
            return {"message": "Insufficient strategies for collaborative analysis"}
        
        # Extract strategic elements from each provider response
        strategic_elements = []
        for strategy in provider_strategies:
            if hasattr(strategy, 'content') and strategy.content:
                try:
                    strategy_data = json.loads(strategy.content)
                    strategic_elements.append({
                        'provider': getattr(strategy, 'provider', 'unknown'),
                        'strategy_data': strategy_data,
                        'confidence': getattr(strategy, 'confidence_score', 0.5)
                    })
                except:
                    continue
        
        if len(strategic_elements) < 2:
            return {"message": "Could not parse strategic approaches"}
        
        # Analyze strategic consensus
        consensus_insights = await self._analyze_strategic_consensus(strategic_elements)
        
        # Identify complementary strategies
        complementary_analysis = await self._identify_complementary_strategies(strategic_elements)
        
        # Generate collaborative recommendations
        recommendations = await self._generate_collaborative_recommendations(
            strategic_elements, consensus_insights, complementary_analysis
        )
        
        # Store collaborative insight
        insight = CollectiveInsight(
            insight_id=f"strategic_insight_{int(time.time())}",
            insight_description="Collaborative analysis of strategic approaches",
            contributing_agents=set(elem['provider'] for elem in strategic_elements),
            evidence_sources=strategic_elements,
            confidence_level=consensus_insights.get('confidence', 0.5),
            applicability_scope="strategic_planning",
            validation_status="pending",
            timestamp=time.time()
        )
        
        self.collective_insights[insight.insight_id] = insight
        
        return {
            'collaborative_insights': consensus_insights,
            'complementary_strategies': complementary_analysis,
            'recommendations': recommendations,
            'collective_insight_id': insight.insight_id,
            'participating_providers': len(strategic_elements)
        }
    
    async def facilitate_collective_problem_solving(self,
                                                  problem_description: str,
                                                  participating_agents: List[str],
                                                  context: Dict[str, Any]) -> Dict[str, Any]:
        """Facilitate collective problem-solving session"""
        
        session_id = f"collective_solving_{int(time.time())}"
        
        # Initialize collaboration session
        collaboration_session = {
            'session_id': session_id,
            'problem': problem_description,
            'agents': participating_agents,
            'context': context,
            'start_time': time.time(),
            'contributions': [],
            'consensus_attempts': [],
            'solution_proposals': []
        }
        
        self.active_collaborations[session_id] = collaboration_session
        
        # Gather individual perspectives
        individual_perspectives = await self._gather_agent_perspectives(
            problem_description, participating_agents, context
        )
        
        # Analyze perspective diversity
        diversity_analysis = await self._analyze_perspective_diversity(individual_perspectives)
        
        # Synthesize collective solution
        collective_solution = await self._synthesize_collective_solution(
            individual_perspectives, diversity_analysis
        )
        
        # Validate solution through agent consensus
        consensus_validation = await self._validate_through_consensus(
            collective_solution, participating_agents
        )
        
        # Complete collaboration session
        collaboration_session['end_time'] = time.time()
        collaboration_session['solution'] = collective_solution
        collaboration_session['consensus_score'] = consensus_validation['consensus_score']
        collaboration_session['success'] = consensus_validation['consensus_score'] > self.collaboration_threshold
        
        return {
            'session_id': session_id,
            'collective_solution': collective_solution,
            'consensus_validation': consensus_validation,
            'perspective_diversity': diversity_analysis,
            'participating_agents': len(participating_agents),
            'session_success': collaboration_session['success']
        }
    
    async def learn_from_cross_agent_patterns(self,
                                            pattern_data: Dict[str, Any],
                                            source_agents: List[str]) -> Dict[str, Any]:
        """Learn from patterns observed across multiple agents"""
        
        if len(source_agents) < 2:
            return {"message": "Cross-agent learning requires multiple agents"}
        
        # Analyze pattern commonalities
        commonalities = await self._analyze_pattern_commonalities(pattern_data, source_agents)
        
        # Identify unique contributions from each agent
        unique_contributions = await self._identify_unique_contributions(pattern_data, source_agents)
        
        # Synthesize enhanced pattern
        enhanced_pattern = await self._synthesize_enhanced_pattern(
            commonalities, unique_contributions
        )
        
        # Distribute enhanced pattern to all agents
        distribution_results = await self._distribute_enhanced_pattern(
            enhanced_pattern, source_agents
        )
        
        # Create collective insight
        insight = CollectiveInsight(
            insight_id=f"cross_pattern_{int(time.time())}",
            insight_description="Enhanced pattern from cross-agent learning",
            contributing_agents=set(source_agents),
            evidence_sources=[pattern_data],
            confidence_level=enhanced_pattern.get('confidence', 0.7),
            applicability_scope="cross_agent_patterns",
            validation_status="distributed"
        )
        
        self.collective_insights[insight.insight_id] = insight
        
        return {
            'enhanced_pattern': enhanced_pattern,
            'commonalities_identified': len(commonalities),
            'unique_contributions': len(unique_contributions),
            'distribution_success': distribution_results['success_rate'],
            'collective_insight_id': insight.insight_id
        }
    
    async def _identify_optimal_recipients(self,
                                         sender_agent: str,
                                         knowledge_type: LearningExchangeType,
                                         knowledge_payload: Dict[str, Any],
                                         context: Dict[str, Any]) -> List[str]:
        """Identify optimal agents to receive knowledge"""
        
        candidate_agents = []
        
        # Get all agents except sender
        all_agents = list(self.agent_knowledge_profiles.keys())
        candidate_agents = [agent for agent in all_agents if agent != sender_agent]
        
        if not candidate_agents:
            return []
        
        # Score candidates based on relevance and learning capacity
        agent_scores = {}
        
        for agent in candidate_agents:
            profile = self.agent_knowledge_profiles[agent]
            
            # Calculate relevance score
            relevance_score = self._calculate_knowledge_relevance(
                agent, knowledge_type, knowledge_payload, context
            )
            
            # Factor in learning receptivity
            receptivity = profile['learning_receptivity']
            
            # Factor in collaboration history
            collaboration_bonus = self._calculate_collaboration_bonus(sender_agent, agent)
            
            total_score = relevance_score * receptivity + collaboration_bonus
            agent_scores[agent] = total_score
        
        # Select top agents above threshold
        selected_agents = [
            agent for agent, score in agent_scores.items()
            if score > 0.5  # Minimum relevance threshold
        ]
        
        # Sort by score and return top 3
        selected_agents.sort(key=lambda a: agent_scores[a], reverse=True)
        
        return selected_agents[:3]
    
    def _calculate_knowledge_relevance(self,
                                     agent: str,
                                     knowledge_type: LearningExchangeType,
                                     knowledge_payload: Dict[str, Any],
                                     context: Dict[str, Any]) -> float:
        """Calculate how relevant knowledge is to a specific agent"""
        
        profile = self.agent_knowledge_profiles[agent]
        relevance_factors = []
        
        # Expertise area relevance
        knowledge_domain = self._extract_knowledge_domain(knowledge_payload, context)
        if knowledge_domain in profile['expertise_areas']:
            relevance_factors.append(0.8)
        else:
            relevance_factors.append(0.3)
        
        # Knowledge type relevance
        type_relevance = {
            LearningExchangeType.SUCCESS_PATTERN: 0.7,
            LearningExchangeType.FAILURE_ANALYSIS: 0.8,
            LearningExchangeType.ADAPTATION_STRATEGY: 0.6,
            LearningExchangeType.CONTEXT_INSIGHT: 0.5,
            LearningExchangeType.PERFORMANCE_TIP: 0.6
        }.get(knowledge_type, 0.5)
        
        relevance_factors.append(type_relevance)
        
        # Context similarity
        context_similarity = self._calculate_context_similarity(agent, context)
        relevance_factors.append(context_similarity)
        
        return statistics.mean(relevance_factors)
    
    def _extract_knowledge_domain(self, knowledge_payload: Dict[str, Any], context: Dict[str, Any]) -> str:
        """Extract domain from knowledge payload"""
        
        # Simple domain extraction - can be enhanced
        if 'goal' in context:
            goal = context['goal'].lower()
            if 'plan' in goal or 'strategy' in goal:
                return 'planning'
            elif 'execute' in goal or 'perform' in goal:
                return 'execution'
            elif 'verify' in goal or 'check' in goal:
                return 'verification'
        
        return 'general'
    
    def _calculate_context_similarity(self, agent: str, context: Dict[str, Any]) -> float:
        """Calculate context similarity for agent"""
        
        # Simplified context similarity calculation
        profile = self.agent_knowledge_profiles[agent]
        
        # Check recent collaboration contexts
        recent_contexts = [
            collab['context'] for collab in profile['collaboration_history'][-10:]
            if 'context' in collab
        ]
        
        if not recent_contexts:
            return 0.5  # Default similarity
        
        # Simple keyword-based similarity
        context_keywords = set()
        if 'goal' in context:
            context_keywords.update(context['goal'].lower().split())
        
        similarities = []
        for recent_context in recent_contexts:
            recent_keywords = set()
            if isinstance(recent_context, dict) and 'goal' in recent_context:
                recent_keywords.update(recent_context['goal'].lower().split())
            
            if context_keywords and recent_keywords:
                overlap = len(context_keywords.intersection(recent_keywords))
                total = len(context_keywords.union(recent_keywords))
                similarity = overlap / total if total > 0 else 0
                similarities.append(similarity)
        
        return statistics.mean(similarities) if similarities else 0.5
    
    def _calculate_collaboration_bonus(self, sender: str, receiver: str) -> float:
        """Calculate bonus for previous successful collaborations"""
        
        sender_profile = self.agent_knowledge_profiles[sender]
        
        # Count successful past collaborations
        successful_collabs = [
            collab for collab in sender_profile['collaboration_history']
            if collab.get('target_agent') == receiver and collab.get('success', False)
        ]
        
        return min(0.2, len(successful_collabs) * 0.05)  # Max 20% bonus
    
    async def _create_knowledge_exchange(self,
                                       sender: str,
                                       receiver: str,
                                       knowledge_type: LearningExchangeType,
                                       knowledge_payload: Dict[str, Any],
                                       context: Dict[str, Any]) -> KnowledgeExchange:
        """Create knowledge exchange record"""
        
        exchange_id = f"exchange_{sender}_{receiver}_{int(time.time())}"
        relevance_score = self._calculate_knowledge_relevance(
            receiver, knowledge_type, knowledge_payload, context
        )
        
        exchange = KnowledgeExchange(
            exchange_id=exchange_id,
            exchange_type=knowledge_type,
            sender_agent=sender,
            receiver_agent=receiver,
            knowledge_payload=knowledge_payload.copy(),
            context=context.copy(),
            relevance_score=relevance_score,
            adoption_success=False,  # To be determined during processing
            timestamp=time.time()
        )
        
        return exchange
    
    async def _process_knowledge_exchange(self, exchange: KnowledgeExchange) -> Dict[str, Any]:
        """Process a knowledge exchange and determine adoption"""
        
        # Simulate knowledge adoption decision
        # In real implementation, this might involve agent-specific logic
        
        adoption_probability = exchange.relevance_score
        
        # Factor in receiver's learning receptivity
        receiver_profile = self.agent_knowledge_profiles[exchange.receiver_agent]
        adoption_probability *= receiver_profile['learning_receptivity']
        
        # Determine adoption
        adoption_success = np.random.random() < adoption_probability
        exchange.adoption_success = adoption_success
        
        # Store exchange
        self.knowledge_exchanges.append(exchange)
        
        # Update receiver profile if adopted
        if adoption_success:
            self._update_agent_profile_from_exchange(exchange)
        
        # Calculate impact score
        impact_score = self._calculate_exchange_impact(exchange)
        
        return {
            'exchange_id': exchange.exchange_id,
            'adopted': adoption_success,
            'impact_score': impact_score,
            'relevance_score': exchange.relevance_score
        }
    
    def _update_agent_profile_from_exchange(self, exchange: KnowledgeExchange):
        """Update agent profile based on successful knowledge exchange"""
        
        receiver_profile = self.agent_knowledge_profiles[exchange.receiver_agent]
        sender_profile = self.agent_knowledge_profiles[exchange.sender_agent]
        
        # Add to receiver's knowledge
        if exchange.exchange_type == LearningExchangeType.SUCCESS_PATTERN:
            receiver_profile['successful_strategies'].append({
                'source': exchange.sender_agent,
                'pattern': exchange.knowledge_payload,
                'timestamp': exchange.timestamp
            })
        elif exchange.exchange_type == LearningExchangeType.FAILURE_ANALYSIS:
            receiver_profile['failure_learnings'].append({
                'source': exchange.sender_agent,
                'analysis': exchange.knowledge_payload,
                'timestamp': exchange.timestamp
            })
        
        # Update collaboration history
        collaboration_record = {
            'type': 'knowledge_received',
            'source_agent': exchange.sender_agent,
            'exchange_type': exchange.exchange_type.value,
            'context': exchange.context,
            'success': True,
            'timestamp': exchange.timestamp
        }
        
        receiver_profile['collaboration_history'].append(collaboration_record)
        
        # Update sender's contribution score
        sender_profile['knowledge_contribution_score'] += 0.1
        
        # Update receiver's expertise areas
        knowledge_domain = self._extract_knowledge_domain(exchange.knowledge_payload, exchange.context)
        receiver_profile['expertise_areas'].add(knowledge_domain)
    
    def _calculate_exchange_impact(self, exchange: KnowledgeExchange) -> float:
        """Calculate impact score of knowledge exchange"""
        
        if not exchange.adoption_success:
            return 0.0
        
        impact_factors = []
        
        # Relevance factor
        impact_factors.append(exchange.relevance_score)
        
        # Knowledge type factor
        type_impact = {
            LearningExchangeType.SUCCESS_PATTERN: 0.8,
            LearningExchangeType.FAILURE_ANALYSIS: 0.9,
            LearningExchangeType.ADAPTATION_STRATEGY: 0.7,
            LearningExchangeType.CONTEXT_INSIGHT: 0.6,
            LearningExchangeType.PERFORMANCE_TIP: 0.5
        }.get(exchange.exchange_type, 0.5)
        
        impact_factors.append(type_impact)
        
        # Sender expertise factor
        sender_profile = self.agent_knowledge_profiles[exchange.sender_agent]
        sender_expertise = sender_profile['knowledge_contribution_score']
        expertise_factor = min(1.0, sender_expertise / 5.0)  # Normalize to 0-1
        impact_factors.append(expertise_factor)
        
        return statistics.mean(impact_factors)
    
    async def _update_collaboration_metrics(self, exchanges: List[KnowledgeExchange], results: List[Dict]):
        """Update collaboration metrics"""
        
        self.collaboration_metrics['total_exchanges'] += len(exchanges)
        self.collaboration_metrics['successful_adoptions'] += sum(1 for r in results if r['adopted'])
        
        # Calculate collaboration effectiveness
        total_exchanges = self.collaboration_metrics['total_exchanges']
        successful_adoptions = self.collaboration_metrics['successful_adoptions']
        
        if total_exchanges > 0:
            self.collaboration_metrics['collaboration_effectiveness'] = successful_adoptions / total_exchanges
        
        # Calculate knowledge propagation rate
        recent_exchanges = [
            ex for ex in self.knowledge_exchanges
            if time.time() - ex.timestamp < 3600  # Last hour
        ]
        
        if len(recent_exchanges) > 0:
            recent_adoptions = sum(1 for ex in recent_exchanges if ex.adoption_success)
            self.collaboration_metrics['knowledge_propagation_rate'] = recent_adoptions / len(recent_exchanges)
    
    async def _analyze_strategic_consensus(self, strategic_elements: List[Dict]) -> Dict[str, Any]:
        """Analyze consensus among strategic approaches"""
        
        if len(strategic_elements) < 2:
            return {"confidence": 0.0, "consensus_areas": []}
        
        consensus_areas = []
        disagreement_areas = []
        
        # Extract common strategic themes
        all_themes = []
        provider_themes = {}
        
        for elem in strategic_elements:
            provider = elem['provider']
            strategy_data = elem['strategy_data']
            
            # Extract themes from strategy
            themes = self._extract_strategic_themes(strategy_data)
            all_themes.extend(themes)
            provider_themes[provider] = themes
        
        # Find consensus themes
        theme_counts = defaultdict(int)
        for theme in all_themes:
            theme_counts[theme] += 1
        
        total_providers = len(strategic_elements)
        
        for theme, count in theme_counts.items():
            consensus_ratio = count / total_providers
            
            if consensus_ratio >= 0.6:  # 60% agreement threshold
                consensus_areas.append({
                    'theme': theme,
                    'agreement_ratio': consensus_ratio,
                    'supporting_providers': count
                })
            elif consensus_ratio <= 0.4:  # 40% or less - disagreement
                disagreement_areas.append({
                    'theme': theme,
                    'agreement_ratio': consensus_ratio,
                    'supporting_providers': count
                })
        
        # Calculate overall consensus confidence
        if consensus_areas:
            avg_consensus = statistics.mean([area['agreement_ratio'] for area in consensus_areas])
            confidence = min(1.0, avg_consensus)
        else:
            confidence = 0.3  # Low confidence if no consensus
        
        return {
            'confidence': confidence,
            'consensus_areas': consensus_areas,
            'disagreement_areas': disagreement_areas,
            'total_providers': total_providers,
            'consensus_themes_count': len(consensus_areas)
        }
    
    def _extract_strategic_themes(self, strategy_data: Dict[str, Any]) -> List[str]:
        """Extract themes from strategic approach data"""
        
        themes = []
        
        # Extract from strategic approach
        strategic_approach = strategy_data.get('strategic_approach', {})
        
        if 'overall_methodology' in strategic_approach:
            methodology = strategic_approach['overall_methodology'].lower()
            
            # Identify key methodological themes
            if 'incremental' in methodology or 'step' in methodology:
                themes.append('incremental_approach')
            if 'comprehensive' in methodology or 'thorough' in methodology:
                themes.append('comprehensive_testing')
            if 'risk' in methodology:
                themes.append('risk_based_approach')
            if 'user' in methodology:
                themes.append('user_centric_approach')
        
        # Extract from execution phases
        phases = strategic_approach.get('execution_phases', [])
        if len(phases) >= 3:
            themes.append('multi_phase_execution')
        elif len(phases) <= 2:
            themes.append('streamlined_execution')
        
        # Extract from risk management
        risk_management = strategy_data.get('risk_management', {})
        if risk_management.get('primary_risks'):
            themes.append('proactive_risk_management')
        
        return themes
    
    async def _identify_complementary_strategies(self, strategic_elements: List[Dict]) -> Dict[str, Any]:
        """Identify complementary strategies across providers"""
        
        complementary_pairs = []
        
        for i, elem1 in enumerate(strategic_elements):
            for j, elem2 in enumerate(strategic_elements[i+1:], i+1):
                complementarity = self._assess_strategy_complementarity(elem1, elem2)
                
                if complementarity['score'] > 0.6:
                    complementary_pairs.append({
                        'provider1': elem1['provider'],
                        'provider2': elem2['provider'],
                        'complementarity_score': complementarity['score'],
                        'complementary_aspects': complementarity['aspects']
                    })
        
        return {
            'complementary_pairs': complementary_pairs,
            'total_complementarities': len(complementary_pairs),
            'highest_complementarity': max(complementary_pairs, key=lambda x: x['complementarity_score']) if complementary_pairs else None
        }
    
    def _assess_strategy_complementarity(self, elem1: Dict, elem2: Dict) -> Dict[str, Any]:
        """Assess complementarity between two strategic approaches"""
        
        strategy1 = elem1['strategy_data']
        strategy2 = elem2['strategy_data']
        
        complementary_aspects = []
        complementarity_scores = []
        
        # Check phase complementarity
        phases1 = set(p.get('phase_name', '').lower() for p in strategy1.get('strategic_approach', {}).get('execution_phases', []))
        phases2 = set(p.get('phase_name', '').lower() for p in strategy2.get('strategic_approach', {}).get('execution_phases', []))
        
        if phases1 and phases2 and not phases1.intersection(phases2):
            # Non-overlapping phases suggest complementarity
            complementary_aspects.append('non_overlapping_phases')
            complementarity_scores.append(0.8)
        
        # Check risk focus complementarity
        risks1 = set(strategy1.get('risk_management', {}).get('primary_risks', []))
        risks2 = set(strategy2.get('risk_management', {}).get('primary_risks', []))
        
        if risks1 and risks2:
            risk_overlap = len(risks1.intersection(risks2)) / len(risks1.union(risks2))
            if risk_overlap < 0.5:  # Different risk focuses
                complementary_aspects.append('different_risk_focuses')
                complementarity_scores.append(0.7)
        
        # Check methodology complementarity
        methodology1 = strategy1.get('strategic_approach', {}).get('overall_methodology', '').lower()
        methodology2 = strategy2.get('strategic_approach', {}).get('overall_methodology', '').lower()
        
        if methodology1 and methodology2:
            # Check for complementary methodologies
            if ('comprehensive' in methodology1 and 'focused' in methodology2) or \
               ('broad' in methodology1 and 'deep' in methodology2):
                complementary_aspects.append('methodology_complementarity')
                complementarity_scores.append(0.6)
        
        overall_score = statistics.mean(complementarity_scores) if complementarity_scores else 0.0
        
        return {
            'score': overall_score,
            'aspects': complementary_aspects
        }
    
    async def _generate_collaborative_recommendations(self,
                                                   strategic_elements: List[Dict],
                                                   consensus_insights: Dict[str, Any],
                                                   complementary_analysis: Dict[str, Any]) -> List[str]:
        """Generate collaborative recommendations based on analysis"""
        
        recommendations = []
        
        # Consensus-based recommendations
        consensus_areas = consensus_insights.get('consensus_areas', [])
        if consensus_areas:
            high_consensus = [area for area in consensus_areas if area['agreement_ratio'] > 0.8]
            if high_consensus:
                recommendations.append(f"Strong consensus on {len(high_consensus)} strategic themes - prioritize these approaches")
        
        disagreement_areas = consensus_insights.get('disagreement_areas', [])
        if disagreement_areas:
            recommendations.append(f"Consider A/B testing for {len(disagreement_areas)} disputed approaches")
        
        # Complementarity-based recommendations
        complementary_pairs = complementary_analysis.get('complementary_pairs', [])
        if complementary_pairs:
            best_pair = max(complementary_pairs, key=lambda x: x['complementarity_score'])
            recommendations.append(f"Combine approaches from {best_pair['provider1']} and {best_pair['provider2']} for enhanced coverage")
        
        # Provider diversity recommendations
        if len(strategic_elements) >= 3:
            recommendations.append("Leverage multi-provider diversity for comprehensive strategy")
        
        # Risk mitigation recommendations
        all_risks = []
        for elem in strategic_elements:
            risks = elem['strategy_data'].get('risk_management', {}).get('primary_risks', [])
            all_risks.extend(risks)
        
        unique_risks = list(set(all_risks))
        if len(unique_risks) > len(strategic_elements):
            recommendations.append(f"Comprehensive risk coverage identified - {len(unique_risks)} unique risks addressed")
        
        return recommendations
    
    async def _knowledge_maintenance_loop(self):
        """Background maintenance of knowledge exchanges"""
        
        while True:
            try:
                await asyncio.sleep(300.0)  # Every 5 minutes
                
                current_time = time.time()
                
                # Clean up old exchanges
                cutoff_time = current_time - self.retention_period
                
                # Remove expired exchanges
                valid_exchanges = []
                for exchange in self.knowledge_exchanges:
                    if exchange.timestamp >= cutoff_time:
                        valid_exchanges.append(exchange)
                
                self.knowledge_exchanges.clear()
                self.knowledge_exchanges.extend(valid_exchanges)
                
                # Update agent learning receptivity based on recent performance
                await self._update_learning_receptivity()
                
                logger.debug(f"Knowledge maintenance: {len(valid_exchanges)} exchanges retained")
                
            except Exception as e:
                logger.error(f"Knowledge maintenance error: {e}")
                await asyncio.sleep(600.0)
    
    async def _collective_insight_generation_loop(self):
        """Background generation of collective insights"""
        
        while True:
            try:
                await asyncio.sleep(600.0)  # Every 10 minutes
                
                if len(self.knowledge_exchanges) >= 20:  # Need sufficient data
                    await self._generate_periodic_insights()
                
            except Exception as e:
                logger.error(f"Collective insight generation error: {e}")
                await asyncio.sleep(1200.0)
    
    async def _update_learning_receptivity(self):
        """Update learning receptivity based on recent adoption success"""
        
        current_time = time.time()
        recent_cutoff = current_time - 3600  # Last hour
        
        for agent_id, profile in self.agent_knowledge_profiles.items():
            # Find recent exchanges for this agent
            recent_exchanges = [
                ex for ex in self.knowledge_exchanges
                if (ex.receiver_agent == agent_id and 
                    ex.timestamp >= recent_cutoff)
            ]
            
            if recent_exchanges:
                # Calculate recent adoption rate
                adoptions = sum(1 for ex in recent_exchanges if ex.adoption_success)
                adoption_rate = adoptions / len(recent_exchanges)
                
                # Adjust receptivity
                if adoption_rate > 0.8:
                    profile['learning_receptivity'] = min(1.0, profile['learning_receptivity'] + 0.1)
                elif adoption_rate < 0.3:
                    profile['learning_receptivity'] = max(0.1, profile['learning_receptivity'] - 0.1)
    
    async def _generate_periodic_insights(self):
        """Generate periodic collective insights"""
        
        # Analyze recent collaboration patterns
        recent_exchanges = [
            ex for ex in self.knowledge_exchanges
            if time.time() - ex.timestamp < 3600  # Last hour
        ]
        
        if len(recent_exchanges) < 10:
            return
        
        # Identify most effective knowledge types
        type_effectiveness = defaultdict(lambda: {'total': 0, 'adopted': 0})
        
        for exchange in recent_exchanges:
            exchange_type = exchange.exchange_type
            type_effectiveness[exchange_type]['total'] += 1
            if exchange.adoption_success:
                type_effectiveness[exchange_type]['adopted'] += 1
        
        most_effective_types = []
        for exchange_type, stats in type_effectiveness.items():
            if stats['total'] >= 3:  # Minimum sample size
                adoption_rate = stats['adopted'] / stats['total']
                if adoption_rate > 0.7:
                    most_effective_types.append({
                        'type': exchange_type.value,
                        'adoption_rate': adoption_rate,
                        'sample_size': stats['total']
                    })
        
        if most_effective_types:
            insight = CollectiveInsight(
                insight_id=f"effectiveness_insight_{int(time.time())}",
                insight_description=f"Most effective knowledge types: {', '.join([t['type'] for t in most_effective_types])}",
                contributing_agents=set(ex.sender_agent for ex in recent_exchanges),
                evidence_sources=[{'effective_types': most_effective_types}],
                confidence_level=0.8,
                applicability_scope="knowledge_sharing_optimization",
                validation_status="auto_generated"
            )
            
            self.collective_insights[insight.insight_id] = insight
            self.collaboration_metrics['collective_insights_generated'] += 1
    
    def get_collaboration_analytics(self) -> Dict[str, Any]:
        """Get comprehensive collaboration analytics"""
        
        if not self.knowledge_exchanges:
            return {"message": "No collaboration data available"}
        
        total_exchanges = len(self.knowledge_exchanges)
        successful_adoptions = sum(1 for ex in self.knowledge_exchanges if ex.adoption_success)
        
        # Agent participation analytics
        agent_participation = defaultdict(lambda: {'sent': 0, 'received': 0, 'adopted': 0})
        
        for exchange in self.knowledge_exchanges:
            agent_participation[exchange.sender_agent]['sent'] += 1
            agent_participation[exchange.receiver_agent]['received'] += 1
            if exchange.adoption_success:
                agent_participation[exchange.receiver_agent]['adopted'] += 1
        
        # Knowledge type effectiveness
        type_effectiveness = defaultdict(lambda: {'total': 0, 'adopted': 0})
        for exchange in self.knowledge_exchanges:
            type_effectiveness[exchange.exchange_type]['total'] += 1
            if exchange.adoption_success:
                type_effectiveness[exchange.exchange_type]['adopted'] += 1
        
        type_stats = {}
        for exchange_type, stats in type_effectiveness.items():
            if stats['total'] > 0:
                type_stats[exchange_type.value] = {
                    'total_exchanges': stats['total'],
                    'adoption_rate': stats['adopted'] / stats['total']
                }
        
        return {
            'collaboration_metrics': self.collaboration_metrics,
            'total_exchanges': total_exchanges,
            'overall_adoption_rate': successful_adoptions / total_exchanges if total_exchanges > 0 else 0,
            'agent_participation': dict(agent_participation),
            'knowledge_type_effectiveness': type_stats,
            'collective_insights_count': len(self.collective_insights),
            'active_collaborations': len(self.active_collaborations),
            'top_contributors': self._identify_top_contributors(),
            'collaboration_health': self._assess_collaboration_health()
        }
    
    def _identify_top_contributors(self) -> List[Dict[str, Any]]:
        """Identify top knowledge contributors"""
        
        contributor_scores = defaultdict(float)
        
        for agent_id, profile in self.agent_knowledge_profiles.items():
            contributor_scores[agent_id] = profile['knowledge_contribution_score']
        
        # Sort by contribution score
        sorted_contributors = sorted(contributor_scores.items(), key=lambda x: x[1], reverse=True)
        
        return [
            {'agent_id': agent_id, 'contribution_score': score}
            for agent_id, score in sorted_contributors[:5]  # Top 5
        ]
    
    def _assess_collaboration_health(self) -> Dict[str, Any]:
        """Assess overall health of collaborative learning"""
        
        health_factors = []
        
        # Exchange frequency
        recent_exchanges = [
            ex for ex in self.knowledge_exchanges
            if time.time() - ex.timestamp < 3600  # Last hour
        ]
        
        exchange_frequency = len(recent_exchanges) / 60.0  # Per minute
        frequency_health = min(1.0, exchange_frequency / 0.1)  # Target: 0.1 per minute
        health_factors.append(frequency_health)
        
        # Adoption rate health
        adoption_health = self.collaboration_metrics.get('collaboration_effectiveness', 0.5)
        health_factors.append(adoption_health)
        
        # Agent participation diversity
        participating_agents = len(self.agent_knowledge_profiles)
        diversity_health = min(1.0, participating_agents / 5.0)  # Target: 5+ agents
        health_factors.append(diversity_health)
        
        # Knowledge type diversity
        types_used = set()
        for exchange in self.knowledge_exchanges[-100:]:  # Last 100 exchanges
            types_used.add(exchange.exchange_type)
        
        type_diversity_health = len(types_used) / len(LearningExchangeType)
        health_factors.append(type_diversity_health)
        
        overall_health = statistics.mean(health_factors) if health_factors else 0.0
        
        return {
            'overall_health_score': overall_health,
            'exchange_frequency_health': frequency_health,
            'adoption_rate_health': adoption_health,
            'participation_diversity_health': diversity_health,
            'knowledge_type_diversity_health': type_diversity_health,
            'recommendations': self._generate_health_recommendations(overall_health)
        }
    
    def _generate_health_recommendations(self, health_score: float) -> List[str]:
        """Generate recommendations to improve collaboration health"""
        
        recommendations = []
        
        if health_score < 0.5:
            recommendations.append("Increase knowledge sharing frequency between agents")
            recommendations.append("Focus on improving knowledge adoption rates")
        
        if len(self.agent_knowledge_profiles) < 3:
            recommendations.append("Encourage more agents to participate in collaborative learning")
        
        if self.collaboration_metrics.get('collaboration_effectiveness', 0) < 0.6:
            recommendations.append("Improve knowledge relevance matching between agents")
            recommendations.append("Enhance learning receptivity through better incentives")
        
        return recommendations
    
    # Additional helper methods for collaborative problem solving
    
    async def _gather_agent_perspectives(self,
                                       problem: str,
                                       agents: List[str],
                                       context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Gather individual perspectives from participating agents"""
        
        perspectives = []
        
        for agent in agents:
            # Simulate gathering agent perspective
            # In real implementation, this would query actual agents
            
            profile = self.agent_knowledge_profiles[agent]
            
            perspective = {
                'agent_id': agent,
                'problem_understanding': f"Agent {agent} perspective on: {problem}",
                'proposed_approach': f"Approach based on {agent} expertise",
                'risk_assessment': f"Risks identified by {agent}",
                'confidence': min(1.0, profile['knowledge_contribution_score'] / 2.0),
                'expertise_areas': list(profile['expertise_areas'])
            }
            
            perspectives.append(perspective)
        
        return perspectives
    
    async def _analyze_perspective_diversity(self, perspectives: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze diversity of perspectives"""
        
        if len(perspectives) < 2:
            return {"diversity_score": 0.0, "diversity_factors": []}
        
        diversity_factors = []
        
        # Expertise diversity
        all_expertise = set()
        for perspective in perspectives:
            all_expertise.update(perspective['expertise_areas'])
        
        expertise_diversity = len(all_expertise) / (len(perspectives) * 2)  # Normalize
        diversity_factors.append(expertise_diversity)
        
        # Confidence diversity
        confidences = [p['confidence'] for p in perspectives]
        confidence_std = np.std(confidences) if len(confidences) > 1 else 0
        confidence_diversity = min(1.0, confidence_std * 2)  # Normalize
        diversity_factors.append(confidence_diversity)
        
        overall_diversity = statistics.mean(diversity_factors)
        
        return {
            'diversity_score': overall_diversity,
            'diversity_factors': diversity_factors,
            'expertise_coverage': len(all_expertise),
            'perspective_count': len(perspectives)
        }
    
    async def _synthesize_collective_solution(self,
                                            perspectives: List[Dict[str, Any]],
                                            diversity_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Synthesize collective solution from individual perspectives"""
        
        # Weight perspectives by confidence and expertise
        weighted_approaches = []
        total_weight = 0
        
        for perspective in perspectives:
            weight = perspective['confidence'] * (1 + len(perspective['expertise_areas']) * 0.1)
            weighted_approaches.append({
                'approach': perspective['proposed_approach'],
                'weight': weight,
                'agent': perspective['agent_id']
            })
            total_weight += weight
        
        # Normalize weights
        for approach in weighted_approaches:
            approach['normalized_weight'] = approach['weight'] / total_weight if total_weight > 0 else 0
        
        # Create synthesized solution
        collective_solution = {
            'synthesized_approach': "Collective solution combining multiple agent perspectives",
            'contributing_perspectives': len(perspectives),
            'primary_approach': max(weighted_approaches, key=lambda x: x['weight'])['approach'] if weighted_approaches else "No clear approach",
            'confidence_score': statistics.mean([p['confidence'] for p in perspectives]),
            'expertise_coverage': diversity_analysis.get('expertise_coverage', 0),
            'weighted_contributions': weighted_approaches
        }
        
        return collective_solution
    
    async def _validate_through_consensus(self,
                                        solution: Dict[str, Any],
                                        agents: List[str]) -> Dict[str, Any]:
        """Validate solution through agent consensus"""
        
        # Simulate consensus validation
        # In real implementation, agents would evaluate the proposed solution
        
        consensus_scores = []
        
        for agent in agents:
            profile = self.agent_knowledge_profiles[agent]
            
            # Simulate agent evaluation of solution
            base_score = 0.7  # Base acceptance
            expertise_bonus = len(profile['expertise_areas']) * 0.05
            contribution_bonus = profile['knowledge_contribution_score'] * 0.1
            
            agent_consensus = min(1.0, base_score + expertise_bonus + contribution_bonus)
            consensus_scores.append(agent_consensus)
        
        overall_consensus = statistics.mean(consensus_scores)
        
        return {
            'consensus_score': overall_consensus,
            'individual_scores': {agent: score for agent, score in zip(agents, consensus_scores)},
            'consensus_achieved': overall_consensus > self.collaboration_threshold,
            'validation_method': 'agent_consensus'
        }
    
    # Pattern analysis methods
    
    async def _analyze_pattern_commonalities(self,
                                           pattern_data: Dict[str, Any],
                                           source_agents: List[str]) -> List[Dict[str, Any]]:
        """Analyze commonalities in patterns across agents"""
        
        commonalities = []
        
        # Extract patterns from data
        agent_patterns = {}
        for agent in source_agents:
            agent_key = f"agent_{agent}_patterns"
            if agent_key in pattern_data:
                agent_patterns[agent] = pattern_data[agent_key]
        
        if len(agent_patterns) < 2:
            return commonalities
        
        # Find common elements
        all_pattern_elements = []
        for agent, patterns in agent_patterns.items():
            if isinstance(patterns, list):
                all_pattern_elements.extend(patterns)
        
        # Group similar patterns
        element_counts = defaultdict(int)
        for element in all_pattern_elements:
            if isinstance(element, dict) and 'type' in element:
                element_counts[element['type']] += 1
        
        # Identify commonalities (appear in multiple agents)
        for pattern_type, count in element_counts.items():
            if count >= 2:  # At least 2 agents
                commonalities.append({
                    'pattern_type': pattern_type,
                    'agent_count': count,
                    'commonality_strength': count / len(source_agents)
                })
        
        return commonalities
    
    async def _identify_unique_contributions(self,
                                           pattern_data: Dict[str, Any],
                                           source_agents: List[str]) -> List[Dict[str, Any]]:
        """Identify unique contributions from each agent"""
        
        unique_contributions = []
        
        # Extract agent-specific patterns
        for agent in source_agents:
            agent_key = f"agent_{agent}_patterns"
            if agent_key in pattern_data:
                agent_patterns = pattern_data[agent_key]
                
                # Find patterns unique to this agent
                unique_patterns = []
                if isinstance(agent_patterns, list):
                    for pattern in agent_patterns:
                        if self._is_unique_pattern(pattern, pattern_data, agent, source_agents):
                            unique_patterns.append(pattern)
                
                if unique_patterns:
                    unique_contributions.append({
                        'agent': agent,
                        'unique_patterns': unique_patterns,
                        'contribution_count': len(unique_patterns)
                    })
        
        return unique_contributions
    
    def _is_unique_pattern(self,
                          pattern: Any,
                          pattern_data: Dict[str, Any],
                          current_agent: str,
                          all_agents: List[str]) -> bool:
        """Check if a pattern is unique to the current agent"""
        
        if not isinstance(pattern, dict) or 'type' not in pattern:
            return False
        
        pattern_type = pattern['type']
        
        # Check if this pattern type appears in other agents
        for other_agent in all_agents:
            if other_agent == current_agent:
                continue
            
            other_agent_key = f"agent_{other_agent}_patterns"
            if other_agent_key in pattern_data:
                other_patterns = pattern_data[other_agent_key]
                
                if isinstance(other_patterns, list):
                    for other_pattern in other_patterns:
                        if (isinstance(other_pattern, dict) and 
                            other_pattern.get('type') == pattern_type):
                            return False  # Not unique
        
        return True  # Unique to current agent
    
    async def _synthesize_enhanced_pattern(self,
                                         commonalities: List[Dict[str, Any]],
                                         unique_contributions: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Synthesize enhanced pattern from commonalities and unique contributions"""
        
        enhanced_pattern = {
            'synthesis_timestamp': time.time(),
            'common_elements': commonalities,
            'unique_elements': unique_contributions,
            'enhancement_score': 0.0,
            'confidence': 0.0
        }
        
        # Calculate enhancement score
        commonality_score = len(commonalities) * 0.3
        uniqueness_score = sum(contrib['contribution_count'] for contrib in unique_contributions) * 0.1
        enhanced_pattern['enhancement_score'] = commonality_score + uniqueness_score
        
        # Calculate confidence
        if commonalities and unique_contributions:
            confidence = min(1.0, (len(commonalities) + len(unique_contributions)) / 10.0)
        else:
            confidence = 0.5
        
        enhanced_pattern['confidence'] = confidence
        
        return enhanced_pattern
    
    async def _distribute_enhanced_pattern(self,
                                         enhanced_pattern: Dict[str, Any],
                                         target_agents: List[str]) -> Dict[str, Any]:
        """Distribute enhanced pattern to target agents"""
        
        distribution_results = []
        
        for agent in target_agents:
            # Simulate pattern distribution
            # In real implementation, this would update agent knowledge
            
            profile = self.agent_knowledge_profiles[agent]
            
            # Add enhanced pattern to agent's knowledge
            if 'enhanced_patterns' not in profile:
                profile['enhanced_patterns'] = []
            
            profile['enhanced_patterns'].append({
                'pattern': enhanced_pattern,
                'received_timestamp': time.time(),
                'source': 'collaborative_synthesis'
            })
            
            distribution_results.append({
                'agent': agent,
                'distribution_success': True,
                'timestamp': time.time()
            })
        
        success_count = sum(1 for result in distribution_results if result['distribution_success'])
        success_rate = success_count / len(target_agents) if target_agents else 0
        
        return {
            'distribution_results': distribution_results,
            'success_rate': success_rate,
            'agents_updated': success_count
        }
