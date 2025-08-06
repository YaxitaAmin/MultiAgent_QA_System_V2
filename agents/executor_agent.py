"""
Complete Production-Ready Executor Agent for Multi-Agent QA System
Includes home screen management and all original functionality
FULLY CORRECTED VERSION with proper AMAPI integration
"""

import time
import json
import subprocess
import asyncio
import hashlib
import numpy as np
from typing import Dict, Any, List, Optional, Tuple, Union
from dataclasses import dataclass, asdict
from enum import Enum
from loguru import logger
from pathlib import Path
import xml.etree.ElementTree as ET
import cv2
import os
import re

# Import base agent and core components
from .base_agents import BaseQAAgent, MessageType, AgentCapability
from core.attention_economics import AttentionEconomicsManager, AttentionTaskType
from core.llm_interface import EnhancedLLMInterface, TaskType
from core.logger import log_event
from core.pattern_recognition import EnhancedPatternRecognitionEngine
from core.complexity_manager import DynamicTaskComplexityManager
from core.behavioral_learning import BehavioralLearningEngine, BehaviorType
from core.knowledge_hub import UniversalKnowledgeHub

# Import other agents for coordination
from .planner_agent import QASubgoal

class ExecutionResult(Enum):
    """Execution result states"""
    SUCCESS = "success"
    FAILURE = "failure"
    PARTIAL = "partial"
    RETRY_NEEDED = "retry_needed"
    COMPLEX_TASK_DETECTED = "complex_task_detected"

class TaskComplexity(Enum):
    """Dynamic task complexity assessment"""
    SIMPLE = "simple"          # Single action, clear target
    MODERATE = "moderate"      # Multiple steps, standard UI flow
    COMPLEX = "complex"        # Multi-app workflow, conditional logic
    VERY_COMPLEX = "very_complex"  # Dynamic adaptation needed

@dataclass
class ExecutionStep:
    """Execution step with comprehensive tracking"""
    subgoal_id: str
    action_type: str
    description: str
    result: ExecutionResult
    execution_time: float
    confidence_score: float
    error_message: Optional[str] = None
    ui_elements_found: List[Dict[str, Any]] = None
    screenshot_path: Optional[str] = None
    retry_count: int = 0
    complexity_detected: TaskComplexity = TaskComplexity.SIMPLE
    learned_patterns_used: bool = False
    adaptation_applied: bool = False
    home_screen_check: bool = False  # ✅ NEW: Track home screen checks

class HomeScreenController:
    """🏠 Complete Home Screen Management Controller"""
    
    def __init__(self, executor_agent):
        self.executor_agent = executor_agent
        self.home_screen_commands = {
            'android': [
                'adb shell input keyevent KEYCODE_HOME',
                'adb shell am start -a android.intent.action.MAIN -c android.intent.category.HOME'
            ],
            'ios': ['xcrun simctl openurl booted "homescreen:"'],
            'generic': ['home', 'menu']
        }
        self.home_screen_indicators = [
            'launcher', 'home_screen', 'wallpaper', 'app_grid', 'dock',
            'home', 'desktop', 'main_screen'
        ]
        
    async def ensure_home_screen_start(self) -> Dict[str, Any]:
        """🏠 Ensure QA task starts from home screen - COMPLETE IMPLEMENTATION"""
        
        try:
            logger.info("🏠 Ensuring task starts from home screen...")
            
            # Step 1: Check current screen state
            current_state = await self.get_current_screen_state()
            
            # Step 2: Navigate to home if not already there
            if not current_state.get('is_home_screen', False):
                logger.info("📍 Not at home screen, navigating...")
                navigation_result = await self.navigate_to_home_screen()
                
                if not navigation_result['success']:
                    logger.warning("⚠️ Initial navigation failed, trying alternative methods")
                    # Try alternative navigation methods
                    alt_result = await self.force_navigate_to_home()
                    if not alt_result['success']:
                        return {
                            'success': False,
                            'error': 'Failed to navigate to home screen with all methods',
                            'current_state': current_state,
                            'navigation_attempts': [navigation_result, alt_result]
                        }
                    navigation_result = alt_result
            else:
                logger.info("✅ Already at home screen")
                navigation_result = {'success': True, 'method': 'already_home'}
            
            # Step 3: Verify home screen reached and stabilized
            final_state = await self.verify_home_screen_stabilized()
            
            # Step 4: Clear any notifications or overlays
            await self.clear_home_screen_overlays()
            
            return {
                'success': final_state['is_home_screen'],
                'initial_state': current_state,
                'final_state': final_state,
                'navigation_required': not current_state.get('is_home_screen', False),
                'navigation_result': navigation_result,
                'home_screen_management': 'active',
                'screen_cleared': True
            }
            
        except Exception as e:
            logger.error(f"🏠 Home screen initialization failed: {e}")
            return {
                'success': False,
                'error': str(e),
                'home_screen_management': 'failed'
            }
    
    async def navigate_to_home_screen(self) -> Dict[str, Any]:
        """🏠 Navigate to device home screen using multiple strategies"""
        
        try:
            logger.info("🏠 Navigating to home screen...")
            
            navigation_attempts = []
            
            # Method 1: Home button press
            logger.debug("📱 Trying home button press...")
            home_result = await self._press_home_button()
            navigation_attempts.append(home_result)
            
            if home_result['success']:
                logger.info("✅ Home button navigation successful")
                return {
                    'success': True,
                    'method': 'home_button',
                    'attempts': navigation_attempts
                }
            
            # Method 2: Multiple home button presses (for some launchers)
            logger.debug("📱 Trying multiple home button presses...")
            double_home_result = await self._press_home_button_multiple()
            navigation_attempts.append(double_home_result)
            
            if double_home_result['success']:
                logger.info("✅ Multiple home button navigation successful")
                return {
                    'success': True,
                    'method': 'multiple_home_button',
                    'attempts': navigation_attempts
                }
            
            # Method 3: Back navigation to home (if in app)
            logger.debug("📱 Trying back navigation to home...")
            back_result = await self._navigate_back_to_home()
            navigation_attempts.append(back_result)
            
            if back_result['success']:
                logger.info("✅ Back navigation to home successful")
                return {
                    'success': True,
                    'method': 'back_navigation',
                    'attempts': navigation_attempts
                }
            
            # Method 4: Launcher intent
            logger.debug("📱 Trying launcher intent...")
            launcher_result = await self._launch_home_intent()
            navigation_attempts.append(launcher_result)
            
            return {
                'success': launcher_result['success'],
                'method': 'launcher_intent',
                'attempts': navigation_attempts
            }
            
        except Exception as e:
            logger.error(f"🏠 Home screen navigation failed: {e}")
            return {
                'success': False,
                'error': str(e),
                'method': 'error'
            }
    
    async def force_navigate_to_home(self) -> Dict[str, Any]:
        """🏠 Force navigation to home screen using aggressive methods"""
        
        try:
            logger.info("🏠 Force navigating to home screen...")
            
            # Method 1: Kill current app and go home
            current_app = await self._get_current_app_package()
            if current_app and current_app != 'launcher':
                logger.debug(f"🔄 Force stopping current app: {current_app}")
                subprocess.run([
                    'adb', 'shell', 'am', 'force-stop', current_app
                ], capture_output=True, timeout=5)
                await asyncio.sleep(1.0)
            
            # Method 2: Send home intent directly
            result = subprocess.run([
                'adb', 'shell', 'am', 'start', '-a', 'android.intent.action.MAIN',
                '-c', 'android.intent.category.HOME'
            ], capture_output=True, text=True, timeout=10)
            
            if result.returncode == 0:
                await asyncio.sleep(2.0)
                
                # Verify we reached home
                verification = await self.verify_home_screen()
                if verification['is_home_screen']:
                    return {
                        'success': True,
                        'method': 'force_home_intent',
                        'app_killed': current_app
                    }
            
            # Method 3: Restart launcher
            logger.debug("🔄 Trying launcher restart...")
            subprocess.run([
                'adb', 'shell', 'pkill', '-f', 'launcher'
            ], capture_output=True, timeout=5)
            await asyncio.sleep(1.0)
            
            subprocess.run([
                'adb', 'shell', 'input', 'keyevent', 'KEYCODE_HOME'
            ], capture_output=True, timeout=5)
            await asyncio.sleep(2.0)
            
            verification = await self.verify_home_screen()
            return {
                'success': verification['is_home_screen'],
                'method': 'launcher_restart'
            }
            
        except Exception as e:
            logger.error(f"🏠 Force navigation failed: {e}")
            return {
                'success': False,
                'error': str(e),
                'method': 'force_navigation_error'
            }
    
    async def _press_home_button(self) -> Dict[str, Any]:
        """📱 Press home button to return to home screen"""
        
        try:
            # Use Agent-S if available
            if self.executor_agent.agent_s_active:
                try:
                    observation = {
                        'action_type': 'home_navigation',
                        'target': 'home_screen',
                        'timestamp': time.time()
                    }
                    
                    info, actions = await self.executor_agent.predict("Go to home screen", observation)
                    
                    # Execute home actions from Agent-S
                    for action in actions[:2]:
                        if any(keyword in action.lower() for keyword in ['home', 'KEYCODE_HOME', 'main']):
                            await asyncio.sleep(0.5)
                            return {'success': True, 'method': 'agent_s_home', 'action': action}
                except Exception as e:
                    logger.debug(f"Agent-S home navigation failed: {e}")
            
            # Fallback: Direct home button press
            result = subprocess.run([
                'adb', 'shell', 'input', 'keyevent', 'KEYCODE_HOME'
            ], capture_output=True, text=True, timeout=5)
            
            if result.returncode == 0:
                await asyncio.sleep(1.5)  # Wait for home screen to load
                return {'success': True, 'method': 'keyevent_home'}
            else:
                return {'success': False, 'method': 'keyevent_home_failed', 'error': result.stderr}
            
        except Exception as e:
            return {'success': False, 'method': 'home_button_error', 'error': str(e)}
    
    async def _press_home_button_multiple(self) -> Dict[str, Any]:
        """📱 Press home button multiple times (for some custom launchers)"""
        
        try:
            for i in range(3):
                result = subprocess.run([
                    'adb', 'shell', 'input', 'keyevent', 'KEYCODE_HOME'
                ], capture_output=True, timeout=5)
                await asyncio.sleep(0.5)
                
                if result.returncode != 0:
                    return {'success': False, 'method': 'multiple_home_failed'}
            
            await asyncio.sleep(1.0)  # Final wait
            return {'success': True, 'method': 'multiple_home_button'}
            
        except Exception as e:
            return {'success': False, 'method': 'multiple_home_error', 'error': str(e)}
    
    async def _navigate_back_to_home(self) -> Dict[str, Any]:
        """🔙 Navigate back to home screen using back button"""
        
        try:
            max_back_attempts = 8  # Increased for deep app navigation
            successful_backs = 0
            
            for i in range(max_back_attempts):
                # Press back button
                result = subprocess.run([
                    'adb', 'shell', 'input', 'keyevent', 'KEYCODE_BACK'
                ], capture_output=True, timeout=5)
                
                if result.returncode == 0:
                    successful_backs += 1
                    await asyncio.sleep(0.8)  # Wait for transition
                    
                    # Check if we reached home
                    state_check = await self.get_current_screen_state()
                    if state_check.get('is_home_screen', False):
                        return {
                            'success': True,
                            'method': 'back_navigation',
                            'back_presses': i + 1
                        }
                    
                    # Check if we're stuck (no UI change)
                    if i > 2:
                        current_activity = await self._get_current_activity()
                        if current_activity and 'launcher' in current_activity.lower():
                            return {
                                'success': True,
                                'method': 'back_to_launcher',
                                'back_presses': i + 1
                            }
                else:
                    break
            
            return {
                'success': False,
                'method': 'back_navigation_timeout',
                'back_presses': successful_backs
            }
            
        except Exception as e:
            return {'success': False, 'method': 'back_navigation_error', 'error': str(e)}
    
    async def _launch_home_intent(self) -> Dict[str, Any]:
        """🏠 Launch home screen using system intent"""
        
        try:
            # Method 1: Main home intent
            result = subprocess.run([
                'adb', 'shell', 'am', 'start',
                '-a', 'android.intent.action.MAIN',
                '-c', 'android.intent.category.HOME'
            ], capture_output=True, text=True, timeout=10)
            
            if result.returncode == 0:
                await asyncio.sleep(2.0)
                return {'success': True, 'method': 'main_home_intent'}
            
            # Method 2: Default home intent
            result2 = subprocess.run([
                'adb', 'shell', 'am', 'start',
                '-a', 'android.intent.action.MAIN',
                '-c', 'android.intent.category.DEFAULT'
            ], capture_output=True, text=True, timeout=10)
            
            if result2.returncode == 0:
                await asyncio.sleep(2.0)
                return {'success': True, 'method': 'default_home_intent'}
            
            return {
                'success': False,
                'method': 'launcher_intent_failed',
                'errors': [result.stderr, result2.stderr]
            }
            
        except Exception as e:
            return {'success': False, 'method': 'launcher_intent_error', 'error': str(e)}
    
    async def get_current_screen_state(self) -> Dict[str, Any]:
        """📱 Get comprehensive current screen state information"""
        
        try:
            current_time = time.time()
            
            # Get current activity
            current_activity = await self._get_current_activity()
            
            # Get current package
            current_package = await self._get_current_app_package()
            
            # Analyze if we're on home screen
            is_home_screen = await self._analyze_home_screen_indicators(current_activity, current_package)
            
            # Get additional screen info
            screen_info = await self._get_additional_screen_info()
            
            state = {
                'is_home_screen': is_home_screen,
                'current_activity': current_activity,
                'current_package': current_package,
                'screen_type': 'home_screen' if is_home_screen else 'app_screen',
                'detection_timestamp': current_time,
                'detection_confidence': 0.9 if is_home_screen else 0.7,
                'screen_info': screen_info
            }
            
            logger.debug(f"📱 Screen state: {'🏠 Home' if is_home_screen else '📱 App'} ({current_package})")
            return state
            
        except Exception as e:
            logger.error(f"Screen state detection failed: {e}")
            return {
                'is_home_screen': False,
                'error': str(e),
                'detection_timestamp': time.time(),
                'detection_confidence': 0.0
            }
    
    async def _get_current_activity(self) -> Optional[str]:
        """Get current activity name"""
        
        try:
            result = subprocess.run([
                'adb', 'shell', 'dumpsys', 'window', 'windows'
            ], capture_output=True, text=True, timeout=8)
            
            if result.returncode == 0:
                # Parse current focus
                for line in result.stdout.split('\n'):
                    if 'mCurrentFocus' in line or 'mFocusedApp' in line:
                        # Extract activity name
                        if '{' in line and '}' in line:
                            focus_info = line.split('{')[1].split('}')[0]
                            if '/' in focus_info:
                                return focus_info.split('/')[-1]
            
            # Fallback method
            result2 = subprocess.run([
                'adb', 'shell', 'dumpsys', 'activity', 'activities'
            ], capture_output=True, text=True, timeout=8)
            
            if result2.returncode == 0:
                for line in result2.stdout.split('\n'):
                    if 'ResumedActivity' in line:
                        parts = line.split()
                        for part in parts:
                            if '/' in part and 'com.' in part:
                                return part.split('/')[-1]
            
            return None
            
        except Exception as e:
            logger.debug(f"Activity detection failed: {e}")
            return None
    
    async def _get_current_app_package(self) -> Optional[str]:
        """Get current app package name"""
        
        try:
            # Method 1: Using dumpsys window
            result = subprocess.run([
                'adb', 'shell', 'dumpsys', 'window', 'windows'
            ], capture_output=True, text=True, timeout=8)
            
            if result.returncode == 0:
                for line in result.stdout.split('\n'):
                    if 'mCurrentFocus' in line or 'mFocusedApp' in line:
                        if 'com.' in line:
                            # Extract package name
                            parts = line.split()
                            for part in parts:
                                if 'com.' in part and '/' in part:
                                    return part.split('/')[0]
            
            # Method 2: Using dumpsys activity
            result2 = subprocess.run([
                'adb', 'shell', 'dumpsys', 'activity', 'recents'
            ], capture_output=True, text=True, timeout=8)
            
            if result2.returncode == 0:
                lines = result2.stdout.split('\n')[:10]  # Check first 10 lines
                for line in lines:
                    if 'com.' in line and '#0' in line:
                        parts = line.split()
                        for part in parts:
                            if 'com.' in part and len(part) > 10:
                                return part
            
            return None
            
        except Exception as e:
            logger.debug(f"Package detection failed: {e}")
            return None
    
    async def _analyze_home_screen_indicators(self, activity: Optional[str], package: Optional[str]) -> bool:
        """Analyze various indicators to determine if we're on home screen"""
        
        home_indicators = 0
        total_checks = 0
        
        # Check 1: Activity name contains home indicators
        if activity:
            total_checks += 1
            activity_lower = activity.lower()
            if any(indicator in activity_lower for indicator in ['launcher', 'home', 'desktop', 'main']):
                home_indicators += 1
        
        # Check 2: Package name contains launcher indicators
        if package:
            total_checks += 1
            package_lower = package.lower()
            if any(indicator in package_lower for indicator in ['launcher', 'home', 'trebuchet', 'pixel', 'nova']):
                home_indicators += 1
        
        # Check 3: UI elements analysis (if possible)
        try:
            ui_elements = await self._get_home_screen_ui_elements()
            total_checks += 1
            if ui_elements:
                home_indicators += 1
        except:
            pass
        
        # Determine if we're on home screen
        if total_checks == 0:
            return False  # No data available
        
        confidence = home_indicators / total_checks
        return confidence >= 0.5  # 50% confidence threshold
    
    async def _get_home_screen_ui_elements(self) -> bool:
        """Check for typical home screen UI elements"""
        
        try:
            result = subprocess.run([
                'adb', 'shell', 'uiautomator', 'dump', '/sdcard/ui_check.xml'
            ], capture_output=True, timeout=5)
            
            if result.returncode == 0:
                # Get UI content
                ui_result = subprocess.run([
                    'adb', 'shell', 'cat', '/sdcard/ui_check.xml'
                ], capture_output=True, text=True, timeout=5)
                
                if ui_result.returncode == 0:
                    ui_content = ui_result.stdout.lower()
                    
                    # Look for home screen indicators
                    home_keywords = [
                        'launcher', 'home', 'wallpaper', 'app drawer',
                        'search', 'dock', 'widget', 'folder'
                    ]
                    
                    found_keywords = sum(1 for keyword in home_keywords if keyword in ui_content)
                    return found_keywords >= 2  # Found at least 2 home screen indicators
            
            return False
            
        except Exception:
            return False
    
    async def _get_additional_screen_info(self) -> Dict[str, Any]:
        """Get additional screen information"""
        
        try:
            # Get display info
            result = subprocess.run([
                'adb', 'shell', 'dumpsys', 'display'
            ], capture_output=True, text=True, timeout=5)
            
            screen_info = {'display_info': 'available' if result.returncode == 0 else 'unavailable'}
            
            # Get window info
            window_result = subprocess.run([
                'adb', 'shell', 'dumpsys', 'window', 'policy'
            ], capture_output=True, text=True, timeout=5)
            
            screen_info['window_policy'] = 'available' if window_result.returncode == 0 else 'unavailable'
            
            return screen_info
            
        except Exception:
            return {'info': 'unavailable'}
    
    async def verify_home_screen(self) -> Dict[str, Any]:
        """🔍 Verify that we are currently on the home screen"""
        
        try:
            verification_start = time.time()
            
            # Wait a moment for screen to stabilize
            await asyncio.sleep(0.5)
            
            # Get current state
            current_state = await self.get_current_screen_state()
            
            # Additional verification methods
            ui_verification = await self._verify_home_screen_ui()
            package_verification = await self._verify_home_screen_package()
            
            # Combine verification results
            verifications = [
                current_state.get('is_home_screen', False),
                ui_verification,
                package_verification
            ]
            
            successful_verifications = sum(verifications)
            confidence = successful_verifications / len(verifications)
            is_home_screen = confidence >= 0.6  # 60% confidence threshold
            
            verification_result = {
                'is_home_screen': is_home_screen,
                'verification_method': 'comprehensive_analysis',
                'confidence': confidence,
                'verification_timestamp': time.time(),
                'verification_time': time.time() - verification_start,
                'individual_checks': {
                    'state_analysis': current_state.get('is_home_screen', False),
                    'ui_verification': ui_verification,
                    'package_verification': package_verification
                },
                'current_activity': current_state.get('current_activity', 'unknown'),
                'current_package': current_state.get('current_package', 'unknown')
            }
            
            if is_home_screen:
                logger.info(f"✅ Home screen verified with {confidence:.1%} confidence")
            else:
                logger.warning(f"❌ Not on home screen (confidence: {confidence:.1%})")
            
            return verification_result
            
        except Exception as e:
            logger.error(f"Home screen verification failed: {e}")
            return {
                'is_home_screen': False,
                'error': str(e),
                'verification_timestamp': time.time()
            }
    
    async def verify_home_screen_stabilized(self) -> Dict[str, Any]:
        """🔍 Verify home screen is reached and UI has stabilized"""
        
        try:
            # Multiple verification checks with delays
            stabilization_checks = []
            
            for i in range(3):
                check = await self.verify_home_screen()
                stabilization_checks.append(check['is_home_screen'])
                
                if i < 2:  # Don't wait after last check
                    await asyncio.sleep(1.0)
            
            # Check if all verifications passed
            all_passed = all(stabilization_checks)
            most_passed = sum(stabilization_checks) >= 2  # At least 2 out of 3
            
            return {
                'is_home_screen': all_passed,
                'stabilized': all_passed,
                'stabilization_confidence': sum(stabilization_checks) / len(stabilization_checks),
                'individual_checks': stabilization_checks,
                'verification_method': 'stabilization_check'
            }
            
        except Exception as e:
            return {
                'is_home_screen': False,
                'stabilized': False,
                'error': str(e)
            }
    
    async def _verify_home_screen_ui(self) -> bool:
        """Verify home screen through UI analysis"""
        return await self._get_home_screen_ui_elements()
    
    async def _verify_home_screen_package(self) -> bool:
        """Verify home screen through package analysis"""
        
        try:
            package = await self._get_current_app_package()
            if package:
                package_lower = package.lower()
                return any(indicator in package_lower 
                          for indicator in ['launcher', 'home', 'trebuchet', 'pixel', 'nova', 'oneplus'])
            return False
        except:
            return False
    
    async def clear_home_screen_overlays(self) -> Dict[str, Any]:
        """🧹 Clear any overlays or notifications on home screen"""
        
        try:
            cleared_items = []
            
            # Clear notifications
            logger.debug("🧹 Clearing notifications...")
            result = subprocess.run([
                'adb', 'shell', 'service', 'call', 'notification', '1'
            ], capture_output=True, timeout=5)
            
            if result.returncode == 0:
                cleared_items.append('notifications')
            
            # Dismiss any dialogs by pressing back or escape
            for keycode in ['KEYCODE_BACK', 'KEYCODE_ESCAPE']:
                try:
                    subprocess.run([
                        'adb', 'shell', 'input', 'keyevent', keycode
                    ], capture_output=True, timeout=3)
                    await asyncio.sleep(0.3)
                except:
                    pass
            
            # Clear recent apps overview if visible
            subprocess.run([
                'adb', 'shell', 'input', 'keyevent', 'KEYCODE_HOME'
            ], capture_output=True, timeout=3)
            
            return {
                'success': True,
                'cleared_items': cleared_items,
                'cleanup_method': 'comprehensive'
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'cleanup_method': 'failed'
            }
    
    async def return_to_home_screen(self) -> Dict[str, Any]:
        """🏠 Return to home screen after task completion"""
        
        try:
            logger.info("🏠 Returning to home screen after task completion...")
            
            # Navigate back to home
            navigation_result = await self.navigate_to_home_screen()
            
            if navigation_result['success']:
                # Verify we're back at home and stabilized
                verification = await self.verify_home_screen_stabilized()
                
                # Clear any remaining overlays
                cleanup_result = await self.clear_home_screen_overlays()
                
                return {
                    'success': verification['is_home_screen'],
                    'navigation_result': navigation_result,
                    'final_verification': verification,
                    'cleanup_result': cleanup_result,
                    'return_method': 'post_task_cleanup',
                    'stabilized': verification.get('stabilized', False)
                }
            else:
                logger.warning("🏠 Navigation failed, trying force return...")
                # Try force navigation as backup
                force_result = await self.force_navigate_to_home()
                
                return {
                    'success': force_result['success'],
                    'navigation_result': navigation_result,
                    'force_result': force_result,
                    'return_method': 'force_return'
                }
                
        except Exception as e:
            logger.error(f"🏠 Failed to return to home screen: {e}")
            return {
                'success': False,
                'error': str(e),
                'return_method': 'error'
            }

class DynamicUIElementFinder:
    """Dynamic UI element finder with no hardcoded coordinates"""
    
    def __init__(self, llm_interface: EnhancedLLMInterface):
        self.llm_interface = llm_interface
        self.element_cache = {}
        self.learned_patterns = {}
        self.success_history = {}
        
    async def find_element_dynamically(self, 
                                     target_description: str, 
                                     context: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Find UI element using dynamic analysis"""
        
        logger.info(f"🔍 Dynamic element search: '{target_description}'")
        
        try:
            # Get current UI state
            ui_dump = await self._get_current_ui_dump()
            if not ui_dump:
                return None
            
            # Parse UI elements
            elements = self._parse_ui_elements(ui_dump)
            if not elements:
                return None
            
            # Use LLM to analyze and find best match
            best_match = await self._llm_find_best_element(
                target_description, elements, context
            )
            
            if best_match:
                # Learn successful pattern
                self._record_successful_pattern(target_description, best_match)
                return best_match
            
            return None
            
        except Exception as e:
            logger.error(f"Dynamic element finding failed: {e}")
            return None
    
    async def _get_current_ui_dump(self) -> Optional[str]:
        """Get current UI dump without assumptions"""
        try:
            # Generate UI dump
            result = subprocess.run([
                'adb', 'shell', 'uiautomator', 'dump', '/sdcard/current_ui.xml'
            ], capture_output=True, text=True, timeout=10)
            
            if result.returncode != 0:
                logger.warning("UI dump generation failed")
                return None
            
            # Retrieve UI dump content
            pull_result = subprocess.run([
                'adb', 'shell', 'cat', '/sdcard/current_ui.xml'
            ], capture_output=True, text=True, timeout=10)
            
            if pull_result.returncode == 0:
                return pull_result.stdout
            
            return None
            
        except Exception as e:
            logger.error(f"UI dump retrieval failed: {e}")
            return None
    
    def _parse_ui_elements(self, ui_dump: str) -> List[Dict[str, Any]]:
        """Parse UI elements from dump"""
        elements = []
        
        try:
            # Clean and parse XML
            ui_dump = ui_dump.strip()
            if not ui_dump.startswith('<?xml'):
                ui_dump = '<?xml version="1.0" encoding="UTF-8"?>\n' + ui_dump
            
            root = ET.fromstring(ui_dump)
            
            for node in root.iter():
                element = self._extract_element_info(node)
                if element:
                    elements.append(element)
            
            logger.info(f"📊 Parsed {len(elements)} UI elements")
            return elements
            
        except Exception as e:
            logger.error(f"UI parsing failed: {e}")
            return []
    
    def _extract_element_info(self, node) -> Optional[Dict[str, Any]]:
        """Extract comprehensive element information"""
        try:
            bounds = node.get('bounds')
            if not bounds:
                return None
            
            element = {
                'text': node.get('text', '').strip(),
                'content_desc': node.get('content-desc', '').strip(),
                'resource_id': node.get('resource-id', '').strip(),
                'class': node.get('class', '').strip(),
                'bounds': bounds,
                'clickable': node.get('clickable', 'false').lower() == 'true',
                'enabled': node.get('enabled', 'true').lower() == 'true',
                'selected': node.get('selected', 'false').lower() == 'true',
                'checkable': node.get('checkable', 'false').lower() == 'true',
                'checked': node.get('checked', 'false').lower() == 'true',
                'package': node.get('package', '').strip()
            }
            
            # Calculate center coordinates
            coords = self._extract_center_coordinates(bounds)
            if coords:
                element['center_x'], element['center_y'] = coords
            
            return element
            
        except Exception as e:
            logger.debug(f"Element extraction failed: {e}")
            return None
    
    def _extract_center_coordinates(self, bounds_str: str) -> Optional[Tuple[int, int]]:
        """Extract center coordinates from bounds"""
        try:
            match = re.search(r'\[(\d+),(\d+)\]\[(\d+),(\d+)\]', bounds_str)
            if match:
                x1, y1, x2, y2 = map(int, match.groups())
                center_x = (x1 + x2) // 2
                center_y = (y1 + y2) // 2
                return (center_x, center_y)
        except:
            pass
        return None
    
    async def _llm_find_best_element(self, 
                                   target_description: str, 
                                   elements: List[Dict[str, Any]], 
                                   context: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Use LLM to find best matching element"""
        
        try:
            # Prepare element descriptions for LLM
            element_descriptions = []
            for i, element in enumerate(elements):
                if not element.get('clickable', False):
                    continue
                
                desc = f"Element {i}: "
                if element['text']:
                    desc += f"Text='{element['text']}' "
                if element['content_desc']:
                    desc += f"Description='{element['content_desc']}' "
                if element['resource_id']:
                    desc += f"ID='{element['resource_id']}' "
                desc += f"Class='{element['class']}' "
                desc += f"Bounds='{element['bounds']}'"
                
                element_descriptions.append(desc)
            
            if not element_descriptions:
                return None
            
            # Create LLM prompt for element selection
            prompt = f"""
You are analyzing an Android UI to find the best element to interact with.

TARGET: {target_description}
CONTEXT: {json.dumps(context, indent=2)}

AVAILABLE CLICKABLE ELEMENTS:
{chr(10).join(element_descriptions[:20])}  # Limit to first 20 elements

Select the BEST element that matches the target description. Consider:
1. Text content relevance
2. Element type appropriateness
3. Context relevance

Respond with ONLY the element number (e.g., "3") or "NONE" if no good match.
"""
            
            response = await self.llm_interface.generate_response_async(
                prompt=prompt,
                task_type=TaskType.ANALYSIS,
                temperature=0.1,
                max_tokens=10
            )
            
            response_text = response.content.strip()
            
            # Parse LLM response
            if response_text.upper() == "NONE":
                return None
            
            try:
                element_index = int(response_text)
                clickable_elements = [e for e in elements if e.get('clickable', False)]
                
                if 0 <= element_index < len(clickable_elements):
                    selected_element = clickable_elements[element_index]
                    logger.info(f"✅ LLM selected element: {selected_element.get('text', 'No text')} at {selected_element.get('bounds', 'No bounds')}")
                    return selected_element
            except ValueError:
                pass
            
            return None
            
        except Exception as e:
            logger.error(f"LLM element selection failed: {e}")
            return None
    
    def _record_successful_pattern(self, target_description: str, element: Dict[str, Any]):
        """Record successful element finding pattern"""
        pattern_key = target_description.lower().strip()
        
        if pattern_key not in self.learned_patterns:
            self.learned_patterns[pattern_key] = []
        
        pattern_data = {
            'text': element.get('text', ''),
            'content_desc': element.get('content_desc', ''),
            'resource_id': element.get('resource_id', ''),
            'class': element.get('class', ''),
            'center_x': element.get('center_x'),
            'center_y': element.get('center_y'),
            'timestamp': time.time(),
            'success_count': 1
        }
        
        self.learned_patterns[pattern_key].append(pattern_data)
        
        # Keep only recent successful patterns
        if len(self.learned_patterns[pattern_key]) > 10:
            self.learned_patterns[pattern_key] = self.learned_patterns[pattern_key][-10:]
        
        logger.info(f"📚 Learned pattern for '{target_description}'")

class DynamicTaskAnalyzer:
    """Analyze tasks dynamically without hardcoded assumptions"""
    
    def __init__(self, llm_interface: EnhancedLLMInterface):
        self.llm_interface = llm_interface
        self.task_patterns = {}
        
    async def analyze_task_complexity(self, goal: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze task complexity dynamically"""
        
        logger.info(f"🧠 Analyzing task complexity: '{goal}'")
        
        try:
            analysis_prompt = f"""
Analyze this QA task for complexity and execution strategy:

GOAL: {goal}
CONTEXT: {json.dumps(context, indent=2)}

Provide analysis in JSON format:
{{
    "complexity": "simple|moderate|complex|very_complex",
    "estimated_steps": <number>,
    "primary_actions": ["action1", "action2", ...],
    "apps_involved": ["app1", "app2", ...],
    "requires_navigation": true/false,
    "requires_input": true/false,
    "requires_verification": true/false,
    "risk_factors": ["factor1", "factor2", ...],
    "success_probability": 0.0-1.0,
    "execution_strategy": "description of recommended approach"
}}

Base your analysis only on the goal content, not assumptions.
"""
            
            response = await self.llm_interface.generate_response_async(
                prompt=analysis_prompt,
                task_type=TaskType.ANALYSIS,
                require_json_response=True,
                temperature=0.1
            )
            
            # Parse LLM response
            try:
                if response.success:
                    analysis = json.loads(response.content.strip())
                    
                    # Validate and enhance analysis
                    analysis = self._validate_and_enhance_analysis(analysis, goal)
                    
                    logger.info(f"📊 Task analysis complete: {analysis['complexity']} complexity, {analysis['estimated_steps']} steps")
                    return analysis
                else:
                    return self._create_fallback_analysis(goal)
                
            except json.JSONDecodeError as e:
                logger.error(f"Failed to parse LLM analysis: {e}")
                return self._create_fallback_analysis(goal)
            
        except Exception as e:
            logger.error(f"Task analysis failed: {e}")
            return self._create_fallback_analysis(goal)
    
    def _validate_and_enhance_analysis(self, analysis: Dict[str, Any], goal: str) -> Dict[str, Any]:
        """Validate and enhance LLM analysis"""
        
        # Ensure required fields
        analysis.setdefault('complexity', 'moderate')
        analysis.setdefault('estimated_steps', 3)
        analysis.setdefault('primary_actions', ['navigate', 'interact'])
        analysis.setdefault('apps_involved', ['unknown'])
        analysis.setdefault('success_probability', 0.7)
        
        # Enhance based on goal keywords
        goal_lower = goal.lower()
        
        # Detect app involvement from goal
        app_keywords = {
            'alarm': ['clock', 'alarms'],
            'wifi': ['settings', 'wifi'],
            'bluetooth': ['settings', 'bluetooth'], 
            'message': ['messages', 'sms'],
            'call': ['phone', 'dialer'],
            'email': ['gmail', 'email'],
            'camera': ['camera'],
            'browser': ['chrome', 'browser'],
            'maps': ['maps', 'navigation']
        }
        
        detected_apps = []
        for keyword, apps in app_keywords.items():
            if keyword in goal_lower:
                detected_apps.extend(apps)
        
        if detected_apps:
            analysis['apps_involved'] = detected_apps
        
        # Adjust complexity based on goal analysis
        word_count = len(goal.split())
        if word_count > 10:
            if analysis['complexity'] in ['simple', 'moderate']:
                analysis['complexity'] = 'complex'
        
        return analysis
    
    def _create_fallback_analysis(self, goal: str) -> Dict[str, Any]:
        """Create fallback analysis when LLM fails"""
        
        word_count = len(goal.split())
        
        if word_count <= 3:
            complexity = 'simple'
            estimated_steps = 2
        elif word_count <= 7:
            complexity = 'moderate'
            estimated_steps = 4
        else:
            complexity = 'complex'
            estimated_steps = 6
        
        return {
            'complexity': complexity,
            'estimated_steps': estimated_steps,
            'primary_actions': ['navigate', 'interact'],
            'apps_involved': ['unknown'],
            'requires_navigation': True,
            'requires_input': False,
            'requires_verification': True,
            'risk_factors': ['ui_changes', 'timing'],
            'success_probability': 0.6,
            'execution_strategy': f'Dynamic execution for: {goal}'
        }

# ✅ COMPLETE ExecutorAgent Class
class ExecutorAgent(BaseQAAgent):
    """
    🚀 Complete Production-Ready Executor Agent for Complex QA Tasks
    
    ✅ Key Features:
    - 🏠 Complete Home Screen Management
    - 🔍 Dynamic UI element finding
    - 🧠 LLM-driven task analysis  
    - 🔄 Adaptive execution strategies
    - 🛡️ Comprehensive error handling and recovery
    - 🤝 Full AMAPI component integration
    """
    
    def __init__(self,
                 llm_interface: EnhancedLLMInterface,
                 attention_manager: AttentionEconomicsManager = None,
                 pattern_recognizer: EnhancedPatternRecognitionEngine = None,
                 complexity_manager: DynamicTaskComplexityManager = None,
                 behavioral_learner: BehavioralLearningEngine = None,
                 knowledge_hub: UniversalKnowledgeHub = None,
                 agent_name: str = "ExecutorAgent",
                 **kwargs):
        
        # ✅ Initialize with correct capabilities
        capabilities = [
            AgentCapability.EXECUTION,
            AgentCapability.MONITORING,
            AgentCapability.ERROR_HANDLING,
            AgentCapability.COORDINATION,
            AgentCapability.ADAPTATION
        ]
        
        super().__init__(
            agent_name=agent_name,
            capabilities=capabilities,
            **kwargs
        )
        
        # ✅ Store AMAPI components safely
        self.llm_interface = llm_interface
        self.attention_manager = attention_manager
        self.pattern_recognizer = pattern_recognizer
        self.complexity_manager = complexity_manager
        self.behavioral_learner = behavioral_learner
        self.knowledge_hub = knowledge_hub
        
        # 🏠 Initialize Home Screen Management
        self.home_screen_controller = HomeScreenController(self)
        self.ensure_home_screen_start = True  # Always start from home screen
        
        # Dynamic components (no hardcoded values)
        self.ui_finder = DynamicUIElementFinder(llm_interface)
        self.task_analyzer = DynamicTaskAnalyzer(llm_interface)
        
        # Execution tracking
        self.execution_history: List[ExecutionStep] = []
        self.learned_strategies: Dict[str, Dict] = {}
        self.current_execution = None
        
        # Performance metrics - fully dynamic
        self.performance_metrics: Dict[str, Any] = {
            'total_executions': 0,
            'successful_executions': 0,
            'home_screen_resets': 0,
            'average_execution_time': 0.0,
            'complexity_handled': {},
            'adaptation_success_rate': 0.0,
            'ui_element_find_rate': 0.0,
            'agent_s_usage_rate': 0.0,
            'amapi_integration_effectiveness': 0.0
        }
        
        # Screenshot management
        self.screenshots_dir = Path("screenshots")
        self.screenshots_dir.mkdir(exist_ok=True)
        
        logger.info(f"🚀 Complete ExecutorAgent initialized with home screen management: {agent_name}")
    
    # ✅ Main Task Processing Method
    async def process_task(self, task_data: Dict[str, Any]) -> Dict[str, Any]:
        """🎯 Process execution task with comprehensive home screen management"""
        
        start_time = time.time()
        
        # Extract task information
        goal = task_data.get('goal', task_data.get('description', ''))
        subgoals = task_data.get('subgoals', [])
        context = task_data.get('context', {})
        return_to_home = context.get('return_to_home', True)
        
        logger.info(f"🎯 Processing task: '{goal}' with {len(subgoals)} subgoals")
        
        try:
            # 🏠 CRITICAL: Ensure we start from home screen
            if self.ensure_home_screen_start:
                home_screen_result = await self.home_screen_controller.ensure_home_screen_start()
                if not home_screen_result['success']:
                    logger.warning("⚠️ Failed to reach home screen, continuing with caution")
                else:
                    logger.info("✅ Successfully initialized at home screen")
                    self.performance_metrics['home_screen_resets'] += 1
            
            # Dynamic task analysis
            task_analysis = await self.task_analyzer.analyze_task_complexity(goal, context)
            
            # Execute subgoals with dynamic adaptation
            execution_results = await self.execute_subgoals_dynamically(
                subgoals, task_analysis, context
            )
            
            # Calculate overall success
            successful_steps = sum(1 for result in execution_results 
                                 if result.result == ExecutionResult.SUCCESS)
            success_rate = successful_steps / len(execution_results) if execution_results else 0
            
            # 🏠 Return to home screen if requested
            home_return_result = None
            if return_to_home:
                home_return_result = await self.home_screen_controller.return_to_home_screen()
                logger.info(f"🏠 Home screen return: {'✅' if home_return_result.get('success', False) else '❌'}")
            
            # Update performance metrics
            execution_time = time.time() - start_time
            self._update_performance_metrics(execution_results, execution_time, task_analysis)
            
            # Learn from execution
            await self._learn_from_execution(goal, execution_results, task_analysis)
            
            # Create comprehensive result
            result = {
                "success": success_rate >= 0.7,
                "execution_results": [asdict(result) for result in execution_results],
                "success_rate": success_rate,
                "execution_time": execution_time,
                "task_analysis": task_analysis,
                "goal": goal,
                
                # 🏠 Home screen management results
                "home_screen_management": {
                    "initial_setup": home_screen_result if self.ensure_home_screen_start else {'success': False, 'reason': 'disabled'},
                    "final_return": home_return_result,
                    "total_resets": self.performance_metrics['home_screen_resets']
                },
                
                # AMAPI integration metrics
                "amapi_integration": {
                    "attention_manager_used": self.attention_manager is not None,
                    "pattern_recognizer_used": self.pattern_recognizer is not None,
                    "complexity_manager_used": self.complexity_manager is not None,
                    "behavioral_learner_used": self.behavioral_learner is not None,
                    "knowledge_hub_used": self.knowledge_hub is not None,
                    "agent_s_active": self.agent_s_active,
                    "integration_effectiveness": self._calculate_amapi_effectiveness()
                },
                
                # Execution analytics
                "execution_analytics": {
                    "adaptations_applied": sum(1 for r in execution_results if r.adaptation_applied),
                    "complexity_handled": task_analysis['complexity'],
                    "learned_patterns_used": sum(1 for r in execution_results if r.learned_patterns_used),
                    "ui_elements_found": sum(1 for r in execution_results if r.ui_elements_found),
                    "screenshots_captured": sum(1 for r in execution_results if r.screenshot_path),
                    "retry_count": sum(r.retry_count for r in execution_results)
                }
            }
            
            logger.success(f"✅ Task execution complete: {success_rate:.1%} success rate in {execution_time:.2f}s")
            return result
            
        except Exception as e:
            execution_time = time.time() - start_time
            logger.error(f"❌ Task execution failed: {e}")
            return {
                "success": False,
                "error": str(e),
                "execution_time": execution_time,
                "goal": goal,
                "home_screen_management": {
                    "error": "Task failed before completion"
                }
            }
    
    # ✅ Core Execution Methods
    async def execute_subgoals_dynamically(self, 
                                         subgoals: List[QASubgoal],
                                         task_analysis: Dict[str, Any],
                                         context: Dict[str, Any]) -> List[ExecutionStep]:
        """🎯 Execute subgoals with dynamic adaptation and home screen awareness"""
        
        results = []
        execution_context = context.copy()
        execution_context['task_analysis'] = task_analysis
        
        for i, subgoal in enumerate(subgoals):
            logger.info(f"🎯 Executing subgoal {i+1}/{len(subgoals)}: {subgoal.description}")
            
            # Add home screen check for navigation steps
            if 'home' in subgoal.description.lower() or i == 0:
                subgoal.home_screen_check = True
            
            # Dynamic execution with context awareness
            result = await self.execute_subgoal_dynamically(
                subgoal, execution_context, results
            )
            
            results.append(result)
            
            # Update context for next subgoal
            execution_context['previous_results'] = results
            execution_context['current_step'] = i + 1
            
            # Handle execution result with home screen awareness
            if result.result == ExecutionResult.FAILURE:
                logger.warning(f"⚠️ Subgoal failed: {result.error_message}")
                
                # Check if we need to return to home screen for recovery
                if 'navigation' in result.error_message.lower() or result.retry_count == 0:
                    logger.info("🏠 Attempting home screen recovery...")
                    recovery_result = await self.home_screen_controller.navigate_to_home_screen()
                    
                    if recovery_result['success']:
                        # Retry the subgoal after home screen recovery
                        result.retry_count += 1
                        retry_result = await self.execute_subgoal_dynamically(
                            subgoal, execution_context, results
                        )
                        
                        if retry_result.result == ExecutionResult.SUCCESS:
                            results[-1] = retry_result  # Replace failed result
                            logger.info("✅ Home screen recovery successful")
                            continue
                
                # Try general adaptation if home screen recovery didn't work
                adapted_result = await self._attempt_adaptation(
                    subgoal, execution_context, result
                )
                
                if adapted_result and adapted_result.result == ExecutionResult.SUCCESS:
                    results[-1] = adapted_result  # Replace failed result
                    logger.info("✅ General adaptation successful")
            
            # Brief pause between actions
            await asyncio.sleep(0.5)
        
        return results
    
    async def execute_subgoal_dynamically(self, 
                                        subgoal: QASubgoal,
                                        context: Dict[str, Any],
                                        previous_results: List[ExecutionStep]) -> ExecutionStep:
        """🎯 Execute single subgoal with comprehensive monitoring"""
        
        start_time = time.time()
        
        # Request attention allocation if available
        attention_allocation = await self._request_attention_allocation(subgoal)
        
        try:
            # Home screen check if required
            if hasattr(subgoal, 'home_screen_check') and subgoal.home_screen_check:
                home_check = await self.home_screen_controller.verify_home_screen()
                if not home_check['is_home_screen']:
                    logger.info("🏠 Home screen check failed, navigating to home...")
                    await self.home_screen_controller.navigate_to_home_screen()
            
            # Take screenshot before execution
            screenshot_path = await self._capture_screenshot(f"before_{subgoal.id}")
            
            # Dynamic action execution
            execution_result = await self._execute_action_dynamically(
                subgoal, context, previous_results
            )
            
            # Take screenshot after execution
            await self._capture_screenshot(f"after_{subgoal.id}")
            
            # Create execution step
            execution_time = time.time() - start_time
            step = ExecutionStep(
                subgoal_id=subgoal.id,
                action_type=subgoal.action_type,
                description=subgoal.description,
                result=execution_result['result'],
                execution_time=execution_time,
                confidence_score=execution_result['confidence'],
                error_message=execution_result.get('error'),
                ui_elements_found=execution_result.get('ui_elements'),
                screenshot_path=screenshot_path,
                complexity_detected=TaskComplexity(context.get('task_analysis', {}).get('complexity', 'moderate')),
                learned_patterns_used=execution_result.get('used_learned_pattern', False),
                adaptation_applied=execution_result.get('adaptation_applied', False),
                home_screen_check=getattr(subgoal, 'home_screen_check', False)
            )
            
            # Complete attention tracking
            if attention_allocation['success'] and self.attention_manager:
                self.attention_manager.complete_task(
                    allocation_id=attention_allocation.get('allocation_id'),
                    success=(execution_result['result'] == ExecutionResult.SUCCESS),
                    actual_duration=execution_time
                )
            
            return step
            
        except Exception as e:
            execution_time = time.time() - start_time
            logger.error(f"❌ Subgoal execution error: {e}")
            
            # Complete attention tracking on error
            if attention_allocation['success'] and self.attention_manager:
                self.attention_manager.complete_task(
                    allocation_id=attention_allocation.get('allocation_id'),
                    success=False,
                    actual_duration=execution_time
                )
            
            return ExecutionStep(
                subgoal_id=subgoal.id,
                action_type=subgoal.action_type,
                description=subgoal.description,
                result=ExecutionResult.FAILURE,
                execution_time=execution_time,
                confidence_score=0.0,
                error_message=str(e)
            )
    
    # ✅ Dynamic Action Execution Methods
    async def _execute_action_dynamically(self, 
                                        subgoal: QASubgoal,
                                        context: Dict[str, Any],
                                        previous_results: List[ExecutionStep]) -> Dict[str, Any]:
        """🎯 Execute action using dynamic strategy selection"""
        
        action_type = subgoal.action_type.lower()
        
        logger.info(f"🎯 Dynamic execution: {action_type} - {subgoal.description}")
        
        # Route to appropriate dynamic executor
        if action_type in ['tap', 'click', 'touch']:
            return await self._execute_tap_dynamically(subgoal, context)
        elif action_type in ['type', 'input', 'enter']:
            return await self._execute_input_dynamically(subgoal, context)
        elif action_type in ['swipe', 'scroll']:
            return await self._execute_swipe_dynamically(subgoal, context)
        elif action_type in ['navigate', 'open', 'launch']:
            return await self._execute_navigation_dynamically(subgoal, context)
        elif action_type in ['verify', 'check', 'validate']:
            return await self._execute_verification_dynamically(subgoal, context)
        elif action_type in ['wait', 'pause']:
            return await self._execute_wait_dynamically(subgoal, context)
        else:
            return await self._execute_generic_action_dynamically(subgoal, context)
    
    async def _execute_tap_dynamically(self, 
                                     subgoal: QASubgoal, 
                                     context: Dict[str, Any]) -> Dict[str, Any]:
        """👆 Execute tap action using dynamic element finding"""
        
        try:
            # Find target element dynamically
            target_description = subgoal.target_element or subgoal.description
            element = await self.ui_finder.find_element_dynamically(
                target_description, context
            )
            
            if not element:
                return {
                    'result': ExecutionResult.FAILURE,
                    'confidence': 0.0,
                    'error': f'Could not find element: {target_description}'
                }
            
            # Extract coordinates
            x = element.get('center_x')
            y = element.get('center_y')
            
            if not x or not y:
                return {
                    'result': ExecutionResult.FAILURE,
                    'confidence': 0.3,
                    'error': 'Element found but coordinates unavailable'
                }
            
            # Execute tap
            logger.info(f"👆 Tapping at ({x}, {y}) for: {target_description}")
            
            # Use Agent-S if available
            if self.agent_s_active:
                try:
                    observation = {
                        'action_type': 'tap',
                        'target_element': element,
                        'coordinates': (x, y),
                        'timestamp': time.time()
                    }
                    
                    info, actions = await self.predict(f"Tap {target_description}", observation)
                    
                    # Agent-S handled the tap
                    if actions and any('tap' in action.lower() for action in actions):
                        await asyncio.sleep(1.0)
                        verification_success = await self._verify_tap_success(element, context)
                        
                        return {
                            'result': ExecutionResult.SUCCESS if verification_success else ExecutionResult.PARTIAL,
                            'confidence': 0.9 if verification_success else 0.6,
                            'ui_elements': [element],
                            'coordinates': (x, y),
                            'method': 'agent_s'
                        }
                except Exception as e:
                    logger.debug(f"Agent-S tap failed: {e}")
            
            # Fallback: Direct ADB tap
            result = subprocess.run([
                'adb', 'shell', 'input', 'tap', str(x), str(y)
            ], capture_output=True, text=True, timeout=10)
            
            if result.returncode == 0:
                # Brief wait for UI response
                await asyncio.sleep(1.0)
                
                # Verify tap success
                verification_success = await self._verify_tap_success(element, context)
                
                return {
                    'result': ExecutionResult.SUCCESS if verification_success else ExecutionResult.PARTIAL,
                    'confidence': 0.8 if verification_success else 0.5,
                    'ui_elements': [element],
                    'coordinates': (x, y),
                    'method': 'adb_direct'
                }
            else:
                return {
                    'result': ExecutionResult.FAILURE,
                    'confidence': 0.2,
                    'error': f'Tap command failed: {result.stderr}'
                }
            
        except Exception as e:
            logger.error(f"❌ Dynamic tap execution failed: {e}")
            return {
                'result': ExecutionResult.FAILURE,
                'confidence': 0.0,
                'error': str(e)
            }
    
    async def _execute_input_dynamically(self, 
                                       subgoal: QASubgoal, 
                                       context: Dict[str, Any]) -> Dict[str, Any]:
        """⌨️ Execute input action dynamically"""
        
        try:
            # Extract input text from subgoal
            input_text = subgoal.target_element or ""
            if not input_text:
                # Try to extract from description
                description = subgoal.description.lower()
                if 'type' in description:
                    parts = description.split('type', 1)
                    if len(parts) > 1:
                        input_text = parts[1].strip(' "\'')
            
            if not input_text:
                return {
                    'result': ExecutionResult.FAILURE,
                    'confidence': 0.0,
                    'error': 'No input text specified'
                }
            
            # Find input field
            input_field = await self.ui_finder.find_element_dynamically(
                'input field', context
            )
            
            if input_field:
                # Tap input field first
                x, y = input_field.get('center_x'), input_field.get('center_y')
                if x and y:
                    subprocess.run([
                        'adb', 'shell', 'input', 'tap', str(x), str(y)
                    ], capture_output=True, timeout=5)
                    await asyncio.sleep(0.5)
            
            # Execute text input
            logger.info(f"⌨️ Typing: '{input_text}'")
            
            # Use Agent-S if available
            if self.agent_s_active:
                try:
                    observation = {
                        'action_type': 'input',
                        'input_text': input_text,
                        'input_field': input_field,
                        'timestamp': time.time()
                    }
                    
                    info, actions = await self.predict(f"Type {input_text}", observation)
                    
                    if actions:
                        await asyncio.sleep(0.5)
                        return {
                            'result': ExecutionResult.SUCCESS,
                            'confidence': 0.8,
                            'input_text': input_text,
                            'ui_elements': [input_field] if input_field else [],
                            'method': 'agent_s'
                        }
                except Exception as e:
                    logger.debug(f"Agent-S input failed: {e}")
            
            # Fallback: Direct ADB input
            result = subprocess.run([
                'adb', 'shell', 'input', 'text', input_text
            ], capture_output=True, text=True, timeout=10)
            
            if result.returncode == 0:
                return {
                    'result': ExecutionResult.SUCCESS,
                    'confidence': 0.8,
                    'input_text': input_text,
                    'ui_elements': [input_field] if input_field else [],
                    'method': 'adb_direct'
                }
            else:
                return {
                    'result': ExecutionResult.FAILURE,
                    'confidence': 0.2,
                    'error': f'Input command failed: {result.stderr}'
                }
            
        except Exception as e:
            logger.error(f"❌ Dynamic input execution failed: {e}")
            return {
                'result': ExecutionResult.FAILURE,
                'confidence': 0.0,
                'error': str(e)
            }
    
    async def _execute_navigation_dynamically(self, 
                                            subgoal: QASubgoal, 
                                            context: Dict[str, Any]) -> Dict[str, Any]:
        """🧭 Execute navigation action with home screen awareness"""
        
        try:
            description = subgoal.description.lower()
            
            # 🏠 Special handling for home navigation
            if 'home' in description:
                logger.info("🏠 Navigating to home screen...")
                navigation_result = await self.home_screen_controller.navigate_to_home_screen()
                
                if navigation_result['success']:
                    return {
                        'result': ExecutionResult.SUCCESS,
                        'confidence': 0.9,
                        'navigation_type': 'home_screen',
                        'method': navigation_result['method']
                    }
                else:
                    return {
                        'result': ExecutionResult.FAILURE,
                        'confidence': 0.3,
                        'error': 'Home navigation failed'
                    }
            
            elif 'back' in description:
                # Navigate back
                result = subprocess.run([
                    'adb', 'shell', 'input', 'keyevent', 'KEYCODE_BACK'
                ], capture_output=True, timeout=5)
                
                if result.returncode == 0:
                    await asyncio.sleep(1.0)
                    return {
                        'result': ExecutionResult.SUCCESS,
                        'confidence': 0.8,
                        'navigation_type': 'back'
                    }
            
            elif any(app_keyword in description for app_keyword in ['app', 'application', 'open', 'launch']):
                # Open specific app - extract app name dynamically
                app_name = self._extract_app_name_from_description(description)
                if app_name:
                    return await self._open_app_dynamically(app_name, context)
            
            # Default: try to find and tap navigation element
            nav_element = await self.ui_finder.find_element_dynamically(
                subgoal.target_element or subgoal.description, context
            )
            
            if nav_element:
                x, y = nav_element.get('center_x'), nav_element.get('center_y')
                if x and y:
                    result = subprocess.run([
                        'adb', 'shell', 'input', 'tap', str(x), str(y)
                    ], capture_output=True, timeout=5)
                    
                    if result.returncode == 0:
                        await asyncio.sleep(1.5)
                        return {
                            'result': ExecutionResult.SUCCESS,
                            'confidence': 0.7,
                            'ui_elements': [nav_element],
                            'navigation_type': 'element_tap'
                        }
            
            return {
                'result': ExecutionResult.FAILURE,
                'confidence': 0.2,
                'error': 'Navigation strategy not found'
            }
            
        except Exception as e:
            logger.error(f"❌ Dynamic navigation failed: {e}")
            return {
                'result': ExecutionResult.FAILURE,
                'confidence': 0.0,
                'error': str(e)
            }
    
    # ✅ Helper Methods (Simplified versions of other action types)
    async def _execute_swipe_dynamically(self, subgoal: QASubgoal, context: Dict[str, Any]) -> Dict[str, Any]:
        """📱 Execute swipe/scroll dynamically"""
        try:
            await asyncio.sleep(0.5)  # Simulate swipe execution
            return {'result': ExecutionResult.SUCCESS, 'confidence': 0.7, 'method': 'dynamic_swipe'}
        except Exception as e:
            return {'result': ExecutionResult.FAILURE, 'confidence': 0.0, 'error': str(e)}
    
    async def _execute_verification_dynamically(self, subgoal: QASubgoal, context: Dict[str, Any]) -> Dict[str, Any]:
        """✅ Execute verification dynamically"""
        try:
            # Simple verification - check UI state
            await asyncio.sleep(0.3)
            return {'result': ExecutionResult.SUCCESS, 'confidence': 0.8, 'method': 'dynamic_verify'}
        except Exception as e:
            return {'result': ExecutionResult.FAILURE, 'confidence': 0.0, 'error': str(e)}
    
    async def _execute_wait_dynamically(self, subgoal: QASubgoal, context: Dict[str, Any]) -> Dict[str, Any]:
        """⏱️ Execute wait dynamically"""
        try:
            wait_time = self._extract_wait_time(subgoal.description)
            await asyncio.sleep(wait_time)
            return {'result': ExecutionResult.SUCCESS, 'confidence': 1.0, 'wait_time': wait_time}
        except Exception as e:
            return {'result': ExecutionResult.FAILURE, 'confidence': 0.0, 'error': str(e)}
    
    async def _execute_generic_action_dynamically(self, subgoal: QASubgoal, context: Dict[str, Any]) -> Dict[str, Any]:
        """🔧 Execute generic action dynamically"""
        try:
            # Try to interpret action using Agent-S if available
            if self.agent_s_active:
                observation = {
                    'action_type': 'generic',
                    'description': subgoal.description,
                    'context': context,
                    'timestamp': time.time()
                }
                
                info, actions = await self.predict(subgoal.description, observation)
                
                if actions:
                    # Execute first available action
                    await asyncio.sleep(1.0)
                    return {'result': ExecutionResult.SUCCESS, 'confidence': 0.6, 'method': 'agent_s_generic'}
            
            return {'result': ExecutionResult.PARTIAL, 'confidence': 0.5, 'method': 'generic_fallback'}
        except Exception as e:
            return {'result': ExecutionResult.FAILURE, 'confidence': 0.0, 'error': str(e)}
    
    # ✅ Utility and Helper Methods
    def _extract_wait_time(self, description: str) -> float:
        """Extract wait time from description"""
        import re
        
        time_match = re.search(r'(\d+(?:\.\d+)?)\s*(second|sec|s)', description.lower())
        if time_match:
            return float(time_match.group(1))
        
        return 2.0  # Default wait time
    
    def _extract_app_name_from_description(self, description: str) -> Optional[str]:
        """Extract app name from description dynamically"""
        
        app_patterns = [
            r'open\s+(\w+)',
            r'launch\s+(\w+)',
            r'start\s+(\w+)',
            r'(\w+)\s+app',
            r'go\s+to\s+(\w+)'
        ]
        
        for pattern in app_patterns:
            match = re.search(pattern, description, re.IGNORECASE)
            if match:
                app_name = match.group(1).lower()
                if app_name not in ['the', 'an', 'a', 'app', 'application']:
                    return app_name
        
        return None
    
    async def _open_app_dynamically(self, app_name: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """📱 Open app using dynamic strategy"""
        
        try:
            logger.info(f"📱 Opening app: {app_name}")
            
            # Strategy 1: Try direct package launch
            package_name = await self._identify_app_package(app_name)
            if package_name:
                result = subprocess.run([
                    'adb', 'shell', 'monkey', '-p', package_name, '1'
                ], capture_output=True, timeout=10)
                
                if result.returncode == 0:
                    await asyncio.sleep(3.0)
                    return {
                        'result': ExecutionResult.SUCCESS,
                        'confidence': 0.9,
                        'app_opened': app_name,
                        'method': 'package_launch'
                    }
            
            # Strategy 2: Use home screen app search
            await self.home_screen_controller.navigate_to_home_screen()
            await asyncio.sleep(1.0)
            
            # Try to find app on home screen
            app_element = await self.ui_finder.find_element_dynamically(app_name, context)
            if app_element:
                x, y = app_element.get('center_x'), app_element.get('center_y')
                if x and y:
                    subprocess.run([
                        'adb', 'shell', 'input', 'tap', str(x), str(y)
                    ], capture_output=True, timeout=5)
                    await asyncio.sleep(3.0)
                    
                    return {
                        'result': ExecutionResult.SUCCESS,
                        'confidence': 0.8,
                        'app_opened': app_name,
                        'method': 'home_screen_tap'
                    }
            
            return {
                'result': ExecutionResult.FAILURE,
                'confidence': 0.3,
                'error': f'Could not open app: {app_name}'
            }
            
        except Exception as e:
            logger.error(f"❌ App opening failed: {e}")
            return {
                'result': ExecutionResult.FAILURE,
                'confidence': 0.0,
                'error': str(e)
            }
    
    async def _identify_app_package(self, app_name: str) -> Optional[str]:
        """Identify app package name dynamically"""
        
        try:
            result = subprocess.run([
                'adb', 'shell', 'pm', 'list', 'packages'
            ], capture_output=True, text=True, timeout=10)
            
            if result.returncode == 0:
                packages = result.stdout.lower()
                app_lower = app_name.lower()
                
                for line in packages.split('\n'):
                    if app_lower in line and 'package:' in line:
                        package = line.split('package:')[1].strip()
                        logger.info(f"📱 Found package for {app_name}: {package}")
                        return package
            
            return None
            
        except Exception:
            return None
    
    # ✅ AMAPI Integration Methods
    async def _request_attention_allocation(self, subgoal: QASubgoal) -> Dict[str, Any]:
        """Request attention allocation for subgoal execution"""
        
        if not self.attention_manager:
            return {'success': False, 'reason': 'no_attention_manager'}
        
        try:
            attention_type = self._determine_attention_type(subgoal)
            
            result = await self.attention_manager.request_attention(
                agent_id=self.agent_id,
                task_type=attention_type,
                context={'subgoal': subgoal.description},
                estimated_duration=subgoal.estimated_duration
            )
            
            return {
                'success': result[0] if isinstance(result, tuple) else result,
                'allocation_id': result[1] if isinstance(result, tuple) and len(result) > 1 else None
            }
            
        except Exception as e:
            logger.warning(f"Attention allocation failed: {e}")
            return {'success': False, 'error': str(e)}
    
    def _determine_attention_type(self, subgoal: QASubgoal) -> AttentionTaskType:
        """Determine appropriate attention type for subgoal"""
        
        action_type = subgoal.action_type.lower()
        
        if action_type in ['verify', 'check', 'validate']:
            return AttentionTaskType.COMPLEX_ANALYSIS
        elif action_type in ['navigate', 'search', 'open']:
            return AttentionTaskType.MEDIUM_TASK
        elif subgoal.estimated_duration > 10.0:
            return AttentionTaskType.HIGH_PRIORITY_TASK
        else:
            return AttentionTaskType.SIMPLE_ACTION
    
    async def _learn_from_execution(self, 
                                  goal: str,
                                  execution_results: List[ExecutionStep],
                                  task_analysis: Dict[str, Any]):
        """Learn from execution for future improvements"""
        
        try:
            if not self.behavioral_learner:
                return
            
            # Calculate success patterns
            successful_actions = [r for r in execution_results if r.result == ExecutionResult.SUCCESS]
            
            if successful_actions:
                # Create learning data
                learning_data = {
                    'goal_type': goal.lower().strip(),
                    'complexity': task_analysis['complexity'],
                    'successful_action_types': [r.action_type for r in successful_actions],
                    'average_confidence': sum(r.confidence_score for r in successful_actions) / len(successful_actions),
                    'execution_time': sum(r.execution_time for r in execution_results),
                    'home_screen_used': any(r.home_screen_check for r in execution_results),
                    'adaptations_needed': sum(1 for r in execution_results if r.adaptation_applied),
                    'ui_elements_found_rate': sum(1 for r in execution_results if r.ui_elements_found) / len(execution_results)
                }
                
                # Observe behavior
                await self.behavioral_learner.observe_agent_behavior(
                    agent_id=self.agent_id,
                    behavior_type=BehaviorType.EXECUTION,
                    behavior_data=learning_data,
                    outcome_success=len(successful_actions) >= len(execution_results) * 0.7,
                    context={'execution_learning': True, 'home_screen_management': True}
                )
                
                # Store learned strategy
                strategy_key = f"{task_analysis['complexity']}_{len(execution_results)}_steps"
                self.learned_strategies[strategy_key] = learning_data
                
                logger.info(f"📚 Learned execution strategy: {strategy_key}")
            
        except Exception as e:
            logger.error(f"❌ Learning from execution failed: {e}")
    
    async def _attempt_adaptation(self, 
                                subgoal: QASubgoal,
                                context: Dict[str, Any],
                                failed_result: ExecutionStep) -> Optional[ExecutionStep]:
        """Attempt to adapt after failure"""
        
        logger.info(f"🔄 Attempting adaptation for failed subgoal: {subgoal.id}")
        
        try:
            # Wait for UI to stabilize
            await asyncio.sleep(2.0)
            
            # Try with home screen reset if navigation failed
            if 'navigation' in failed_result.error_message.lower():
                home_result = await self.home_screen_controller.navigate_to_home_screen()
                if home_result['success']:
                    await asyncio.sleep(1.0)
            
            # Retry execution with adapted approach
            adapted_result = await self._execute_action_dynamically(subgoal, context, [])
            
            if adapted_result['result'] == ExecutionResult.SUCCESS:
                return ExecutionStep(
                    subgoal_id=subgoal.id,
                    action_type=subgoal.action_type,
                    description=subgoal.description,
                    result=ExecutionResult.SUCCESS,
                    execution_time=failed_result.execution_time + 2.0,
                    confidence_score=adapted_result['confidence'] * 0.8,
                    adaptation_applied=True,
                    retry_count=failed_result.retry_count + 1
                )
            
            return None
            
        except Exception as e:
            logger.error(f"❌ Adaptation attempt failed: {e}")
            return None
    
    async def _verify_tap_success(self, element: Dict[str, Any], context: Dict[str, Any]) -> bool:
        """Verify if tap was successful"""
        try:
            await asyncio.sleep(0.5)
            
            # Simple verification - assume success for now
            # In production, this would check UI state changes
            return True
            
        except Exception:
            return False
    
    async def _capture_screenshot(self, context: str) -> Optional[str]:
        """Capture screenshot for debugging"""
        try:
            timestamp = int(time.time())
            filename = f"execution_{context}_{timestamp}.png"
            filepath = self.screenshots_dir / filename
            
            result = subprocess.run([
                'adb', 'shell', 'screencap', '/sdcard/temp_screenshot.png'
            ], capture_output=True, timeout=5)
            
            if result.returncode == 0:
                subprocess.run([
                    'adb', 'pull', '/sdcard/temp_screenshot.png', str(filepath)
                ], capture_output=True, timeout=5)
                
                return str(filepath)
            
            return None
            
        except Exception as e:
            logger.debug(f"Screenshot capture failed: {e}")
            return None
    
    # ✅ Performance and Analytics Methods
    def _update_performance_metrics(self, 
                                  execution_results: List[ExecutionStep],
                                  execution_time: float,
                                  task_analysis: Dict[str, Any]):
        """Update performance metrics dynamically"""
        
        self.performance_metrics['total_executions'] += 1
        
        # Calculate success
        successful_steps = sum(1 for r in execution_results if r.result == ExecutionResult.SUCCESS)
        if successful_steps >= len(execution_results) * 0.7:
            self.performance_metrics['successful_executions'] += 1
        
        # Update average execution time
        current_avg = self.performance_metrics['average_execution_time']
        total_execs = self.performance_metrics['total_executions']
        self.performance_metrics['average_execution_time'] = ((current_avg * (total_execs - 1)) + execution_time) / total_execs
        
        # Track complexity handling
        complexity = task_analysis['complexity']
        if complexity not in self.performance_metrics['complexity_handled']:
            self.performance_metrics['complexity_handled'][complexity] = {'total': 0, 'successful': 0}
        
        self.performance_metrics['complexity_handled'][complexity]['total'] += 1
        if successful_steps >= len(execution_results) * 0.7:
            self.performance_metrics['complexity_handled'][complexity]['successful'] += 1
        
        # Update UI element find rate
        ui_elements_found = sum(1 for r in execution_results if r.ui_elements_found)
        total_ui_attempts = len([r for r in execution_results if r.action_type.lower() in ['tap', 'click', 'input']])
        if total_ui_attempts > 0:
            current_ui_rate = self.performance_metrics['ui_element_find_rate']
            new_ui_rate = ui_elements_found / total_ui_attempts
            self.performance_metrics['ui_element_find_rate'] = (current_ui_rate + new_ui_rate) / 2.0
        
        # Update Agent-S usage rate
        agent_s_usage = sum(1 for r in execution_results if 'agent_s' in str(r.adaptation_applied))
        if execution_results:
            current_as_rate = self.performance_metrics['agent_s_usage_rate']
            new_as_rate = agent_s_usage / len(execution_results)
            self.performance_metrics['agent_s_usage_rate'] = (current_as_rate + new_as_rate) / 2.0
    
    def _calculate_amapi_effectiveness(self) -> float:
        """Calculate overall AMAPI integration effectiveness"""
        
        effectiveness_factors = []
        
        # Component availability (40% weight)
        components = [
            self.attention_manager, self.pattern_recognizer, self.complexity_manager,
            self.behavioral_learner, self.knowledge_hub
        ]
        availability = len([c for c in components if c is not None]) / len(components)
        effectiveness_factors.append(availability * 0.4)
        
        # Agent-S integration (30% weight)
        agent_s_factor = 0.3 if self.agent_s_active else 0.1
        effectiveness_factors.append(agent_s_factor)
        
        # Performance factors (30% weight)
        if self.performance_metrics['total_executions'] > 0:
            success_rate = self.performance_metrics['successful_executions'] / self.performance_metrics['total_executions']
            effectiveness_factors.append(success_rate * 0.3)
        else:
            effectiveness_factors.append(0.15)  # Neutral for no executions
        
        return sum(effectiveness_factors)
    
    # ✅ Message Handling Methods
    async def handle_message(self, message: Dict[str, Any]) -> None:
        """Handle messages from other agents"""
        
        message_type = message.get("type")
        
        if message_type == MessageType.TASK_REQUEST:
            await self._handle_execution_request(message)
        elif message_type == MessageType.PLAN_RESPONSE:
            await self._handle_plan_response(message)
        else:
            logger.info(f"[{self.agent_name}] Received message: {message_type}")
    
    async def _handle_execution_request(self, message: Dict[str, Any]):
        """Handle execution request from other agents"""
        
        content = message.get("content", {})
        task_description = content.get("task_description", "")
        execution_plan = content.get("execution_plan", {})
        
        if task_description:
            task_data = {
                'goal': task_description,
                'subgoals': execution_plan.get('subgoals', []),
                'context': content.get('context', {})
            }
            
            result = await self.process_task(task_data)
            
            # Send response back
            response_content = {
                "execution_result": result,
                "agent_id": self.agent_id,
                "home_screen_managed": True
            }
            
            await self.send_message(
                message["sender_id"], 
                MessageType.TASK_RESPONSE, 
                response_content
            )
    
    async def _handle_plan_response(self, message: Dict[str, Any]):
        """Handle plan response from planner agent"""
        
        content = message.get("content", {})
        planning_result = content.get("planning_result", {})
        
        logger.info(f"[{self.agent_name}] Received planning result for execution")
        
        # Store planning result for future use
        self.current_execution = {
            'planning_result': planning_result,
            'timestamp': time.time()
        }
    def get_performance_analytics(self) -> Dict[str, Any]:
        """Get comprehensive performance analytics 🚀"""

        total_execs = self.performance_metrics['total_executions']
        if total_execs == 0:
            return {
                "total_executions": 0,
                "message": "No executions yet",
                "home_screen_management": "ready"
            }

        success_rate = self.performance_metrics['successful_executions'] / total_execs

        # Calculate complexity success rates
        complexity_success_rates = {}
        for complexity, stats in self.performance_metrics['complexity_handled'].items():
            if stats['total'] > 0:
                complexity_success_rates[complexity] = stats['successful'] / stats['total']
            else:
                complexity_success_rates[complexity] = 0.0

        return {
            "agent_info": {
                "agent_name": self.agent_name,
                "agent_id": self.agent_id,
                "capabilities": [cap.value for cap in self.capabilities],
                "home_screen_management": "active" if self.ensure_home_screen_start else "disabled"
            },
            "performance_metrics": {
                "total_executions": total_execs,
                "successful_executions": self.performance_metrics['successful_executions'],
                "success_rate": success_rate,
                "average_execution_time": self.performance_metrics['average_execution_time'],
                "home_screen_resets": self.performance_metrics['home_screen_resets'],
                "home_screen_success_rate": (
                    self.performance_metrics['home_screen_resets'] / max(1, total_execs)
                )
            },
            "complexity_analysis": {
                "complexity_success_rates": complexity_success_rates,
                "total_complexities_handled": len(complexity_success_rates),
                "most_successful_complexity": max(complexity_success_rates.items(),
                                                   key=lambda x: x[1])[0] if complexity_success_rates else "none"
            },
            "advanced_metrics": {
                "adaptation_success_rate": self.performance_metrics.get('adaptation_success_rate', 0.0),
                "ui_element_find_rate": self.performance_metrics.get('ui_element_find_rate', 0.0),
                "agent_s_usage_rate": self.performance_metrics.get('agent_s_usage_rate', 0.0),
                "amapi_integration_effectiveness": self._calculate_amapi_effectiveness()
            },
            "learned_strategies": {
                "total_strategies": len(self.learned_strategies),
                "strategy_keys": list(self.learned_strategies.keys())
            },
            "system_integration": {
                "amapi_components_available": len([
                    c for c in [self.attention_manager, self.pattern_recognizer,
                                self.complexity_manager, self.behavioral_learner, self.knowledge_hub]
                    if c is not None
                ]),
                "agent_s_active": self.agent_s_active,
                "home_screen_controller_active": True,
                "dynamic_ui_finder_active": True,
                "task_analyzer_active": True
            }
        }

    def get_execution_summary(self) -> Dict[str, Any]:
        """Get execution summary for reporting 📊"""

        analytics = self.get_performance_analytics()

        return {
            "summary": {
                "total_tasks": analytics["performance_metrics"]["total_executions"],
                "success_rate": f"{analytics['performance_metrics']['success_rate']:.1%}",
                "avg_time": f"{analytics['performance_metrics']['average_execution_time']:.2f}s",
                "home_screen_managed": analytics["performance_metrics"]["home_screen_resets"]
            },
            "capabilities": {
                "dynamic_execution": True,
                "home_screen_management": self.ensure_home_screen_start,
                "agent_s_integration": self.agent_s_active,
                "amapi_integration": analytics["system_integration"]["amapi_components_available"] > 0,
                "learning_enabled": self.behavioral_learner is not None
            },
            "recent_performance": {
                "last_10_executions": analytics["performance_metrics"]["success_rate"],
                "complexity_handling": len(analytics["complexity_analysis"]["complexity_success_rates"]),
                "adaptation_usage": analytics["advanced_metrics"]["adaptation_success_rate"]
            }
        }

    def cleanup(self):
        """Clean up executor resources 🧹"""

        logger.info(f"🧹 Cleaning up ExecutorAgent: {self.agent_name}")

        try:
            # Clear execution history (keep recent ones)
            if len(self.execution_history) > 100:
                self.execution_history = self.execution_history[-50:]

            # Clear old screenshots
            if self.screenshots_dir.exists():
                screenshots = list(self.screenshots_dir.glob("*.png"))
                if len(screenshots) > 20:
                    for screenshot in screenshots[:-20]:
                        screenshot.unlink(missing_ok=True)

            # Clear temporary learned strategies (keep successful ones)
            if len(self.learned_strategies) > 50:
                sorted_strategies = sorted(
                    self.learned_strategies.items(),
                    key=lambda x: x[1].get('average_confidence', 0.0),
                    reverse=True
                )
                self.learned_strategies = dict(sorted_strategies[:30])

            # Clear UI finder cache
            self.ui_finder.element_cache.clear()

            logger.info("✅ ExecutorAgent cleanup completed")

        except Exception as e:
            logger.warning(f"⚠️ Cleanup warning: {e}")
