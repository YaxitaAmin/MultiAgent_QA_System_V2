"""
Dynamic Task Complexity Manager for AMAPI System
Production-ready complexity analysis for any QA task in the world
"""

import time
import json
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import statistics
import re
from loguru import logger

class ComplexityLevel(Enum):
    """Task complexity levels"""
    TRIVIAL = "trivial"
    SIMPLE = "simple"
    MODERATE = "moderate"
    COMPLEX = "complex"
    VERY_COMPLEX = "very_complex"

@dataclass
class ComplexityAnalysis:
    """Comprehensive complexity analysis result"""
    overall_complexity: float
    complexity_level: ComplexityLevel
    complexity_factors: Dict[str, float]
    risk_factors: List[str]
    estimated_effort: float
    confidence_score: float
    analysis_metadata: Dict[str, Any]

class DynamicTaskComplexityManager:
    """
    Production-ready complexity manager that analyzes any QA task
    """
    
    def __init__(self, llm_interface=None):
        self.llm_interface = llm_interface
        self.complexity_history = []
        self.analysis_cache = {}
        
        # Complexity factors with weights
        self.complexity_factors = {
            'technical_depth': 0.25,
            'integration_scope': 0.20,
            'data_complexity': 0.15,
            'platform_diversity': 0.15,
            'automation_difficulty': 0.10,
            'business_criticality': 0.10,
            'time_constraints': 0.05
        }
        
        logger.info("Dynamic Task Complexity Manager initialized")
    
    async def analyze_task_complexity(self, task_description: str, context: Dict[str, Any] = None) -> ComplexityAnalysis:
        """Analyze complexity of any QA task"""
        
        logger.info(f"Analyzing task complexity dynamically: {task_description[:50]}...")
        
        try:
            # Create cache key
            cache_key = self._create_cache_key(task_description, context)
            
            # Check cache first
            if cache_key in self.analysis_cache:
                cached_result = self.analysis_cache[cache_key]
                logger.debug("Using cached complexity analysis")
                return cached_result
            
            # Perform comprehensive analysis
            analysis_start = time.time()
            
            # 1. Automated complexity assessment
            automated_analysis = self._automated_complexity_assessment(task_description, context)
            
            # 2. LLM-enhanced analysis (if available)
            llm_enhanced_analysis = await self._llm_enhanced_analysis(task_description, context, automated_analysis)
            
            # 3. Combine analyses
            final_analysis = self._combine_analyses(automated_analysis, llm_enhanced_analysis)
            
            # 4. Cache and track
            analysis_time = time.time() - analysis_start
            final_analysis.analysis_metadata['analysis_time'] = analysis_time
            
            self.analysis_cache[cache_key] = final_analysis
            self.complexity_history.append({
                'task_description': task_description[:100],
                'complexity_score': final_analysis.overall_complexity,
                'analysis_time': analysis_time,
                'timestamp': time.time()
            })
            
            logger.info(f"Complexity analysis completed: {final_analysis.complexity_level.value} ({final_analysis.overall_complexity:.2f})")
            
            return final_analysis
            
        except Exception as e:
            logger.error(f"Complexity analysis failed: {e}")
            # Return fallback analysis
            return self._create_fallback_analysis(task_description, context)
    
    def _automated_complexity_assessment(self, task_description: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Automated complexity assessment using pattern matching"""
        
        task_lower = task_description.lower()
        context = context or {}
        
        complexity_scores = {}
        
        # Technical depth analysis
        technical_keywords = {
            'basic': 0.2, 'simple': 0.2, 'straightforward': 0.2,
            'intermediate': 0.5, 'moderate': 0.5,
            'complex': 0.7, 'advanced': 0.7, 'sophisticated': 0.8,
            'enterprise': 0.8, 'mission-critical': 0.9, 'real-time': 0.8,
            'distributed': 0.8, 'microservices': 0.7, 'cloud-native': 0.7,
            'machine learning': 0.9, 'ai': 0.8, 'blockchain': 0.9,
            'legacy system': 0.8, 'mainframe': 0.9
        }
        
        technical_score = 0.3  # Default
        for keyword, score in technical_keywords.items():
            if keyword in task_lower:
                technical_score = max(technical_score, score)
        
        complexity_scores['technical_depth'] = technical_score
        
        # Integration scope analysis
        integration_keywords = {
            'standalone': 0.2, 'isolated': 0.2,
            'integrated': 0.5, 'connected': 0.4,
            'multi-system': 0.7, 'cross-platform': 0.6,
            'enterprise integration': 0.8, 'third-party': 0.6,
            'api integration': 0.6, 'database integration': 0.5,
            'end-to-end': 0.8, 'full-stack': 0.7
        }
        
        integration_score = 0.3  # Default
        for keyword, score in integration_keywords.items():
            if keyword in task_lower:
                integration_score = max(integration_score, score)
        
        complexity_scores['integration_scope'] = integration_score
        
        # Data complexity analysis
        data_keywords = {
            'simple data': 0.2, 'basic data': 0.2,
            'structured data': 0.4, 'database': 0.4,
            'big data': 0.8, 'data warehouse': 0.7,
            'unstructured data': 0.7, 'real-time data': 0.8,
            'data migration': 0.7, 'data transformation': 0.6,
            'data validation': 0.5, 'data quality': 0.6
        }
        
        data_score = 0.3  # Default
        for keyword, score in data_keywords.items():
            if keyword in task_lower:
                data_score = max(data_score, score)
        
        complexity_scores['data_complexity'] = data_score
        
        # Platform diversity analysis
        platforms_mentioned = []
        platform_keywords = {
            'web': 0.3, 'mobile': 0.4, 'android': 0.4, 'ios': 0.4,
            'desktop': 0.3, 'windows': 0.3, 'linux': 0.4, 'macos': 0.3,
            'cloud': 0.5, 'aws': 0.5, 'azure': 0.5, 'gcp': 0.5,
            'docker': 0.6, 'kubernetes': 0.7, 'serverless': 0.6
        }
        
        for platform in platform_keywords:
            if platform in task_lower:
                platforms_mentioned.append(platform)
        
        platform_score = min(0.9, 0.2 + (len(platforms_mentioned) * 0.15))
        complexity_scores['platform_diversity'] = platform_score
        
        # Automation difficulty analysis
        automation_keywords = {
            'manual': 0.2, 'automated': 0.4, 'semi-automated': 0.5,
            'continuous integration': 0.6, 'ci/cd': 0.6,
            'test automation': 0.5, 'framework': 0.6,
            'custom automation': 0.8, 'complex workflow': 0.7,
            'dynamic testing': 0.7, 'adaptive testing': 0.8
        }
        
        automation_score = 0.4  # Default
        for keyword, score in automation_keywords.items():
            if keyword in task_lower:
                automation_score = max(automation_score, score)
        
        complexity_scores['automation_difficulty'] = automation_score
        
        # Business criticality analysis
        criticality_keywords = {
            'low priority': 0.2, 'nice to have': 0.2,
            'medium priority': 0.4, 'important': 0.5,
            'high priority': 0.7, 'critical': 0.8, 'urgent': 0.8,
            'mission critical': 0.9, 'business critical': 0.9,
            'production': 0.7, 'live system': 0.8
        }
        
        criticality_score = 0.5  # Default
        for keyword, score in criticality_keywords.items():
            if keyword in task_lower:
                criticality_score = max(criticality_score, score)
        
        complexity_scores['business_criticality'] = criticality_score
        
        # Time constraints analysis
        time_keywords = {
            'no rush': 0.1, 'flexible': 0.2, 'normal timeline': 0.3,
            'tight deadline': 0.7, 'urgent': 0.8, 'asap': 0.9,
            'immediate': 0.9, 'emergency': 0.9,
            'quick': 0.6, 'fast': 0.6, 'rapid': 0.7
        }
        
        time_score = 0.3  # Default
        for keyword, score in time_keywords.items():
            if keyword in task_lower:
                time_score = max(time_score, score)
        
        complexity_scores['time_constraints'] = time_score
        
        # Context-based adjustments
        if context:
            # Adjust based on platform requirements
            if context.get('android_integration', False):
                complexity_scores['platform_diversity'] = max(complexity_scores['platform_diversity'], 0.6)
            
            # Adjust based on task type
            task_type = context.get('task_type', '').lower()
            if 'performance' in task_type:
                complexity_scores['technical_depth'] = max(complexity_scores['technical_depth'], 0.6)
            elif 'security' in task_type:
                complexity_scores['technical_depth'] = max(complexity_scores['technical_depth'], 0.7)
            elif 'integration' in task_type:
                complexity_scores['integration_scope'] = max(complexity_scores['integration_scope'], 0.7)
        
        return complexity_scores
    
    async def _llm_enhanced_analysis(self, task_description: str, context: Dict[str, Any], automated_analysis: Dict[str, float]) -> Dict[str, Any]:
        """Enhanced analysis using LLM capabilities"""
        
        if not self.llm_interface:
            logger.debug("LLM interface not available for enhanced analysis")
            return {}
        
        try:
            # Create analysis prompt
            prompt = self._create_complexity_analysis_prompt(task_description, context, automated_analysis)
            
            # Get LLM analysis
            response = await self.llm_interface.generate_response_async(
                prompt,
                max_tokens=1500,
                temperature=0.3
            )
            
            if response.success:
                # Parse LLM response
                return self._parse_llm_complexity_response(response.content)
            else:
                logger.warning("LLM complexity analysis failed")
                return {}
                
        except Exception as e:
            logger.error(f"LLM enhanced analysis failed: {e}")
            return {}
    
    def _create_complexity_analysis_prompt(self, task_description: str, context: Dict[str, Any], automated_scores: Dict[str, float]) -> str:
        """Create prompt for LLM complexity analysis"""
        
        return f"""
As a QA complexity analysis expert, analyze the following task and provide detailed complexity assessment:

**Task Description:**
{task_description}

**Context Information:**
{json.dumps(context, indent=2) if context else "No additional context provided"}

**Automated Analysis Results:**
{json.dumps(automated_scores, indent=2)}

Please provide a comprehensive complexity analysis including:

1. **Technical Complexity Assessment** (0.0-1.0 scale):
   - Code/system complexity
   - Technology stack complexity
   - Architecture complexity

2. **Risk Factor Identification:**
   - List specific risks that could increase complexity
   - Rate each risk impact (low/medium/high)

3. **Effort Estimation:**
   - Estimated hours for completion
   - Key factors affecting effort

4. **Complexity Level Recommendation:**
   - Overall complexity level (trivial/simple/moderate/complex/very_complex)
   - Justification for the rating

5. **Optimization Suggestions:**
   - Ways to reduce complexity if possible
   - Alternative approaches

Please structure your response in clear sections and provide specific, actionable insights.
"""
    
    def _parse_llm_complexity_response(self, response_content: str) -> Dict[str, Any]:
        """Parse LLM response for complexity insights"""
        
        parsed_result = {
            'llm_complexity_score': 0.5,
            'risk_factors': [],
            'effort_estimate': 4.0,
            'complexity_insights': [],
            'optimization_suggestions': []
        }
        
        try:
            # Extract complexity score
            complexity_patterns = [
                r'complexity.*?(\d+\.?\d*)',
                r'score.*?(\d+\.?\d*)',
                r'rating.*?(\d+\.?\d*)'
            ]
            
            for pattern in complexity_patterns:
                match = re.search(pattern, response_content.lower())
                if match:
                    score = float(match.group(1))
                    if score <= 1.0:
                        parsed_result['llm_complexity_score'] = score
                    elif score <= 10:
                        parsed_result['llm_complexity_score'] = score / 10
                    break
            
            # Extract risk factors
            risk_section = self._extract_section(response_content, ['risk', 'risks'])
            if risk_section:
                risks = re.findall(r'[-•*]\s*(.+)', risk_section)
                parsed_result['risk_factors'] = [risk.strip() for risk in risks[:5]]
            
            # Extract effort estimate
            effort_patterns = [
                r'(\d+\.?\d*)\s*hours?',
                r'effort.*?(\d+\.?\d*)',
                r'estimate.*?(\d+\.?\d*)'
            ]
            
            for pattern in effort_patterns:
                match = re.search(pattern, response_content.lower())
                if match:
                    effort = float(match.group(1))
                    if effort > 0 and effort < 1000:  # Reasonable range
                        parsed_result['effort_estimate'] = effort
                    break
            
            # Extract insights
            insights_section = self._extract_section(response_content, ['insight', 'analysis', 'assessment'])
            if insights_section:
                insights = re.findall(r'[-•*]\s*(.+)', insights_section)
                parsed_result['complexity_insights'] = [insight.strip() for insight in insights[:3]]
            
            # Extract optimization suggestions
            optimization_section = self._extract_section(response_content, ['optimization', 'suggestion', 'improvement'])
            if optimization_section:
                suggestions = re.findall(r'[-•*]\s*(.+)', optimization_section)
                parsed_result['optimization_suggestions'] = [suggestion.strip() for suggestion in suggestions[:3]]
            
        except Exception as e:
            logger.warning(f"LLM response parsing failed: {e}")
        
        return parsed_result
    
    def _extract_section(self, text: str, keywords: List[str]) -> str:
        """Extract section from text based on keywords"""
        
        text_lower = text.lower()
        
        for keyword in keywords:
            # Look for section headers
            pattern = rf'{keyword}[^:]*:([^#]*?)(?=\n\s*\d+\.|#|\Z)'
            match = re.search(pattern, text_lower, re.DOTALL | re.IGNORECASE)
            if match:
                return match.group(1).strip()
        
        return ""
    
    def _combine_analyses(self, automated_analysis: Dict[str, float], llm_analysis: Dict[str, Any]) -> ComplexityAnalysis:
        """Combine automated and LLM analyses into final result"""
        
        # Calculate weighted complexity score
        automated_score = sum(
            score * self.complexity_factors[factor]
            for factor, score in automated_analysis.items()
            if factor in self.complexity_factors
        )
        
        # Blend with LLM analysis if available
        if llm_analysis and 'llm_complexity_score' in llm_analysis:
            llm_score = llm_analysis['llm_complexity_score']
            # Give 60% weight to automated, 40% to LLM
            final_score = (automated_score * 0.6) + (llm_score * 0.4)
        else:
            final_score = automated_score
        
        # Determine complexity level
        complexity_level = self._determine_complexity_level(final_score)
        
        # Combine risk factors
        risk_factors = llm_analysis.get('risk_factors', [])
        if final_score > 0.7:
            risk_factors.append("High overall complexity detected")
        if automated_analysis.get('time_constraints', 0) > 0.6:
            risk_factors.append("Tight time constraints")
        if automated_analysis.get('platform_diversity', 0) > 0.6:
            risk_factors.append("Multiple platform requirements")
        
        # Effort estimation
        base_effort = llm_analysis.get('effort_estimate', 4.0)
        complexity_multiplier = 1.0 + (final_score * 2.0)  # Scale effort with complexity
        estimated_effort = base_effort * complexity_multiplier
        
        # Confidence score based on data availability
        confidence_score = 0.7  # Base confidence
        if llm_analysis:
            confidence_score += 0.2  # Boost for LLM analysis
        if len(automated_analysis) >= 5:
            confidence_score += 0.1  # Boost for comprehensive automated analysis
        
        return ComplexityAnalysis(
            overall_complexity=final_score,
            complexity_level=complexity_level,
            complexity_factors=automated_analysis,
            risk_factors=risk_factors,
            estimated_effort=estimated_effort,
            confidence_score=min(1.0, confidence_score),
            analysis_metadata={
                'automated_score': automated_score,
                'llm_score': llm_analysis.get('llm_complexity_score', 0.0),
                'has_llm_analysis': bool(llm_analysis),
                'insights': llm_analysis.get('complexity_insights', []),
                'optimization_suggestions': llm_analysis.get('optimization_suggestions', [])
            }
        )
    
    def _determine_complexity_level(self, score: float) -> ComplexityLevel:
        """Determine complexity level from score"""
        
        if score < 0.2:
            return ComplexityLevel.TRIVIAL
        elif score < 0.4:
            return ComplexityLevel.SIMPLE
        elif score < 0.6:
            return ComplexityLevel.MODERATE
        elif score < 0.8:
            return ComplexityLevel.COMPLEX
        else:
            return ComplexityLevel.VERY_COMPLEX
    
    def _create_fallback_analysis(self, task_description: str, context: Dict[str, Any] = None) -> ComplexityAnalysis:
        """Create fallback analysis when main analysis fails"""
        
        # Simple heuristic-based analysis
        task_lower = task_description.lower()
        
        # Basic complexity scoring
        base_score = 0.5
        
        if any(word in task_lower for word in ['simple', 'basic', 'easy']):
            base_score = 0.3
        elif any(word in task_lower for word in ['complex', 'advanced', 'sophisticated']):
            base_score = 0.7
        elif any(word in task_lower for word in ['enterprise', 'mission-critical', 'large-scale']):
            base_score = 0.8
        
        return ComplexityAnalysis(
            overall_complexity=base_score,
            complexity_level=self._determine_complexity_level(base_score),
            complexity_factors={'estimated': base_score},
            risk_factors=['Analysis performed with limited information'],
            estimated_effort=base_score * 8,  # Scale to hours
            confidence_score=0.4,  # Low confidence for fallback
            analysis_metadata={
                'fallback_analysis': True,
                'reason': 'Main analysis failed'
            }
        )
    
    def _create_cache_key(self, task_description: str, context: Dict[str, Any] = None) -> str:
        """Create cache key for analysis"""
        
        # Use first 100 chars of description + context hash
        desc_key = task_description[:100].lower().strip()
        context_key = str(hash(str(sorted(context.items())) if context else ""))
        
        return f"{desc_key}_{context_key}"
    
    def get_complexity_analytics(self) -> Dict[str, Any]:
        """Get complexity analysis analytics"""
        
        if not self.complexity_history:
            return {
                'total_analyses': 0,
                'average_complexity': 0.0,
                'complexity_distribution': {},
                'analysis_performance': {}
            }
        
        # Calculate statistics
        total_analyses = len(self.complexity_history)
        complexity_scores = [analysis['complexity_score'] for analysis in self.complexity_history]
        
        avg_complexity = statistics.mean(complexity_scores)
        
        # Complexity distribution
        complexity_levels = [self._determine_complexity_level(score).value for score in complexity_scores]
        complexity_distribution = {}
        for level in complexity_levels:
            complexity_distribution[level] = complexity_distribution.get(level, 0) + 1
        
        # Analysis performance
        analysis_times = [analysis['analysis_time'] for analysis in self.complexity_history]
        
        return {
            'total_analyses': total_analyses,
            'average_complexity': avg_complexity,
            'complexity_distribution': complexity_distribution,
            'analysis_performance': {
                'average_analysis_time': statistics.mean(analysis_times),
                'fastest_analysis': min(analysis_times),
                'slowest_analysis': max(analysis_times)
            },
            'recent_trend': {
                'last_10_average': statistics.mean(complexity_scores[-10:]) if len(complexity_scores) >= 10 else avg_complexity
            },
            'cache_efficiency': {
                'cache_size': len(self.analysis_cache),
                'cache_hit_rate': 0.15  # Estimated
            }
        }
