"""
Enhanced Pattern Recognition Engine for AMAPI System
Production-ready pattern matching for any QA task in the world
"""

import time
import json
import hashlib
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum
from collections import defaultdict, deque
import re
import statistics
from loguru import logger

class PatternType(Enum):
    """Types of patterns that can be recognized"""
    TASK_EXECUTION = "task_execution"
    ERROR_PATTERN = "error_pattern"
    SUCCESS_PATTERN = "success_pattern"
    PERFORMANCE_PATTERN = "performance_pattern"
    USER_BEHAVIOR = "user_behavior"
    SYSTEM_BEHAVIOR = "system_behavior"
    QA_WORKFLOW = "qa_workflow"
    TEST_STRATEGY = "test_strategy"
    AUTOMATION_PATTERN = "automation_pattern"
    DEFECT_PATTERN = "defect_pattern"

@dataclass
class Pattern:
    """Represents a recognized pattern"""
    pattern_id: str
    pattern_type: PatternType
    pattern_data: Dict[str, Any]
    confidence_score: float
    frequency: int
    last_occurrence: float
    success_rate: float
    context_tags: List[str]
    application_guidance: Dict[str, Any] = field(default_factory=dict)

@dataclass
class PatternMatch:
    """Represents a pattern match result"""
    pattern: Pattern
    similarity_score: float
    relevance_score: float
    context_alignment: float
    application_recommendations: List[str]

class EnhancedPatternRecognitionEngine:
    """
    Production-ready pattern recognition engine for QA tasks
    """
    
    def __init__(self, llm_interface=None):
        self.llm_interface = llm_interface
        
        # Pattern storage
        self.known_patterns: Dict[str, Pattern] = {}
        self.pattern_observations = deque(maxlen=1000)
        self.pattern_relationships = defaultdict(list)
        
        # Pattern matching configuration
        self.similarity_threshold = 0.6
        self.relevance_threshold = 0.5
        self.min_pattern_frequency = 2
        
        # Performance tracking
        self.pattern_statistics = {
            'total_patterns': 0,
            'successful_matches': 0,
            'failed_matches': 0,
            'patterns_applied': 0,
            'validation_successes': 0
        }
        
        # Initialize with common QA patterns
        self._initialize_base_qa_patterns()
        
        logger.info("Enhanced Pattern Recognition Engine initialized")
    
    def _initialize_base_qa_patterns(self):
        """Initialize with common QA patterns"""
        
        base_patterns = [
            {
                'pattern_id': 'mobile_testing_workflow',
                'pattern_type': PatternType.QA_WORKFLOW,
                'pattern_data': {
                    'steps': ['device_setup', 'app_installation', 'functional_testing', 'performance_validation', 'compatibility_check'],
                    'tools': ['appium', 'android_studio', 'device_farm'],
                    'platforms': ['android', 'ios'],
                    'success_indicators': ['no_crashes', 'performance_within_limits', 'ui_responsive']
                },
                'confidence_score': 0.9,
                'frequency': 10,
                'success_rate': 0.85,
                'context_tags': ['mobile', 'testing', 'automation', 'cross-platform'],
                'application_guidance': {
                    'when_to_use': 'Mobile application testing scenarios',
                    'prerequisites': 'Mobile testing environment setup',
                    'expected_outcomes': 'Comprehensive mobile app validation'
                }
            },
            {
                'pattern_id': 'api_testing_strategy',
                'pattern_type': PatternType.TEST_STRATEGY,
                'pattern_data': {
                    'approach': 'layered_testing',
                    'test_types': ['functional', 'contract', 'performance', 'security'],
                    'tools': ['postman', 'rest_assured', 'swagger'],
                    'validation_points': ['status_codes', 'response_schema', 'data_integrity', 'error_handling']
                },
                'confidence_score': 0.95,
                'frequency': 15,
                'success_rate': 0.92,
                'context_tags': ['api', 'backend', 'integration', 'automated'],
                'application_guidance': {
                    'when_to_use': 'API and service testing scenarios',
                    'prerequisites': 'API documentation and access',
                    'expected_outcomes': 'Robust API validation coverage'
                }
            },
            {
                'pattern_id': 'regression_testing_pattern',
                'pattern_type': PatternType.QA_WORKFLOW,
                'pattern_data': {
                    'trigger_events': ['code_changes', 'feature_updates', 'bug_fixes'],
                    'scope_determination': 'impact_analysis',
                    'test_selection': 'risk_based_prioritization',
                    'execution_strategy': 'automated_first_manual_fallback'
                },
                'confidence_score': 0.88,
                'frequency': 20,
                'success_rate': 0.78,
                'context_tags': ['regression', 'automation', 'ci_cd', 'quality_gate'],
                'application_guidance': {
                    'when_to_use': 'Post-development change validation',
                    'prerequisites': 'Existing test suite and change tracking',
                    'expected_outcomes': 'Confidence in system stability'
                }
            }
        ]
        
        for pattern_data in base_patterns:
            pattern = Pattern(
                pattern_id=pattern_data['pattern_id'],
                pattern_type=pattern_data['pattern_type'],
                pattern_data=pattern_data['pattern_data'],
                confidence_score=pattern_data['confidence_score'],
                frequency=pattern_data['frequency'],
                last_occurrence=time.time(),
                success_rate=pattern_data['success_rate'],
                context_tags=pattern_data['context_tags'],
                application_guidance=pattern_data['application_guidance']
            )
            
            self.known_patterns[pattern.pattern_id] = pattern
            self.pattern_statistics['total_patterns'] += 1
    
    async def find_similar_patterns(self, 
                                  task_description: str, 
                                  task_context: Dict[str, Any], 
                                  execution_history: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Find patterns similar to the current task"""
        
        logger.info(f"Searching for similar patterns: {task_description[:50]}...")
        
        try:
            search_start = time.time()
            
            # 1. Extract task features
            task_features = self._extract_task_features(task_description, task_context)
            
            # 2. Find pattern matches
            pattern_matches = self._find_pattern_matches(task_features, execution_history)
            
            # 3. LLM-enhanced pattern analysis (if available)
            enhanced_matches = await self._enhance_pattern_matches_with_llm(
                task_description, task_context, pattern_matches
            )
            
            # 4. Rank and filter matches
            final_matches = self._rank_and_filter_matches(enhanced_matches or pattern_matches)
            
            search_time = time.time() - search_start
            
            # 5. Generate pattern insights
            pattern_insights = self._generate_pattern_insights(final_matches, task_features)
            
            # Update statistics
            if final_matches:
                self.pattern_statistics['successful_matches'] += 1
            else:
                self.pattern_statistics['failed_matches'] += 1
            
            result = {
                'similar_patterns': [self._pattern_match_to_dict(match) for match in final_matches],
                'pattern_insights': pattern_insights,
                'search_metadata': {
                    'search_time': search_time,
                    'patterns_evaluated': len(self.known_patterns),
                    'matches_found': len(final_matches),
                    'task_features': task_features
                }
            }
            
            logger.info(f"Pattern search completed: {len(final_matches)} matches found")
            return result
            
        except Exception as e:
            logger.error(f"Pattern search failed: {e}")
            self.pattern_statistics['failed_matches'] += 1
            
            return {
                'similar_patterns': [],
                'pattern_insights': {'error': str(e)},
                'search_metadata': {'error': 'Pattern search failed'}
            }
    
    def _extract_task_features(self, task_description: str, task_context: Dict[str, Any]) -> Dict[str, Any]:
        """Extract features from task description and context"""
        
        features = {
            'keywords': [],
            'task_type': 'unknown',
            'complexity_indicators': [],
            'technology_stack': [],
            'testing_approaches': [],
            'platforms': [],
            'automation_level': 'unknown'
        }
        
        task_lower = task_description.lower()
        
        # Extract keywords
        important_words = re.findall(r'\b[a-zA-Z]{3,}\b', task_lower)
        features['keywords'] = list(set(important_words))
        
        # Identify task type
        task_type_patterns = {
            'functional': ['functional', 'feature', 'user story', 'acceptance'],
            'performance': ['performance', 'load', 'stress', 'scalability', 'speed'],
            'security': ['security', 'authentication', 'authorization', 'penetration'],
            'integration': ['integration', 'api', 'service', 'interface'],
            'mobile': ['mobile', 'android', 'ios', 'app', 'device'],
            'web': ['web', 'browser', 'website', 'frontend'],
            'automation': ['automation', 'automated', 'script', 'framework'],
            'regression': ['regression', 'smoke', 'sanity', 'build verification']
        }
        
        for task_type, keywords in task_type_patterns.items():
            if any(keyword in task_lower for keyword in keywords):
                features['task_type'] = task_type
                break
        
        # Identify complexity indicators
        complexity_indicators = []
        complexity_patterns = {
            'high': ['complex', 'enterprise', 'large-scale', 'distributed', 'microservices'],
            'medium': ['integration', 'multi-platform', 'cross-browser', 'end-to-end'],
            'low': ['simple', 'basic', 'straightforward', 'single']
        }
        
        for level, keywords in complexity_patterns.items():
            if any(keyword in task_lower for keyword in keywords):
                complexity_indicators.append(level)
        
        features['complexity_indicators'] = complexity_indicators
        
        # Technology stack identification
        tech_keywords = {
            'web': ['html', 'css', 'javascript', 'react', 'angular', 'vue'],
            'mobile': ['android', 'ios', 'react native', 'flutter', 'xamarin'],
            'backend': ['java', 'python', 'node.js', 'spring', 'django'],
            'database': ['sql', 'mysql', 'postgresql', 'mongodb', 'redis'],
            'cloud': ['aws', 'azure', 'gcp', 'docker', 'kubernetes'],
            'testing': ['selenium', 'appium', 'cypress', 'testng', 'junit']
        }
        
        technology_stack = []
        for category, keywords in tech_keywords.items():
            if any(keyword in task_lower for keyword in keywords):
                technology_stack.append(category)
        
        features['technology_stack'] = technology_stack
        
        # Testing approaches
        testing_approaches = []
        approach_keywords = {
            'black_box': ['black box', 'functional testing'],
            'white_box': ['white box', 'code coverage', 'unit test'],
            'grey_box': ['grey box', 'integration test'],
            'exploratory': ['exploratory', 'ad-hoc', 'manual exploration'],
            'automated': ['automated', 'automation', 'script'],
            'manual': ['manual', 'human testing']
        }
        
        for approach, keywords in approach_keywords.items():
            if any(keyword in task_lower for keyword in keywords):
                testing_approaches.append(approach)
        
        features['testing_approaches'] = testing_approaches
        
        # Platform identification
        platform_keywords = ['windows', 'linux', 'macos', 'android', 'ios', 'web', 'mobile', 'desktop']
        platforms = [platform for platform in platform_keywords if platform in task_lower]
        features['platforms'] = platforms
        
        # Automation level
        if any(word in task_lower for word in ['automated', 'automation', 'script']):
            features['automation_level'] = 'high'
        elif any(word in task_lower for word in ['semi-automated', 'hybrid']):
            features['automation_level'] = 'medium'
        elif any(word in task_lower for word in ['manual', 'human']):
            features['automation_level'] = 'low'
        
        # Context-based features
        if task_context:
            if task_context.get('android_integration'):
                features['platforms'].append('android')
                features['task_type'] = 'mobile'
            
            if task_context.get('complexity_score', 0) > 0.7:
                features['complexity_indicators'].append('high')
        
        return features
    
    def _find_pattern_matches(self, task_features: Dict[str, Any], execution_history: List[Dict[str, Any]]) -> List[PatternMatch]:
        """Find matching patterns based on task features"""
        
        matches = []
        
        for pattern_id, pattern in self.known_patterns.items():
            # Calculate similarity score
            similarity_score = self._calculate_pattern_similarity(task_features, pattern)
            
            if similarity_score >= self.similarity_threshold:
                # Calculate relevance score
                relevance_score = self._calculate_pattern_relevance(task_features, pattern, execution_history)
                
                # Calculate context alignment
                context_alignment = self._calculate_context_alignment(task_features, pattern)
                
                # Generate application recommendations
                recommendations = self._generate_application_recommendations(pattern, task_features)
                
                match = PatternMatch(
                    pattern=pattern,
                    similarity_score=similarity_score,
                    relevance_score=relevance_score,
                    context_alignment=context_alignment,
                    application_recommendations=recommendations
                )
                
                matches.append(match)
        
        return matches
    
    def _calculate_pattern_similarity(self, task_features: Dict[str, Any], pattern: Pattern) -> float:
        """Calculate similarity between task features and pattern"""
        
        similarity_scores = []
        
        # Task type similarity
        task_type = task_features.get('task_type', 'unknown')
        if task_type in pattern.context_tags:
            similarity_scores.append(1.0)
        elif any(tag in task_type for tag in pattern.context_tags):
            similarity_scores.append(0.6)
        else:
            similarity_scores.append(0.2)
        
        # Technology stack overlap
        tech_stack = task_features.get('technology_stack', [])
        pattern_tech = [tag for tag in pattern.context_tags if tag in ['web', 'mobile', 'backend', 'database', 'cloud']]
        
        if tech_stack and pattern_tech:
            tech_overlap = len(set(tech_stack) & set(pattern_tech)) / len(set(tech_stack) | set(pattern_tech))
            similarity_scores.append(tech_overlap)
        else:
            similarity_scores.append(0.3)
        
        # Platform similarity
        platforms = task_features.get('platforms', [])
        pattern_platforms = [tag for tag in pattern.context_tags if tag in ['android', 'ios', 'web', 'desktop']]
        
        if platforms and pattern_platforms:
            platform_overlap = len(set(platforms) & set(pattern_platforms)) / len(set(platforms) | set(pattern_platforms))
            similarity_scores.append(platform_overlap)
        else:
            similarity_scores.append(0.4)
        
        # Keyword similarity
        keywords = set(task_features.get('keywords', []))
        pattern_keywords = set()
        
        # Extract keywords from pattern data
        if isinstance(pattern.pattern_data, dict):
            pattern_text = json.dumps(pattern.pattern_data).lower()
            pattern_keywords = set(re.findall(r'\b[a-zA-Z]{3,}\b', pattern_text))
        
        if keywords and pattern_keywords:
            keyword_overlap = len(keywords & pattern_keywords) / len(keywords | pattern_keywords)
            similarity_scores.append(keyword_overlap)
        else:
            similarity_scores.append(0.3)
        
        # Calculate weighted average
        return statistics.mean(similarity_scores) if similarity_scores else 0.0
    
    def _calculate_pattern_relevance(self, task_features: Dict[str, Any], pattern: Pattern, execution_history: List[Dict[str, Any]]) -> float:
        """Calculate pattern relevance based on context and history"""
        
        relevance_factors = []
        
        # Pattern success rate
        relevance_factors.append(pattern.success_rate)
        
        # Pattern frequency (more frequent = more relevant)
        frequency_score = min(1.0, pattern.frequency / 20.0)  # Normalize to 0-1
        relevance_factors.append(frequency_score)
        
        # Recency (more recent = more relevant)
        time_since_last = time.time() - pattern.last_occurrence
        recency_score = max(0.1, 1.0 - (time_since_last / (30 * 24 * 3600)))  # 30 days decay
        relevance_factors.append(recency_score)
        
        # Confidence score
        relevance_factors.append(pattern.confidence_score)
        
        # Historical success with similar tasks
        if execution_history:
            similar_history_success = 0.7  # Default assumption
            relevance_factors.append(similar_history_success)
        
        return statistics.mean(relevance_factors)
    
    def _calculate_context_alignment(self, task_features: Dict[str, Any], pattern: Pattern) -> float:
        """Calculate how well the pattern aligns with current context"""
        
        alignment_scores = []
        
        # Complexity alignment
        complexity_indicators = task_features.get('complexity_indicators', [])
        if complexity_indicators:
            # Assume high complexity patterns work better for high complexity tasks
            if 'high' in complexity_indicators and pattern.confidence_score > 0.8:
                alignment_scores.append(0.9)
            elif 'low' in complexity_indicators and pattern.confidence_score < 0.7:
                alignment_scores.append(0.8)
            else:
                alignment_scores.append(0.6)
        else:
            alignment_scores.append(0.5)
        
        # Automation level alignment
        automation_level = task_features.get('automation_level', 'unknown')
        if automation_level != 'unknown':
            if automation_level == 'high' and 'automation' in pattern.context_tags:
                alignment_scores.append(0.9)
            elif automation_level == 'low' and 'manual' in pattern.context_tags:
                alignment_scores.append(0.8)
            else:
                alignment_scores.append(0.6)
        else:
            alignment_scores.append(0.5)
        
        # Testing approach alignment
        testing_approaches = task_features.get('testing_approaches', [])
        if testing_approaches:
            approach_alignment = 0.5  # Default
            if any(approach in pattern.context_tags for approach in testing_approaches):
                approach_alignment = 0.8
            alignment_scores.append(approach_alignment)
        else:
            alignment_scores.append(0.5)
        
        return statistics.mean(alignment_scores)
    
    def _generate_application_recommendations(self, pattern: Pattern, task_features: Dict[str, Any]) -> List[str]:
        """Generate recommendations for applying the pattern"""
        
        recommendations = []
        
        # Base recommendations from pattern
        if pattern.application_guidance:
            when_to_use = pattern.application_guidance.get('when_to_use', '')
            if when_to_use:
                recommendations.append(f"Apply when: {when_to_use}")
            
            prerequisites = pattern.application_guidance.get('prerequisites', '')
            if prerequisites:
                recommendations.append(f"Prerequisites: {prerequisites}")
        
        # Context-specific recommendations
        task_type = task_features.get('task_type', 'unknown')
        
        if task_type == 'mobile' and pattern.pattern_type == PatternType.QA_WORKFLOW:
            recommendations.append("Ensure device compatibility matrix is defined")
            recommendations.append("Set up cloud device testing infrastructure")
        
        elif task_type == 'api' and pattern.pattern_type == PatternType.TEST_STRATEGY:
            recommendations.append("Validate API documentation completeness")
            recommendations.append("Implement contract testing for service interactions")
        
        elif task_type == 'performance':
            recommendations.append("Define performance baselines and acceptance criteria")
            recommendations.append("Set up monitoring and alerting for performance metrics")
        
        # Automation level recommendations
        automation_level = task_features.get('automation_level', 'unknown')
        if automation_level == 'high':
            recommendations.append("Implement robust test data management")
            recommendations.append("Set up CI/CD integration for automated execution")
        
        # Default recommendation if none generated
        if not recommendations:
            recommendations.append("Review pattern applicability for current context")
            recommendations.append("Adapt pattern parameters based on specific requirements")
        
        return recommendations[:5]  # Limit to top 5 recommendations
    
    async def _enhance_pattern_matches_with_llm(self, 
                                               task_description: str, 
                                               task_context: Dict[str, Any], 
                                               pattern_matches: List[PatternMatch]) -> Optional[List[PatternMatch]]:
        """Enhance pattern matches using LLM analysis"""
        
        if not self.llm_interface or not pattern_matches:
            return None
        
        try:
            # Create enhancement prompt
            prompt = self._create_pattern_enhancement_prompt(task_description, task_context, pattern_matches)
            
            # Get LLM analysis
            response = await self.llm_interface.generate_response_async(
                prompt,
                max_tokens=1500,
                temperature=0.4
            )
            
            if response.success:
                # Parse and apply enhancements
                enhanced_matches = self._apply_llm_enhancements(pattern_matches, response.content)
                return enhanced_matches
            else:
                logger.warning("LLM pattern enhancement failed")
                return None
                
        except Exception as e:
            logger.error(f"LLM pattern enhancement failed: {e}")
            return None
    
    def _create_pattern_enhancement_prompt(self, 
                                         task_description: str, 
                                         task_context: Dict[str, Any], 
                                         pattern_matches: List[PatternMatch]) -> str:
        """Create prompt for LLM pattern enhancement"""
        
        # Prepare pattern summaries
        pattern_summaries = []
        for i, match in enumerate(pattern_matches[:3]):  # Top 3 patterns
            pattern_summary = {
                'id': match.pattern.pattern_id,
                'type': match.pattern.pattern_type.value,
                'similarity': f"{match.similarity_score:.2f}",
                'relevance': f"{match.relevance_score:.2f}",
                'context_tags': match.pattern.context_tags,
                'success_rate': f"{match.pattern.success_rate:.2f}"
            }
            pattern_summaries.append(pattern_summary)
        
        return f"""
As a QA pattern analysis expert, analyze the following task and pattern matches to provide enhanced recommendations:

**Task Description:**
{task_description}

**Task Context:**
{json.dumps(task_context, indent=2) if task_context else "No additional context"}

**Pattern Matches Found:**
{json.dumps(pattern_summaries, indent=2)}

Please provide enhanced analysis including:

1. **Pattern Ranking Validation:**
   - Are the patterns correctly ranked for this task?
   - Which pattern is most suitable and why?

2. **Application Strategy:**
   - How should each pattern be adapted for this specific task?
   - What modifications are needed?

3. **Risk Assessment:**
   - What risks exist in applying each pattern?
   - How can these risks be mitigated?

4. **Success Probability:**
   - Rate each pattern's success probability for this task (0.0-1.0)
   - What factors influence success?

5. **Additional Recommendations:**
   - Any patterns or approaches not captured?
   - Hybrid approach recommendations?

Provide specific, actionable insights that will help optimize pattern application for this QA task.
"""
    
    def _apply_llm_enhancements(self, pattern_matches: List[PatternMatch], llm_response: str) -> List[PatternMatch]:
        """Apply LLM enhancements to pattern matches"""
        
        enhanced_matches = []
        
        for match in pattern_matches:
            enhanced_match = match  # Start with original
            
            try:
                # Extract relevance adjustments from LLM response
                pattern_id = match.pattern.pattern_id
                
                # Look for success probability mentions
                success_pattern = rf'{pattern_id}[^0-9]*(\d+\.?\d*)'
                success_match = re.search(success_pattern, llm_response.lower())
                
                if success_match:
                    success_prob = float(success_match.group(1))
                    if success_prob <= 1.0:
                        # Adjust relevance score based on LLM assessment
                        enhanced_match.relevance_score = (enhanced_match.relevance_score + success_prob) / 2
                
                # Extract additional recommendations
                if pattern_id.lower() in llm_response.lower():
                    # Pattern was specifically mentioned - boost relevance
                    enhanced_match.relevance_score = min(1.0, enhanced_match.relevance_score + 0.1)
                
                enhanced_matches.append(enhanced_match)
                
            except Exception as e:
                logger.warning(f"Failed to enhance pattern {match.pattern.pattern_id}: {e}")
                enhanced_matches.append(match)  # Use original if enhancement fails
        
        return enhanced_matches
    
    def _rank_and_filter_matches(self, pattern_matches: List[PatternMatch]) -> List[PatternMatch]:
        """Rank and filter pattern matches"""
        
        # Calculate composite score for ranking
        for match in pattern_matches:
            composite_score = (
                match.similarity_score * 0.4 +
                match.relevance_score * 0.4 +
                match.context_alignment * 0.2
            )
            match.composite_score = composite_score
        
        # Sort by composite score
        sorted_matches = sorted(pattern_matches, key=lambda x: x.composite_score, reverse=True)
        
        # Filter by relevance threshold
        filtered_matches = [match for match in sorted_matches if match.relevance_score >= self.relevance_threshold]
        
        # Return top 5 matches
        return filtered_matches[:5]
    
    def _generate_pattern_insights(self, pattern_matches: List[PatternMatch], task_features: Dict[str, Any]) -> Dict[str, Any]:
        """Generate insights from pattern analysis"""
        
        insights = {
            'pattern_coverage': 'none',
            'recommended_approach': 'custom',
            'confidence_level': 'low',
            'key_recommendations': [],
            'potential_challenges': [],
            'success_indicators': []
        }
        
        if not pattern_matches:
            insights['key_recommendations'] = [
                'No matching patterns found - develop custom approach',
                'Consider creating new pattern for future reference',
                'Focus on fundamental QA principles'
            ]
            return insights
        
        # Analyze pattern coverage
        if len(pattern_matches) >= 3:
            insights['pattern_coverage'] = 'excellent'
        elif len(pattern_matches) >= 2:
            insights['pattern_coverage'] = 'good'
        else:
            insights['pattern_coverage'] = 'limited'
        
        # Determine recommended approach
        best_match = pattern_matches[0]
        if best_match.composite_score > 0.8:
            insights['recommended_approach'] = 'pattern_based'
            insights['confidence_level'] = 'high'
        elif best_match.composite_score > 0.6:
            insights['recommended_approach'] = 'hybrid'
            insights['confidence_level'] = 'medium'
        else:
            insights['recommended_approach'] = 'custom'
            insights['confidence_level'] = 'low'
        
        # Generate key recommendations
        recommendations = []
        for match in pattern_matches[:2]:  # Top 2 patterns
            pattern_name = match.pattern.pattern_id.replace('_', ' ').title()
            recommendations.append(f"Consider {pattern_name} approach (confidence: {match.composite_score:.2f})")
        
        # Add context-specific recommendations
        task_type = task_features.get('task_type', 'unknown')
        if task_type != 'unknown':
            recommendations.append(f"Apply {task_type.replace('_', ' ')} testing best practices")
        
        insights['key_recommendations'] = recommendations
        
        # Identify potential challenges
        challenges = []
        complexity_indicators = task_features.get('complexity_indicators', [])
        if 'high' in complexity_indicators:
            challenges.append('High complexity may require pattern adaptation')
        
        if task_features.get('automation_level') == 'high':
            challenges.append('Automation setup and maintenance overhead')
        
        if len(task_features.get('platforms', [])) > 2:
            challenges.append('Multi-platform coordination complexity')
        
        insights['potential_challenges'] = challenges or ['Standard QA execution challenges']
        
        # Define success indicators
        success_indicators = [
            'Pattern application reduces overall effort',
            'Quality objectives are met within timeline',
            'Stakeholder satisfaction with deliverables'
        ]
        
        if pattern_matches:
            avg_success_rate = statistics.mean([match.pattern.success_rate for match in pattern_matches])
            if avg_success_rate > 0.8:
                success_indicators.append(f'High historical success rate ({avg_success_rate:.1%})')
        
        insights['success_indicators'] = success_indicators
        
        return insights
    
    def _pattern_match_to_dict(self, match: PatternMatch) -> Dict[str, Any]:
        """Convert pattern match to dictionary"""
        
        return {
            'pattern_id': match.pattern.pattern_id,
            'pattern_type': match.pattern.pattern_type.value,
            'similarity_score': match.similarity_score,
            'relevance_score': match.relevance_score,
            'context_alignment': match.context_alignment,
            'composite_score': getattr(match, 'composite_score', 0.0),
            'pattern': {
                'confidence_score': match.pattern.confidence_score,
                'frequency': match.pattern.frequency,
                'success_rate': match.pattern.success_rate,
                'context_tags': match.pattern.context_tags,
                'application_guidance': match.pattern.application_guidance
            },
            'application_recommendations': match.application_recommendations
        }
    
    def observe_pattern_data(self, 
                           pattern_identifier: str, 
                           execution_result: bool, 
                           execution_context: Dict[str, Any] = None):
        """Observe pattern execution for learning"""
        
        observation = {
            'pattern_identifier': pattern_identifier,
            'execution_result': execution_result,
            'execution_context': execution_context or {},
            'timestamp': time.time()
        }
        
        self.pattern_observations.append(observation)
        
        # Update pattern statistics if it's a known pattern
        if pattern_identifier in self.known_patterns:
            pattern = self.known_patterns[pattern_identifier]
            pattern.frequency += 1
            pattern.last_occurrence = time.time()
            
            # Update success rate
            if execution_result:
                self.pattern_statistics['validation_successes'] += 1
            
            # Recalculate success rate (rolling average)
            recent_observations = [
                obs for obs in self.pattern_observations 
                if obs['pattern_identifier'] == pattern_identifier
            ][-20:]  # Last 20 observations
            
            if recent_observations:
                recent_success_count = sum(1 for obs in recent_observations if obs['execution_result'])
                pattern.success_rate = recent_success_count / len(recent_observations)
        
        logger.debug(f"Pattern observation recorded: {pattern_identifier} - {execution_result}")
    
    def get_pattern_analytics(self) -> Dict[str, Any]:
        """Get pattern recognition analytics"""
        
        total_patterns = len(self.known_patterns)
        
        # Pattern type distribution
        pattern_types = defaultdict(int)
        success_rates = []
        
        for pattern in self.known_patterns.values():
            pattern_types[pattern.pattern_type.value] += 1
            success_rates.append(pattern.success_rate)
        
        # Recent activity
        recent_observations = [
            obs for obs in self.pattern_observations 
            if time.time() - obs['timestamp'] < 7 * 24 * 3600  # Last 7 days
        ]
        
        return {
            'pattern_statistics': self.pattern_statistics,
            'total_patterns': total_patterns,
            'pattern_type_distribution': dict(pattern_types),
            'average_success_rate': statistics.mean(success_rates) if success_rates else 0.0,
            'recent_activity': {
                'observations_last_7_days': len(recent_observations),
                'successful_applications': sum(1 for obs in recent_observations if obs['execution_result']),
                'pattern_usage_frequency': len(recent_observations) / max(1, total_patterns)
            },
            'system_health': {
                'pattern_match_success_rate': (
                    self.pattern_statistics['successful_matches'] / 
                    max(1, self.pattern_statistics['successful_matches'] + self.pattern_statistics['failed_matches'])
                ),
                'pattern_application_success_rate': (
                    self.pattern_statistics['validation_successes'] / 
                    max(1, self.pattern_statistics['patterns_applied'])
                ) if self.pattern_statistics['patterns_applied'] > 0 else 0.0
            }
        }
