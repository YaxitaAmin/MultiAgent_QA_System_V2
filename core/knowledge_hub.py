"""
Universal Knowledge Hub for AMAPI System
Dynamic knowledge management without hardcoded domain assumptions
Uses LLM intelligence to build and organize knowledge contextually
"""

import time
import asyncio
import json
import numpy as np
from typing import Dict, Any, List, Optional, Tuple, Set, Union
from dataclasses import dataclass, field
from collections import defaultdict, deque
from enum import Enum
import statistics
import hashlib
from loguru import logger

# Import LLM interface for dynamic knowledge processing
from .llm_interface import EnhancedLLMInterface, TaskType, LLMResponse

class KnowledgeType(Enum):
    """Types of knowledge discovered dynamically"""
    PROCEDURAL = "procedural"
    CONTEXTUAL = "contextual"
    DOMAIN_SPECIFIC = "domain_specific"
    PATTERN_BASED = "pattern_based"
    ERROR_RECOVERY = "error_recovery"
    OPTIMIZATION = "optimization"
    ADAPTIVE = "adaptive"

class KnowledgeRelevance(Enum):
    """Relevance levels for knowledge retrieval"""
    HIGHLY_RELEVANT = "highly_relevant"
    MODERATELY_RELEVANT = "moderately_relevant"
    POTENTIALLY_RELEVANT = "potentially_relevant"
    CONTEXTUALLY_RELEVANT = "contextually_relevant"

class KnowledgeValidationStatus(Enum):
    """Knowledge validation status"""
    VALIDATED = "validated"
    PENDING_VALIDATION = "pending_validation"
    INVALIDATED = "invalidated"
    NEEDS_UPDATE = "needs_update"

@dataclass
class KnowledgeEntry:
    """Dynamic knowledge entry"""
    knowledge_id: str
    knowledge_type: KnowledgeType
    title: str
    description: str
    content: Dict[str, Any]
    source_contexts: List[Dict[str, Any]] = field(default_factory=list)
    relevance_tags: Set[str] = field(default_factory=set)
    confidence_score: float = 0.7
    usage_count: int = 0
    success_rate: float = 0.0
    validation_status: KnowledgeValidationStatus = KnowledgeValidationStatus.PENDING_VALIDATION
    created_timestamp: float = field(default_factory=time.time)
    last_updated: float = field(default_factory=time.time)
    last_accessed: float = field(default_factory=time.time)

@dataclass
class KnowledgeQuery:
    """Knowledge query structure"""
    query_id: str
    query_text: str
    context: Dict[str, Any]
    query_intent: str
    desired_knowledge_types: List[KnowledgeType] = field(default_factory=list)
    relevance_threshold: float = 0.5
    max_results: int = 10

@dataclass
class KnowledgeRetrieval:
    """Knowledge retrieval result"""
    query_id: str
    retrieved_entries: List[KnowledgeEntry]
    relevance_scores: Dict[str, float]
    retrieval_confidence: float
    retrieval_reasoning: str
    knowledge_gaps: List[str] = field(default_factory=list)
    suggested_learning: List[str] = field(default_factory=list)

class UniversalKnowledgeHub:
    """
    Production-ready knowledge hub that dynamically builds knowledge
    without hardcoded domain assumptions using LLM intelligence
    """
    
    def __init__(self, 
                 llm_interface: EnhancedLLMInterface,
                 knowledge_retention_limit: int = 5000,
                 knowledge_validation_interval: float = 3600.0):
        
        self.llm_interface = llm_interface
        self.retention_limit = knowledge_retention_limit
        self.validation_interval = knowledge_validation_interval
        
        # Dynamic knowledge storage
        self.knowledge_entries: Dict[str, KnowledgeEntry] = {}
        self.knowledge_index: Dict[str, Set[str]] = defaultdict(set)  # tag -> knowledge_ids
        self.knowledge_relationships: Dict[str, Dict[str, float]] = defaultdict(dict)
        
        # Query and retrieval tracking
        self.query_history = deque(maxlen=1000)
        self.retrieval_analytics = {
            'total_queries': 0,
            'successful_retrievals': 0,
            'knowledge_gaps_identified': 0,
            'new_knowledge_created': 0,
            'knowledge_validation_rate': 0.0
        }
        
        # Dynamic learning mechanisms
        self.emerging_knowledge_domains = defaultdict(lambda: {
            'entry_count': 0,
            'avg_confidence': 0.0,
            'usage_frequency': 0,
            'validation_success_rate': 0.0
        })
        
        # Knowledge evolution tracking
        self.knowledge_evolution = {
            'creation_velocity': deque(maxlen=24),  # Last 24 hours
            'validation_accuracy': deque(maxlen=100),
            'retrieval_effectiveness': deque(maxlen=100),
            'domain_expansion_rate': 0.0
        }
        
        # Start background processes
        asyncio.create_task(self._knowledge_maintenance_loop())
        asyncio.create_task(self._knowledge_validation_loop())
        asyncio.create_task(self._knowledge_relationship_analysis_loop())
        
        logger.info("Universal Knowledge Hub initialized")
    
    async def retrieve_relevant_knowledge(self, 
                                        query_text: str,
                                        context: Dict[str, Any],
                                        knowledge_types: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Retrieve relevant knowledge using dynamic LLM-driven analysis
        No hardcoded retrieval rules - everything determined contextually
        """
        
        retrieval_start = time.time()
        query_id = f"query_{int(time.time())}_{hash(query_text) % 10000}"
        
        logger.info(f"Retrieving knowledge for: {query_text[:100]}...")
        
        try:
            # Phase 1: LLM-driven query analysis
            query_analysis = await self._llm_analyze_knowledge_query(
                query_text, context, knowledge_types
            )
            
            # Phase 2: Dynamic knowledge matching
            knowledge_matches = await self._llm_match_knowledge_dynamically(
                query_text, query_analysis, context
            )
            
            # Phase 3: Relevance scoring and ranking
            scored_knowledge = await self._llm_score_knowledge_relevance(
                query_text, knowledge_matches, context
            )
            
            # Phase 4: Knowledge gap identification
            knowledge_gaps = await self._llm_identify_knowledge_gaps(
                query_text, scored_knowledge, context
            )
            
            # Phase 5: Learning recommendations
            learning_recommendations = await self._llm_generate_learning_recommendations(
                query_text, knowledge_gaps, context
            )
            
            # Compile retrieval result
            retrieval_result = {
                'query_id': query_id,
                'retrieved_knowledge': scored_knowledge.get('relevant_knowledge', []),
                'retrieval_confidence': scored_knowledge.get('overall_confidence', 0.5),
                'retrieval_reasoning': scored_knowledge.get('retrieval_reasoning', ''),
                'knowledge_gaps': knowledge_gaps.get('identified_gaps', []),
                'learning_recommendations': learning_recommendations.get('recommendations', []),
                'query_analysis': query_analysis,
                'retrieval_metadata': {
                    'retrieval_time': time.time() - retrieval_start,
                    'knowledge_entries_analyzed': len(self.knowledge_entries),
                    'domains_searched': len(query_analysis.get('relevant_domains', [])),
                    'llm_provider': scored_knowledge.get('llm_provider', 'unknown')
                }
            }
            
            # Update tracking and analytics
            await self._update_retrieval_analytics(query_id, query_text, retrieval_result)
            
            logger.info(f"Knowledge retrieved: {len(retrieval_result['retrieved_knowledge'])} entries")
            
            return retrieval_result
            
        except Exception as e:
            logger.error(f"Knowledge retrieval failed: {e}")
            return await self._create_fallback_knowledge_retrieval(query_text, context)

    async def learn_and_store_knowledge(self,
                                      source_data: Dict[str, Any],
                                      learning_context: Dict[str, Any],
                                      knowledge_source: str = "dynamic_learning") -> Dict[str, Any]:
        """
        Learn and store knowledge from source data using LLM analysis
        Dynamically identifies knowledge without domain assumptions
        """
        
        learning_start = time.time()
        
        logger.info(f"Learning knowledge from source: {knowledge_source}")
        
        try:
            # Phase 1: LLM-driven knowledge extraction
            knowledge_extraction = await self._llm_extract_knowledge_from_source(
                source_data, learning_context, knowledge_source
            )
            
            # Phase 2: Knowledge structure analysis
            knowledge_structuring = await self._llm_structure_extracted_knowledge(
                knowledge_extraction, learning_context
            )
            
            # Phase 3: Knowledge validation and confidence assessment
            knowledge_validation = await self._llm_validate_extracted_knowledge(
                knowledge_structuring, source_data, learning_context
            )
            
            # Phase 4: Knowledge storage and indexing
            storage_results = await self._store_validated_knowledge(
                knowledge_validation, learning_context
            )
            
            # Phase 5: Knowledge relationship discovery
            relationship_updates = await self._update_knowledge_relationships(
                storage_results, learning_context
            )
            
            learning_result = {
                'learning_session_id': f"learning_{int(time.time())}",
                'knowledge_entries_created': len(storage_results.get('created_entries', [])),
                'knowledge_types_identified': len(knowledge_extraction.get('knowledge_types', [])),
                'validation_confidence': knowledge_validation.get('overall_confidence', 0.5),
                'storage_success': storage_results.get('success', False),
                'new_relationships_discovered': len(relationship_updates.get('new_relationships', [])),
                'learning_time': time.time() - learning_start,
                'created_knowledge_ids': [entry['knowledge_id'] for entry in storage_results.get('created_entries', [])],
                'learning_insights': {
                    'extraction_method': knowledge_extraction.get('extraction_method', ''),
                    'knowledge_domains': knowledge_extraction.get('domains_identified', []),
                    'confidence_factors': knowledge_validation.get('confidence_factors', []),
                    'validation_method': knowledge_validation.get('validation_method', '')
                }
            }
            
            # Update learning analytics
            await self._update_learning_analytics(learning_result)
            
            logger.info(f"Knowledge learning completed: {learning_result['knowledge_entries_created']} entries created")
            
            return learning_result
            
        except Exception as e:
            logger.error(f"Knowledge learning failed: {e}")
            return {"success": False, "error": str(e), "knowledge_entries_created": 0}
    
    async def _llm_analyze_knowledge_query(self,
                                         query_text: str,
                                         context: Dict[str, Any],
                                         knowledge_types: Optional[List[str]]) -> Dict[str, Any]:
        """Use LLM to analyze knowledge query without domain assumptions"""
        
        analysis_prompt = f"""Analyze this knowledge query to understand what information is being sought.

QUERY: {query_text}
CONTEXT: {json.dumps(context, indent=2)}
REQUESTED_KNOWLEDGE_TYPES: {knowledge_types or 'Any relevant knowledge'}

Analyze the query from first principles - what knowledge would be most valuable?

{{
    "query_analysis": {{
        "primary_intent": "What is the main information need",
        "secondary_intents": ["Additional information that might be valuable"],
        "knowledge_domains": ["What domains of knowledge are relevant"],
        "information_types_needed": [
            {{
                "type": "procedural|contextual|domain_specific|pattern_based|error_recovery|optimization|adaptive",
                "priority": 1-5,
                "description": "Why this type of information is needed",
                "specificity_level": "general|specific|highly_specific"
            }}
        ],
        "context_dependencies": ["What contextual factors affect information needs"],
        "urgency_level": "low|medium|high|critical",
        "complexity_level": "simple|moderate|complex|very_complex"
    }},
    "retrieval_strategy": {{
        "search_approach": "How to find the most relevant information",
        "relevance_criteria": ["What makes information relevant for this query"],
        "filtering_priorities": ["How to prioritize information"],
        "context_weighting": "How much context should influence results"
    }},
    "expected_knowledge_characteristics": {{
        "recency_importance": 0.0-1.0,
        "accuracy_importance": 0.0-1.0,
        "completeness_importance": 0.0-1.0,
        "actionability_importance": 0.0-1.0
    }},
    "analysis_confidence": 0.0-1.0,
    "reasoning": "Detailed explanation of query analysis approach"
}}

Analyze the knowledge query:"""

        response = await self.llm_interface.generate_response_async(
            prompt=analysis_prompt,
            task_type=TaskType.ANALYSIS,
            agent_id="KnowledgeHub",
            context=context,
            require_json_response=True,
            temperature=0.1
        )
        
        return self._parse_llm_json_response(response, "query_analysis")
    
    async def _llm_match_knowledge_dynamically(self,
                                             query_text: str,
                                             query_analysis: Dict[str, Any],
                                             context: Dict[str, Any]) -> Dict[str, Any]:
        """Use LLM to dynamically match knowledge entries to query"""
        
        if not self.knowledge_entries:
            return {"matched_entries": [], "matching_confidence": 0.0, "matching_reasoning": "No knowledge entries available"}
        
        # Prepare knowledge entries for LLM analysis
        knowledge_summaries = []
        entry_mapping = {}
        
        for idx, (knowledge_id, entry) in enumerate(list(self.knowledge_entries.items())[:50]):  # Analyze top 50 entries
            summary = {
                'index': idx,
                'title': entry.title,
                'description': entry.description[:200],  # Truncate for LLM context
                'knowledge_type': entry.knowledge_type.value,
                'tags': list(entry.relevance_tags)[:10],  # Top 10 tags
                'confidence': entry.confidence_score,
                'success_rate': entry.success_rate
            }
            knowledge_summaries.append(summary)
            entry_mapping[idx] = knowledge_id
        
        matching_prompt = f"""Match knowledge entries to this query based on relevance and utility.

QUERY: {query_text}
QUERY_ANALYSIS: {json.dumps(query_analysis, indent=2)}
CONTEXT: {json.dumps(context, indent=2)}

AVAILABLE KNOWLEDGE ENTRIES:
{json.dumps(knowledge_summaries, indent=2)}

Find the most relevant knowledge entries:

{{
    "knowledge_matching": [
        {{
            "entry_index": "index from available entries",
            "relevance_score": 0.0-1.0,
            "relevance_reasoning": "Why this knowledge is relevant",
            "utility_score": 0.0-1.0,
            "utility_reasoning": "How useful this knowledge would be",
            "context_alignment": 0.0-1.0,
            "potential_applications": ["How this knowledge could be applied"]
        }}
    ],
    "matching_strategy": "Explanation of matching approach used",
    "coverage_assessment": {{
        "query_coverage": 0.0-1.0,
        "uncovered_aspects": ["Aspects of query not covered by available knowledge"],
        "knowledge_redundancy": ["Overlapping knowledge areas identified"]
    }},
    "matching_confidence": 0.0-1.0
}}

Match the knowledge:"""

        response = await self.llm_interface.generate_response_async(
            prompt=matching_prompt,
            task_type=TaskType.RESEARCH,
            agent_id="KnowledgeHub",
            context={"query": query_text, "analysis": query_analysis},
            require_json_response=True,
            temperature=0.15
        )
        
        matching_result = self._parse_llm_json_response(response, "knowledge_matching")
        
        # Convert matched indices back to knowledge entries
        matched_knowledge = []
        for match in matching_result.get('knowledge_matching', []):
            try:
                entry_index = int(match.get('entry_index', -1))
                if entry_index in entry_mapping:
                    knowledge_id = entry_mapping[entry_index]
                    knowledge_entry = self.knowledge_entries[knowledge_id]
                    
                    # Update access tracking
                    knowledge_entry.last_accessed = time.time()
                    knowledge_entry.usage_count += 1
                    
                    matched_knowledge.append({
                        'knowledge_entry': knowledge_entry,
                        'match_data': match
                    })
            except:
                continue
        
        matching_result['matched_knowledge'] = matched_knowledge
        
        return matching_result
    
    async def _llm_score_knowledge_relevance(self,
                                           query_text: str,
                                           knowledge_matches: Dict[str, Any],
                                           context: Dict[str, Any]) -> Dict[str, Any]:
        """Use LLM to score and rank knowledge relevance"""
        
        matched_knowledge = knowledge_matches.get('matched_knowledge', [])
        
        if not matched_knowledge:
            return {
                "relevant_knowledge": [],
                "overall_confidence": 0.0,
                "retrieval_reasoning": "No knowledge matches found",
                "llm_provider": "none"
            }
        
        # Prepare matched knowledge for scoring
        knowledge_for_scoring = []
        for idx, match_data in enumerate(matched_knowledge):
            knowledge_entry = match_data['knowledge_entry']
            match_info = match_data['match_data']
            
            scoring_data = {
                'index': idx,
                'title': knowledge_entry.title,
                'description': knowledge_entry.description,
                'knowledge_type': knowledge_entry.knowledge_type.value,
                'confidence_score': knowledge_entry.confidence_score,
                'success_rate': knowledge_entry.success_rate,
                'usage_count': knowledge_entry.usage_count,
                'initial_relevance': match_info.get('relevance_score', 0.5),
                'initial_utility': match_info.get('utility_score', 0.5),
                'validation_status': knowledge_entry.validation_status.value
            }
            knowledge_for_scoring.append(scoring_data)
        
        scoring_prompt = f"""Score and rank these knowledge entries for the query, considering all quality factors.

QUERY: {query_text}
CONTEXT: {json.dumps(context, indent=2)}

KNOWLEDGE ENTRIES TO SCORE:
{json.dumps(knowledge_for_scoring, indent=2)}

Score and rank the knowledge:

{{
    "knowledge_scoring": [
        {{
            "entry_index": "index from entries to score",
            "final_relevance_score": 0.0-1.0,
            "quality_score": 0.0-1.0,
            "applicability_score": 0.0-1.0,
            "confidence_adjustment": 0.0-1.0,
            "composite_score": 0.0-1.0,
            "ranking_position": 1-N,
            "scoring_reasoning": "Detailed explanation of scoring factors",
            "recommended_usage": "How this knowledge should be used",
            "limitations": ["Limitations or caveats for this knowledge"]
        }}
    ],
    "scoring_methodology": "Explanation of scoring approach used",
    "retrieval_recommendations": {{
        "primary_knowledge": ["Most important knowledge to use"],
        "supporting_knowledge": ["Additional knowledge for context"],
        "knowledge_combination_strategy": "How to best combine the knowledge"
    }},
    "overall_retrieval_confidence": 0.0-1.0,
    "retrieval_reasoning": "Comprehensive explanation of why these knowledge entries are recommended"
}}

Score and rank the knowledge:"""

        response = await self.llm_interface.generate_response_async(
            prompt=scoring_prompt,
            task_type=TaskType.ANALYSIS,
            agent_id="KnowledgeHub",
            context={"query": query_text, "matches": len(knowledge_for_scoring)},
            require_json_response=True,
            temperature=0.05
        )
        
        scoring_result = self._parse_llm_json_response(response, "knowledge_scoring")
        
        # Convert scored results back to knowledge entries
        relevant_knowledge = []
        knowledge_scores = {}
        
        for score_data in scoring_result.get('knowledge_scoring', []):
            try:
                entry_index = int(score_data.get('entry_index', -1))
                if 0 <= entry_index < len(matched_knowledge):
                    knowledge_entry = matched_knowledge[entry_index]['knowledge_entry']
                    
                    relevant_knowledge.append({
                        'knowledge_entry': knowledge_entry,
                        'relevance_score': score_data.get('final_relevance_score', 0.5),
                        'quality_score': score_data.get('quality_score', 0.5),
                        'composite_score': score_data.get('composite_score', 0.5),
                        'ranking_position': score_data.get('ranking_position', len(relevant_knowledge) + 1),
                        'usage_recommendation': score_data.get('recommended_usage', ''),
                        'limitations': score_data.get('limitations', []),
                        'scoring_reasoning': score_data.get('scoring_reasoning', '')
                    })
                    
                    knowledge_scores[knowledge_entry.knowledge_id] = score_data.get('composite_score', 0.5)
            except:
                continue
        
        # Sort by composite score
        relevant_knowledge.sort(key=lambda x: x['composite_score'], reverse=True)
        
        return {
            "relevant_knowledge": relevant_knowledge,
            "knowledge_scores": knowledge_scores,
            "overall_confidence": scoring_result.get('overall_retrieval_confidence', 0.5),
            "retrieval_reasoning": scoring_result.get('retrieval_reasoning', ''),
            "retrieval_recommendations": scoring_result.get('retrieval_recommendations', {}),
            "llm_provider": response.provider
        }
    
    async def _llm_identify_knowledge_gaps(self,
                                         query_text: str,
                                         scored_knowledge: Dict[str, Any],
                                         context: Dict[str, Any]) -> Dict[str, Any]:
        """Use LLM to identify knowledge gaps"""
        
        relevant_knowledge = scored_knowledge.get('relevant_knowledge', [])
        
        gap_analysis_prompt = f"""Identify knowledge gaps based on what was retrieved versus what was needed.

QUERY: {query_text}
CONTEXT: {json.dumps(context, indent=2)}

RETRIEVED KNOWLEDGE SUMMARY:
{json.dumps([
    {
        'title': entry['knowledge_entry'].title,
        'type': entry['knowledge_entry'].knowledge_type.value,
        'relevance_score': entry['relevance_score'],
        'coverage_areas': list(entry['knowledge_entry'].relevance_tags)[:5]
    }
    for entry in relevant_knowledge[:10]
], indent=2)}

RETRIEVAL_REASONING: {scored_knowledge.get('retrieval_reasoning', '')}

Identify knowledge gaps:

{{
    "gap_analysis": {{
        "identified_gaps": [
            {{
                "gap_name": "Name of knowledge gap",
                "gap_description": "What knowledge is missing",
                "gap_impact": "How this gap affects query resolution",
                "gap_priority": "low|medium|high|critical",
                "gap_category": "procedural|contextual|domain_specific|pattern_based|error_recovery|optimization|adaptive",
                "potential_sources": ["Where this knowledge might be found"]
            }}
        ],
        "coverage_assessment": {{
            "query_coverage_percentage": 0.0-100.0,
            "well_covered_aspects": ["Aspects well covered by retrieved knowledge"],
            "partially_covered_aspects": ["Aspects partially covered"],
            "uncovered_aspects": ["Aspects not covered at all"]
        }},
        "knowledge_quality_gaps": [
            {{
                "quality_issue": "Issue with available knowledge quality",
                "affected_knowledge": ["Which knowledge entries are affected"],
                "improvement_needed": "What improvement is needed"
            }}
        ]
    }},
    "gap_prioritization": {{
        "critical_gaps": ["Most important gaps to address"],
        "learning_sequence": ["Recommended order for filling gaps"],
        "immediate_needs": ["Knowledge needed urgently"],
        "future_needs": ["Knowledge that would be valuable later"]
    }},
    "confidence_in_gap_analysis": 0.0-1.0
}}

Analyze knowledge gaps:"""

        response = await self.llm_interface.generate_response_async(
            prompt=gap_analysis_prompt,
            task_type=TaskType.ANALYSIS,
            agent_id="KnowledgeHub",
            context={"query": query_text, "retrieved_count": len(relevant_knowledge)},
            require_json_response=True,
            temperature=0.1
        )
        
        return self._parse_llm_json_response(response, "gap_analysis")
    
    async def _llm_generate_learning_recommendations(self,
                                                   query_text: str,
                                                   knowledge_gaps: Dict[str, Any],
                                                   context: Dict[str, Any]) -> Dict[str, Any]:
        """Use LLM to generate learning recommendations"""
        
        recommendations_prompt = f"""Generate recommendations for learning and acquiring missing knowledge.

QUERY: {query_text}
CONTEXT: {json.dumps(context, indent=2)}
IDENTIFIED_GAPS: {json.dumps(knowledge_gaps.get('gap_analysis', {}), indent=2)}

Generate learning recommendations:

{{
    "learning_recommendations": [
        {{
            "recommendation_id": "unique_identifier",
            "recommendation_type": "knowledge_acquisition|skill_development|pattern_learning|context_building",
            "recommendation_title": "Brief title of recommendation",
            "recommendation_description": "Detailed description of what to learn",
            "learning_priority": "low|medium|high|critical",
            "learning_method": "observation|experimentation|research|collaboration",
            "expected_benefit": "How this learning would help",
            "learning_effort": "low|medium|high|very_high",
            "success_indicators": ["How to know when learning is successful"]
        }}
    ],
    "learning_strategy": {{
        "overall_approach": "Strategic approach to filling knowledge gaps",
        "learning_sequence": ["Recommended order for learning activities"],
        "resource_requirements": ["What resources are needed for learning"],
        "timeline_suggestions": ["Suggested timeline for learning activities"]
    }},
    "knowledge_acquisition_opportunities": {{
        "immediate_opportunities": ["Learning opportunities available now"],
        "future_opportunities": ["Learning opportunities to watch for"],
        "collaboration_opportunities": ["Ways to learn from others"],
        "experimental_opportunities": ["Ways to learn through experimentation"]
    }},
    "recommendation_confidence": 0.0-1.0
}}

Generate learning recommendations:"""

        response = await self.llm_interface.generate_response_async(
            prompt=recommendations_prompt,
            task_type=TaskType.PLANNING,
            agent_id="KnowledgeHub",
            context={"query": query_text, "gaps": knowledge_gaps},
            require_json_response=True,
            temperature=0.1
        )
        
        return self._parse_llm_json_response(response, "learning_recommendations")
    
    async def _llm_extract_knowledge_from_source(self,
                                               source_data: Dict[str, Any],
                                               learning_context: Dict[str, Any],
                                               knowledge_source: str) -> Dict[str, Any]:
        """Use LLM to extract knowledge from source data"""
        
        extraction_prompt = f"""Extract valuable knowledge from this source data without making domain assumptions.

SOURCE_DATA: {json.dumps(source_data, indent=2)}
LEARNING_CONTEXT: {json.dumps(learning_context, indent=2)}
KNOWLEDGE_SOURCE: {knowledge_source}

Extract knowledge comprehensively:

{{
    "knowledge_extraction": {{
        "extraction_method": "Description of extraction approach used",
        "knowledge_types_identified": ["Types of knowledge found in the source"],
        "domains_identified": ["Knowledge domains discovered"],
        "extracted_knowledge_items": [
            {{
                "item_id": "unique_identifier",
                "knowledge_type": "procedural|contextual|domain_specific|pattern_based|error_recovery|optimization|adaptive",
                "title": "Clear title for this knowledge",
                "description": "Detailed description of the knowledge",
                "content_summary": "Summary of the actual knowledge content",
                "applicability": "When and where this knowledge applies",
                "confidence_level": 0.0-1.0,
                "evidence_strength": 0.0-1.0,
                "novelty_level": "known|somewhat_new|very_new|completely_novel",
                "complexity_level": "simple|moderate|complex|very_complex"
            }}
        ],
        "knowledge_relationships": [
            {{
                "item_1_id": "first knowledge item",
                "item_2_id": "second knowledge item", 
                "relationship_type": "supports|contradicts|extends|depends_on|complements",
                "relationship_strength": 0.0-1.0,
                "relationship_description": "How these knowledge items relate"
            }}
        ]
    }},
    "extraction_metadata": {{
        "source_quality_assessment": 0.0-1.0,
        "extraction_completeness": 0.0-1.0,
        "extraction_confidence": 0.0-1.0,
        "potential_knowledge_missed": ["Knowledge that might have been missed"],
        "extraction_limitations": ["Limitations of this extraction process"]
    }}
}}

Extract the knowledge:"""

        response = await self.llm_interface.generate_response_async(
            prompt=extraction_prompt,
            task_type=TaskType.RESEARCH,
            agent_id="KnowledgeHub",
            context=learning_context,
            require_json_response=True,
            research_mode=True,
            temperature=0.1
        )
        
        return self._parse_llm_json_response(response, "knowledge_extraction")
    
    async def _llm_structure_extracted_knowledge(self,
                                               knowledge_extraction: Dict[str, Any],
                                               learning_context: Dict[str, Any]) -> Dict[str, Any]:
        """Use LLM to structure extracted knowledge"""
        
        extracted_items = knowledge_extraction.get('knowledge_extraction', {}).get('extracted_knowledge_items', [])
        
        if not extracted_items:
            return {"structured_knowledge": [], "structuring_confidence": 0.0}
        
        structuring_prompt = f"""Structure and organize these extracted knowledge items for optimal storage and retrieval.

EXTRACTED_KNOWLEDGE_ITEMS: {json.dumps(extracted_items, indent=2)}
LEARNING_CONTEXT: {json.dumps(learning_context, indent=2)}

Structure the knowledge:

{{
    "knowledge_structuring": [
        {{
            "structured_item_id": "unique_identifier",
            "original_item_id": "reference to original extraction",
            "final_title": "Optimized title for storage and retrieval",
            "final_description": "Refined description",
            "structured_content": {{
                "core_knowledge": "The essential knowledge content",
                "supporting_details": "Additional supporting information",
                "application_guidelines": "How to apply this knowledge",
                "context_dependencies": "When this knowledge applies",
                "success_criteria": "How to know if knowledge is applied correctly"
            }},
            "relevance_tags": ["Generated tags for findability"],
            "storage_priority": "low|medium|high|critical",
            "indexing_keywords": ["Keywords for search indexing"],
            "cross_references": ["Related knowledge areas"],
            "validation_requirements": ["What validation is needed"]
        }}
    ],
    "structuring_decisions": {{
        "organization_approach": "How knowledge was organized",
        "tag_generation_strategy": "How tags were created",
        "content_refinement_reasoning": "Why content was refined",
        "indexing_strategy": "How to index this knowledge"
    }},
    "structuring_confidence": 0.0-1.0
}}

Structure the knowledge:"""

        response = await self.llm_interface.generate_response_async(
            prompt=structuring_prompt,
            task_type=TaskType.ANALYSIS,
            agent_id="KnowledgeHub",
            context=learning_context,
            require_json_response=True,
            temperature=0.05
        )
        
        return self._parse_llm_json_response(response, "knowledge_structuring")
    
    async def _llm_validate_extracted_knowledge(self,
                                              knowledge_structuring: Dict[str, Any],
                                              source_data: Dict[str, Any],
                                              learning_context: Dict[str, Any]) -> Dict[str, Any]:
        """Use LLM to validate extracted knowledge"""
        
        structured_items = knowledge_structuring.get('knowledge_structuring', [])
        
        if not structured_items:
            return {"validated_knowledge": [], "overall_confidence": 0.0}
        
        validation_prompt = f"""Validate this structured knowledge for accuracy, completeness, and utility.

STRUCTURED_KNOWLEDGE: {json.dumps(structured_items, indent=2)}
ORIGINAL_SOURCE: {json.dumps(source_data, indent=2)}
LEARNING_CONTEXT: {json.dumps(learning_context, indent=2)}

Validate the knowledge:

{{
    "knowledge_validation": [
        {{
            "item_id": "reference to structured item",
            "validation_status": "valid|needs_refinement|invalid|uncertain",
            "confidence_score": 0.0-1.0,
            "accuracy_assessment": 0.0-1.0,
            "completeness_assessment": 0.0-1.0,
            "utility_assessment": 0.0-1.0,
            "validation_reasoning": "Detailed explanation of validation decision",
            "identified_issues": ["Issues found during validation"],
            "suggested_improvements": ["How to improve this knowledge"],
            "evidence_evaluation": "How well evidence supports this knowledge",
            "applicability_verification": "Verification of when knowledge applies"
        }}
    ],
    "validation_methodology": {{
        "validation_approach": "How validation was performed",
        "confidence_factors": ["What increases confidence in validation"],
        "uncertainty_sources": ["Sources of uncertainty in validation"],
        "validation_limitations": ["Limitations of validation process"]
    }},
    "overall_validation_results": {{
        "valid_knowledge_count": 0,
        "needs_refinement_count": 0,
        "invalid_knowledge_count": 0,
        "overall_confidence": 0.0-1.0,
        "recommendation": "store_all|store_with_refinement|store_selectively|reject_all"
    }}
}}

Validate the knowledge:"""

        response = await self.llm_interface.generate_response_async(
            prompt=validation_prompt,
            task_type=TaskType.ANALYSIS,
            agent_id="KnowledgeHub",
            context=learning_context,
            require_json_response=True,
            temperature=0.02
        )
        
        return self._parse_llm_json_response(response, "knowledge_validation")
    
    async def _store_validated_knowledge(self,
                                       knowledge_validation: Dict[str, Any],
                                       learning_context: Dict[str, Any]) -> Dict[str, Any]:
        """Store validated knowledge in the knowledge hub"""
        
        validation_results = knowledge_validation.get('knowledge_validation', [])
        overall_results = knowledge_validation.get('overall_validation_results', {})
        
        if overall_results.get('recommendation') == 'reject_all':
            return {"success": False, "created_entries": [], "rejection_reason": "LLM recommended rejecting all knowledge"}
        
        created_entries = []
        storage_errors = []
        
        for validation_result in validation_results:
            validation_status = validation_result.get('validation_status', 'uncertain')
            
            if validation_status in ['valid', 'needs_refinement'] and validation_result.get('confidence_score', 0) > 0.3:
                try:
                    # Create knowledge entry
                    knowledge_id = f"knowledge_{int(time.time())}_{hash(validation_result.get('item_id', '')) % 10000}"
                    
                    # Determine knowledge type
                    try:
                        knowledge_type = KnowledgeType(validation_result.get('knowledge_type', 'domain_specific'))
                    except ValueError:
                        knowledge_type = KnowledgeType.DOMAIN_SPECIFIC
                    
                    # Determine validation status
                    if validation_status == 'valid':
                        val_status = KnowledgeValidationStatus.VALIDATED
                    elif validation_status == 'needs_refinement':
                        val_status = KnowledgeValidationStatus.NEEDS_UPDATE
                    else:
                        val_status = KnowledgeValidationStatus.PENDING_VALIDATION
                    
                    # Create knowledge entry
                    knowledge_entry = KnowledgeEntry(
                        knowledge_id=knowledge_id,
                        knowledge_type=knowledge_type,
                        title=validation_result.get('final_title', 'Untitled Knowledge'),
                        description=validation_result.get('final_description', ''),
                        content=validation_result.get('structured_content', {}),
                        source_contexts=[learning_context],
                        relevance_tags=set(validation_result.get('relevance_tags', [])),
                        confidence_score=validation_result.get('confidence_score', 0.5),
                        validation_status=val_status
                    )
                    
                    # Store in knowledge hub
                    self.knowledge_entries[knowledge_id] = knowledge_entry
                    
                    # Update index
                    for tag in knowledge_entry.relevance_tags:
                        self.knowledge_index[tag].add(knowledge_id)
                    
                    created_entries.append({
                        'knowledge_id': knowledge_id,
                        'title': knowledge_entry.title,
                        'knowledge_type': knowledge_entry.knowledge_type.value,
                        'confidence': knowledge_entry.confidence_score,
                        'validation_status': val_status.value
                    })
                    
                except Exception as e:
                    storage_errors.append(f"Failed to store knowledge: {e}")
        
        # Update analytics
        self.retrieval_analytics['new_knowledge_created'] += len(created_entries)
        
        # Manage storage limits
        await self._manage_knowledge_storage_limits()
        
        return {
            "success": len(created_entries) > 0,
            "created_entries": created_entries,
            "storage_errors": storage_errors,
            "total_stored": len(created_entries)
        }
    
    async def _update_knowledge_relationships(self,
                                            storage_results: Dict[str, Any],
                                            learning_context: Dict[str, Any]) -> Dict[str, Any]:
        """Update knowledge relationships based on new entries"""
        
        created_entries = storage_results.get('created_entries', [])
        
        if len(created_entries) < 2:
            return {"new_relationships": [], "relationship_count": 0}
        
        new_relationships = []
        
        # Analyze relationships between new knowledge entries
        for i, entry1 in enumerate(created_entries):
            for entry2 in created_entries[i+1:]:
                knowledge_id1 = entry1['knowledge_id']
                knowledge_id2 = entry2['knowledge_id']
                
                # Simple relationship detection based on tag overlap
                entry1_obj = self.knowledge_entries[knowledge_id1]
                entry2_obj = self.knowledge_entries[knowledge_id2]
                
                tag_overlap = len(entry1_obj.relevance_tags.intersection(entry2_obj.relevance_tags))
                
                if tag_overlap > 0:
                    relationship_strength = min(1.0, tag_overlap / 3.0)  # Normalize
                    
                    self.knowledge_relationships[knowledge_id1][knowledge_id2] = relationship_strength
                    self.knowledge_relationships[knowledge_id2][knowledge_id1] = relationship_strength
                    
                    new_relationships.append({
                        'knowledge_1': knowledge_id1,
                        'knowledge_2': knowledge_id2,
                        'relationship_strength': relationship_strength,
                        'relationship_basis': 'tag_overlap'
                    })
        
        return {
            "new_relationships": new_relationships,
            "relationship_count": len(new_relationships)
        }
    
    async def _update_retrieval_analytics(self,
                                        query_id: str,
                                        query_text: str,
                                        retrieval_result: Dict[str, Any]):
        """Update retrieval analytics and tracking"""
        
        # Store query in history
        query_record = {
            'query_id': query_id,
            'query_text': query_text,
            'timestamp': time.time(),
            'results_count': len(retrieval_result.get('retrieved_knowledge', [])),
            'retrieval_confidence': retrieval_result.get('retrieval_confidence', 0.0),
            'gaps_identified': len(retrieval_result.get('knowledge_gaps', [])),
            'retrieval_time': retrieval_result.get('retrieval_metadata', {}).get('retrieval_time', 0.0)
        }
        
        self.query_history.append(query_record)
        
        # Update analytics
        self.retrieval_analytics['total_queries'] += 1
        
        if len(retrieval_result.get('retrieved_knowledge', [])) > 0:
            self.retrieval_analytics['successful_retrievals'] += 1
        
        if len(retrieval_result.get('knowledge_gaps', [])) > 0:
            self.retrieval_analytics['knowledge_gaps_identified'] += 1
        
        # Update retrieval effectiveness tracking
        effectiveness_score = retrieval_result.get('retrieval_confidence', 0.0)
        self.knowledge_evolution['retrieval_effectiveness'].append(effectiveness_score)
    
    async def _update_learning_analytics(self, learning_result: Dict[str, Any]):
        """Update learning analytics and tracking"""
        
        # Update creation velocity
        current_hour = int(time.time() // 3600)  # Hour bucket
        
        if not self.knowledge_evolution['creation_velocity'] or self.knowledge_evolution['creation_velocity'][-1][0] != current_hour:
            self.knowledge_evolution['creation_velocity'].append((current_hour, learning_result.get('knowledge_entries_created', 0)))
        else:
            # Update current hour count
            last_entry = self.knowledge_evolution['creation_velocity'][-1]
            self.knowledge_evolution['creation_velocity'][-1] = (current_hour, last_entry[1] + learning_result.get('knowledge_entries_created', 0))
        
        # Update domain tracking
        for domain in learning_result.get('learning_insights', {}).get('knowledge_domains', []):
            domain_info = self.emerging_knowledge_domains[domain]
            domain_info['entry_count'] += learning_result.get('knowledge_entries_created', 0)
            
            # Update average confidence
            new_confidence = learning_result.get('validation_confidence', 0.5)
            current_avg = domain_info['avg_confidence']
            domain_info['avg_confidence'] = (current_avg + new_confidence) / 2.0
    
    async def _create_fallback_knowledge_retrieval(self,
                                                 query_text: str,
                                                 context: Dict[str, Any]) -> Dict[str, Any]:
        """Create fallback knowledge retrieval when main process fails"""
        
        # Simple keyword-based fallback
        query_words = set(query_text.lower().split())
        
        fallback_matches = []
        
        for knowledge_id, entry in self.knowledge_entries.items():
            # Simple keyword matching
            entry_words = set(entry.title.lower().split() + entry.description.lower().split())
            
            overlap = len(query_words.intersection(entry_words))
            if overlap > 0:
                relevance_score = min(1.0, overlap / len(query_words))
                
                fallback_matches.append({
                    'knowledge_entry': entry,
                    'relevance_score': relevance_score,
                    'quality_score': entry.confidence_score,
                    'composite_score': (relevance_score + entry.confidence_score) / 2.0,
                    'ranking_position': len(fallback_matches) + 1,
                    'usage_recommendation': 'Basic keyword match - use with caution',
                    'limitations': ['Fallback retrieval used', 'Limited relevance analysis'],
                    'scoring_reasoning': f'Keyword overlap: {overlap} words'
                })
        
        # Sort by composite score
        fallback_matches.sort(key=lambda x: x['composite_score'], reverse=True)
        
        return {
            'query_id': f"fallback_{int(time.time())}",
            'retrieved_knowledge': fallback_matches[:5],  # Top 5 matches
            'retrieval_confidence': 0.3,  # Low confidence for fallback
            'retrieval_reasoning': 'Fallback keyword-based retrieval used due to main process failure',
            'knowledge_gaps': ['Unable to perform comprehensive gap analysis'],
            'learning_recommendations': ['Improve knowledge retrieval system', 'Gather more relevant knowledge'],
            'query_analysis': {'primary_intent': 'Unknown due to fallback mode'},
            'retrieval_metadata': {
                'retrieval_time': 0.1,
                'knowledge_entries_analyzed': len(self.knowledge_entries),
                'domains_searched': 1,
                'llm_provider': 'fallback'
            }
        }
    
    async def _knowledge_maintenance_loop(self):
        """Background knowledge maintenance process"""
        
        while True:
            try:
                await asyncio.sleep(1800.0)  # Every 30 minutes
                
                # Update knowledge usage statistics
                await self._update_knowledge_usage_stats()
                
                # Clean up unused knowledge
                await self._cleanup_unused_knowledge()
                
                # Update knowledge relationships
                await self._refresh_knowledge_relationships()
                
                logger.debug("Knowledge maintenance completed")
                
            except Exception as e:
                logger.error(f"Knowledge maintenance error: {e}")
                await asyncio.sleep(3600.0)  # Back off on error
    
    async def _knowledge_validation_loop(self):
        """Background knowledge validation process"""
        
        while True:
            try:
                await asyncio.sleep(self.validation_interval)
                
                # Find knowledge needing validation
                knowledge_to_validate = [
                    entry for entry in self.knowledge_entries.values()
                    if (entry.validation_status == KnowledgeValidationStatus.PENDING_VALIDATION and
                        entry.usage_count >= 3)  # Only validate used knowledge
                ]
                
                # Validate in batches
                for entry in knowledge_to_validate[:10]:  # Max 10 per cycle
                    await self._validate_knowledge_entry(entry)
                
            except Exception as e:
                logger.error(f"Knowledge validation error: {e}")
                await asyncio.sleep(self.validation_interval * 2)
    
    async def _knowledge_relationship_analysis_loop(self):
        """Background knowledge relationship analysis"""
        
        while True:
            try:
                await asyncio.sleep(3600.0)  # Every hour
                
                if len(self.knowledge_entries) >= 10:
                    await self._analyze_knowledge_clusters()
                    await self._update_domain_expansion_rate()
                
            except Exception as e:
                logger.error(f"Knowledge relationship analysis error: {e}")
                await asyncio.sleep(7200.0)  # Back off on error
    
    async def _manage_knowledge_storage_limits(self):
        """Manage knowledge storage within limits"""
        
        if len(self.knowledge_entries) <= self.retention_limit:
            return
        
        # Remove oldest, least used knowledge
        knowledge_list = list(self.knowledge_entries.values())
        
        # Sort by usage and age
        knowledge_list.sort(key=lambda x: (x.usage_count, x.last_accessed))
        
        # Remove bottom 10%
        to_remove = knowledge_list[:int(len(knowledge_list) * 0.1)]
        
        for entry in to_remove:
            # Remove from main storage
            del self.knowledge_entries[entry.knowledge_id]
            
            # Remove from index
            for tag in entry.relevance_tags:
                self.knowledge_index[tag].discard(entry.knowledge_id)
            
            # Remove from relationships
            if entry.knowledge_id in self.knowledge_relationships:
                del self.knowledge_relationships[entry.knowledge_id]
        
        logger.info(f"Removed {len(to_remove)} knowledge entries for storage management")
    
    async def _update_knowledge_usage_stats(self):
        """Update knowledge usage statistics"""
        
        current_time = time.time()
        
        for entry in self.knowledge_entries.values():
            # Update success rate based on usage patterns
            if entry.usage_count > 0:
                # Simple success rate heuristic (in production, use real feedback)
                age_factor = max(0.1, 1.0 - (current_time - entry.created_timestamp) / 86400.0)  # 24 hour decay
                usage_factor = min(1.0, entry.usage_count / 10.0)
                
                estimated_success = (entry.confidence_score + age_factor + usage_factor) / 3.0
                entry.success_rate = estimated_success
    
    async def _cleanup_unused_knowledge(self):
        """Clean up unused or low-quality knowledge"""
        
        current_time = time.time()
        threshold_age = 604800.0  # 1 week
        
        to_remove = []
        
        for entry in self.knowledge_entries.values():
            # Remove very old, unused knowledge with low confidence
            if (current_time - entry.last_accessed > threshold_age and
                entry.usage_count == 0 and
                entry.confidence_score < 0.3):
                to_remove.append(entry)
        
        # Remove identified entries
        for entry in to_remove:
            del self.knowledge_entries[entry.knowledge_id]
            
            # Clean up index
            for tag in entry.relevance_tags:
                self.knowledge_index[tag].discard(entry.knowledge_id)
        
        if to_remove:
            logger.info(f"Cleaned up {len(to_remove)} unused knowledge entries")
    
    async def _refresh_knowledge_relationships(self):
        """Refresh knowledge relationships periodically"""
        
        # Simple relationship refresh based on tag similarity
        knowledge_list = list(self.knowledge_entries.values())
        
        for i, entry1 in enumerate(knowledge_list):
            for entry2 in knowledge_list[i+1:]:
                if len(entry1.relevance_tags.intersection(entry2.relevance_tags)) > 1:
                    # Update relationship strength
                    overlap_ratio = len(entry1.relevance_tags.intersection(entry2.relevance_tags)) / len(entry1.relevance_tags.union(entry2.relevance_tags))
                    
                    self.knowledge_relationships[entry1.knowledge_id][entry2.knowledge_id] = overlap_ratio
                    self.knowledge_relationships[entry2.knowledge_id][entry1.knowledge_id] = overlap_ratio
    
    async def _validate_knowledge_entry(self, entry: KnowledgeEntry):
        """Validate a specific knowledge entry"""
        
        # Simple validation based on usage success
        if entry.usage_count >= 5:
            if entry.success_rate > 0.7:
                entry.validation_status = KnowledgeValidationStatus.VALIDATED
                entry.confidence_score = min(1.0, entry.confidence_score + 0.1)
            elif entry.success_rate < 0.3:
                entry.validation_status = KnowledgeValidationStatus.NEEDS_UPDATE
            
            entry.last_updated = time.time()
    
    async def _analyze_knowledge_clusters(self):
        """Analyze clusters of related knowledge"""
        
        # Simple clustering based on relationship strengths
        knowledge_ids = list(self.knowledge_entries.keys())
        
        if len(knowledge_ids) < 5:
            return
        
        clusters = []
        unprocessed = set(knowledge_ids)
        
        while unprocessed:
            seed_id = unprocessed.pop()
            cluster = {seed_id}
            
            # Find related knowledge
            for other_id in list(unprocessed):
                if (seed_id in self.knowledge_relationships and
                    other_id in self.knowledge_relationships[seed_id] and
                    self.knowledge_relationships[seed_id][other_id] > 0.5):
                    cluster.add(other_id)
                    unprocessed.remove(other_id)
            
            if len(cluster) >= 2:
                clusters.append(cluster)
        
        # Update domain information based on clusters
        for cluster in clusters:
            cluster_tags = set()
            for knowledge_id in cluster:
                entry = self.knowledge_entries[knowledge_id]
                cluster_tags.update(entry.relevance_tags)
            
            # Identify domain from most common tags
            if cluster_tags:
                domain_name = f"cluster_{len(clusters)}"
                self.emerging_knowledge_domains[domain_name]['entry_count'] = len(cluster)
    
    async def _update_domain_expansion_rate(self):
        """Update domain expansion rate tracking"""
        
        current_domain_count = len(self.emerging_knowledge_domains)
        
        # Calculate expansion rate (simplified)
        if hasattr(self, '_previous_domain_count'):
            expansion_rate = max(0.0, current_domain_count - self._previous_domain_count)
            self.knowledge_evolution['domain_expansion_rate'] = expansion_rate
        
        self._previous_domain_count = current_domain_count
    
    def _parse_llm_json_response(self, response: LLMResponse, context: str) -> Dict[str, Any]:
        """Parse JSON response from LLM with error handling"""
        
        if not response.success:
            logger.error(f"LLM response failed for {context}: {response.content}")
            return {}
        
        try:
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
    
    def get_knowledge_analytics(self) -> Dict[str, Any]:
        """Get comprehensive knowledge hub analytics"""
        
        if not self.knowledge_entries:
            return {"message": "No knowledge entries available"}
        
        # Basic statistics
        total_entries = len(self.knowledge_entries)
        validated_entries = len([e for e in self.knowledge_entries.values() if e.validation_status == KnowledgeValidationStatus.VALIDATED])
        
        # Knowledge type distribution
        type_distribution = defaultdict(int)
        confidence_scores = []
        usage_counts = []
        
        for entry in self.knowledge_entries.values():
            type_distribution[entry.knowledge_type.value] += 1
            confidence_scores.append(entry.confidence_score)
            usage_counts.append(entry.usage_count)
        
        # Domain analytics
        domain_analytics = {}
        for domain, info in self.emerging_knowledge_domains.items():
            domain_analytics[domain] = {
                'entry_count': info['entry_count'],
                'avg_confidence': info['avg_confidence'],
                'usage_frequency': info['usage_frequency']
            }
        
        # Query analytics
        recent_queries = list(self.query_history)[-50:]  # Last 50 queries
        avg_retrieval_confidence = statistics.mean([q['retrieval_confidence'] for q in recent_queries]) if recent_queries else 0.0
        
        return {
            'knowledge_statistics': {
                'total_entries': total_entries,
                'validated_entries': validated_entries,
                'validation_rate': validated_entries / total_entries if total_entries > 0 else 0.0,
                'avg_confidence': statistics.mean(confidence_scores) if confidence_scores else 0.0,
                'avg_usage': statistics.mean(usage_counts) if usage_counts else 0.0
            },
            'knowledge_type_distribution': dict(type_distribution),
            'retrieval_analytics': self.retrieval_analytics,
            'domain_analytics': domain_analytics,
            'query_analytics': {
                'total_queries': len(self.query_history),
                'avg_retrieval_confidence': avg_retrieval_confidence,
                'recent_query_count': len(recent_queries)
            },
            'knowledge_evolution': {
                'creation_velocity': list(self.knowledge_evolution['creation_velocity']),
                'domain_expansion_rate': self.knowledge_evolution['domain_expansion_rate'],
                'avg_retrieval_effectiveness': statistics.mean(list(self.knowledge_evolution['retrieval_effectiveness'])) if self.knowledge_evolution['retrieval_effectiveness'] else 0.0
            },
            'system_health': self._assess_knowledge_system_health()
        }
    
    def _assess_knowledge_system_health(self) -> Dict[str, Any]:
        """Assess overall health of knowledge system"""
        
        health_factors = []
        
        # Knowledge coverage
        coverage_health = min(1.0, len(self.knowledge_entries) / 100.0)  # Target: 100+ entries
        health_factors.append(coverage_health)
        
        # Validation rate
        if self.knowledge_entries:
            validated_count = len([e for e in self.knowledge_entries.values() if e.validation_status == KnowledgeValidationStatus.VALIDATED])
            validation_health = validated_count / len(self.knowledge_entries)
            health_factors.append(validation_health)
        else:
            health_factors.append(0.0)
        
        # Usage activity
        if self.knowledge_entries:
            avg_usage = statistics.mean([e.usage_count for e in self.knowledge_entries.values()])
            usage_health = min(1.0, avg_usage / 5.0)  # Target: 5+ uses per entry
            health_factors.append(usage_health)
        else:
            health_factors.append(0.0)
        
        # Query success rate
        if self.retrieval_analytics['total_queries'] > 0:
            query_success_health = self.retrieval_analytics['successful_retrievals'] / self.retrieval_analytics['total_queries']
            health_factors.append(query_success_health)
        else:
            health_factors.append(0.5)
        
        # Domain diversity
        domain_diversity_health = min(1.0, len(self.emerging_knowledge_domains) / 10.0)  # Target: 10+ domains
        health_factors.append(domain_diversity_health)
        
        overall_health = statistics.mean(health_factors) if health_factors else 0.0
        
        return {
            'overall_health_score': overall_health,
            'coverage_health': coverage_health,
            'validation_health': health_factors[1] if len(health_factors) > 1 else 0.0,
            'usage_activity_health': health_factors[2] if len(health_factors) > 2 else 0.0,
            'query_success_health': health_factors[3] if len(health_factors) > 3 else 0.5,
            'domain_diversity_health': domain_diversity_health,
            'recommendations': self._generate_health_recommendations(overall_health)
        }
    
    def _generate_health_recommendations(self, health_score: float) -> List[str]:
        """Generate recommendations to improve knowledge system health"""
        
        recommendations = []
        
        if health_score < 0.5:
            recommendations.append("Increase knowledge acquisition frequency")
            recommendations.append("Focus on knowledge validation processes")
        
        if len(self.knowledge_entries) < 50:
            recommendations.append("Build more comprehensive knowledge base")
        
        if self.retrieval_analytics.get('successful_retrievals', 0) / max(1, self.retrieval_analytics.get('total_queries', 1)) < 0.7:
            recommendations.append("Improve knowledge retrieval relevance")
        
        if len(self.emerging_knowledge_domains) < 5:
            recommendations.append("Expand knowledge domain coverage")
        
        return recommendations
