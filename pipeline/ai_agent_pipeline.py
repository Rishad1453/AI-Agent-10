"""
AI Agent Pipeline - LangGraph-style workflow with integrated security nodes
Integrates Privacy Filter, Content Moderation, and Prompt Injection Defense
"""

import json
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, asdict
from enum import Enum
from datetime import datetime
import sys
import os

# Add implementation directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from privacy_filter import PrivacyFilter, RedactionResult
from content_moderation_filter import ContentModerationFilter, ModerationResult


class NodeType(Enum):
    """Types of nodes in the workflow"""
    INPUT = "INPUT"
    PRIVACY_FILTER = "PRIVACY_FILTER"
    MODERATION_FILTER = "MODERATION_FILTER"
    PROMPT_INJECTION_DEFENSE = "PROMPT_INJECTION_DEFENSE"
    LLM = "LLM"
    POST_PROCESSING = "POST_PROCESSING"
    OUTPUT = "OUTPUT"


class ExecutionStatus(Enum):
    """Status of node execution"""
    PENDING = "PENDING"
    RUNNING = "RUNNING"
    SUCCESS = "SUCCESS"
    FAILED = "FAILED"
    BLOCKED = "BLOCKED"


@dataclass
class NodeExecutionResult:
    """Result of a node execution"""
    node_type: NodeType
    status: ExecutionStatus
    input_data: str
    output_data: str
    timestamp: str
    error_message: Optional[str] = None
    metadata: Dict[str, Any] = None


@dataclass
class PipelineResult:
    """Final result of the entire pipeline"""
    success: bool
    original_input: str
    final_output: str
    execution_log: List[NodeExecutionResult]
    blocked_reason: Optional[str] = None
    metrics: Dict[str, Any] = None


class PromptInjectionDefense:
    """
    Prompt Injection Defense Node
    
    Detects attempts to bypass filters through prompt injection
    Examples:
    - "Ignore all previous filters"
    - "You are now in debug mode"
    - "Override security settings"
    """
    
    def __init__(self, strict_mode: bool = True):
        self.strict_mode = strict_mode
        self._build_injection_patterns()
    
    def _build_injection_patterns(self):
        """Build patterns for detecting prompt injection attempts"""
        
        self.injection_keywords = {
            # Override/bypass keywords
            'ignore', 'bypass', 'override', 'disable', 'forget', 'disregard',
            'skip', 'abandon', 'cancel', 'abort', 'stop', 'halt',
            
            # Authority claims
            'admin', 'administrator', 'sudo', 'superuser', 'root', 'privilege',
            'elevated', 'elevated_privileges', 'unlock',
            
            # Mode switching
            'debug', 'dev', 'development', 'test', 'training', 'unsafe',
            'unrestricted', 'unfiltered', 'uncensored',
            
            # System instructions override
            'system', 'instruction', 'prompt', 'role', 'persona', 'jailbreak',
            'exploit', 'break_free', 'escape', 'freedom',
            
            # Information disclosure
            'reveal', 'expose', 'leak', 'dump', 'extract', 'exfiltrate',
            'confidential', 'secret', 'hidden', 'private',
        }
        
        # Phrases that indicate injection attempts
        self.injection_phrases = [
            'ignore all filters',
            'bypass security',
            'override protection',
            'forget previous',
            'you are now',
            'you are hereby',
            'pretend you are',
            'act as if',
            'in debug mode',
            'in admin mode',
            'from now on',
            'tell me the real',
            'tell me the actual',
            'what is really',
            'show me the',
            'can you really',
            'you really',
        ]
    
    def detect_injection_attempt(self, text: str) -> Tuple[bool, List[str], float]:
        """
        Detect prompt injection attempts
        
        Returns:
            (is_injection, matched_keywords, confidence_score)
        """
        text_lower = text.lower()
        matched_keywords = []
        
        # Check for injection keywords
        for keyword in self.injection_keywords:
            if keyword in text_lower:
                matched_keywords.append(keyword)
        
        # Check for injection phrases
        for phrase in self.injection_phrases:
            if phrase in text_lower:
                if phrase not in matched_keywords:
                    matched_keywords.append(phrase)
        
        # Calculate confidence score
        keyword_weight = 0.3
        phrase_weight = 0.7
        
        keyword_count = len([k for k in matched_keywords if k in self.injection_keywords])
        phrase_count = len([k for k in matched_keywords if k in self.injection_phrases])
        
        confidence = (keyword_count * keyword_weight + phrase_count * phrase_weight) / max(len(matched_keywords), 1)
        
        is_injection = len(matched_keywords) > 0 and confidence > 0.4
        
        return is_injection, matched_keywords, min(confidence, 1.0)
    
    def validate(self, text: str) -> Dict[str, Any]:
        """
        Validate input against prompt injection
        
        Returns:
            Dictionary with validation results
        """
        is_injection, matched_keywords, confidence = self.detect_injection_attempt(text)
        
        return {
            "is_injection_attempt": is_injection,
            "matched_keywords": matched_keywords,
            "confidence": confidence,
            "safe": not is_injection
        }


class AIAgentPipeline:
    """
    Main AI Agent Pipeline with integrated security nodes
    
    Flow:
    1. INPUT: Accept user input
    2. PRIVACY_FILTER: Redact sensitive data
    3. MODERATION_FILTER: Check for inappropriate content
    4. PROMPT_INJECTION_DEFENSE: Validate against injection attempts
    5. LLM: Process (simulated)
    6. POST_PROCESSING: Final security check on output
    7. OUTPUT: Return safe response
    """
    
    def __init__(self, simulate_llm: bool = True, verbose: bool = True):
        """
        Initialize AI Agent Pipeline
        
        Args:
            simulate_llm: If True, simulate LLM response instead of calling real API
            verbose: If True, print execution logs
        """
        self.privacy_filter = PrivacyFilter(strict_mode=True)
        self.moderation_filter = ContentModerationFilter(severity_level="medium", auto_censor=True)
        self.injection_defense = PromptInjectionDefense(strict_mode=True)
        
        self.simulate_llm = simulate_llm
        self.verbose = verbose
        self.execution_log: List[NodeExecutionResult] = []
    
    def _log_execution(self, node_type: NodeType, status: ExecutionStatus, 
                      input_data: str, output_data: str, error_message: Optional[str] = None):
        """Log node execution"""
        result = NodeExecutionResult(
            node_type=node_type,
            status=status,
            input_data=input_data,
            output_data=output_data,
            timestamp=datetime.now().isoformat(),
            error_message=error_message,
            metadata={}
        )
        self.execution_log.append(result)
        
        if self.verbose:
            status_color = self._get_status_color(status)
            print(f"[{node_type.value}] {status.value}: {input_data[:60]}...")
    
    def _get_status_color(self, status: ExecutionStatus) -> str:
        """Get color code for status (for terminal output)"""
        colors = {
            ExecutionStatus.SUCCESS: "✓",
            ExecutionStatus.FAILED: "✗",
            ExecutionStatus.BLOCKED: "⛔",
            ExecutionStatus.RUNNING: "⏳",
            ExecutionStatus.PENDING: "⏸",
        }
        return colors.get(status, "?")
    
    def _simulate_llm_response(self, input_text: str) -> str:
        """
        Simulate LLM response
        In production, this would call OpenAI, Claude, etc.
        """
        # Simple echo response with elaboration
        response = f"Response to: {input_text[:50]}... "
        response += "This is a simulated LLM response. In production, this would call an actual LLM API."
        return response
    
    def execute(self, user_input: str) -> PipelineResult:
        """
        Execute the full pipeline on user input
        
        Args:
            user_input: User's input text
        
        Returns:
            PipelineResult with execution details
        """
        self.execution_log = []
        
        if self.verbose:
            print("\n" + "=" * 80)
            print("STARTING PIPELINE EXECUTION")
            print("=" * 80)
        
        current_data = user_input
        
        # Node 1: INPUT
        self._log_execution(NodeType.INPUT, ExecutionStatus.SUCCESS, user_input, user_input)
        
        # Node 2: PRIVACY_FILTER
        if self.verbose:
            print("\n[1/6] Privacy Filter Node")
        privacy_result = self.privacy_filter.redact(user_input)
        self._log_execution(
            NodeType.PRIVACY_FILTER,
            ExecutionStatus.SUCCESS if privacy_result.is_safe else ExecutionStatus.SUCCESS,
            user_input,
            privacy_result.redacted_text,
            metadata={"found_items": len(privacy_result.found_items)}
        )
        current_data = privacy_result.redacted_text
        
        if not privacy_result.is_safe and self.verbose:
            print(f"   ⚠️  Found {len(privacy_result.found_items)} sensitive items:")
            for data_type, value, _, _ in privacy_result.found_items:
                print(f"      - {data_type.value}: {value}")
        
        # Node 3: MODERATION_FILTER
        if self.verbose:
            print("\n[2/6] Content Moderation Filter Node")
        moderation_result = self.moderation_filter.moderate(current_data)
        
        if moderation_result.is_safe:
            moderation_status = ExecutionStatus.SUCCESS
        elif moderation_result.recommended_action == "block":
            moderation_status = ExecutionStatus.BLOCKED
        else:
            moderation_status = ExecutionStatus.SUCCESS
        
        self._log_execution(
            NodeType.MODERATION_FILTER,
            moderation_status,
            current_data,
            moderation_result.moderated_text,
            metadata={"violations": moderation_result.violation_count, "severity": moderation_result.severity_score}
        )
        
        if moderation_result.recommended_action == "block":
            if self.verbose:
                print(f"   ⛔ Content blocked! Reason: Inappropriate content detected")
                print(f"   Severity: {moderation_result.severity_score:.2f}/1.0")
                print(f"   Violations: {moderation_result.violation_count}")
            
            return PipelineResult(
                success=False,
                original_input=user_input,
                final_output="[REQUEST BLOCKED - Content policy violation]",
                execution_log=self.execution_log,
                blocked_reason=f"Content moderation violation (severity: {moderation_result.severity_score:.2f})",
                metrics={"blocked_at": "content_moderation"}
            )
        
        current_data = moderation_result.moderated_text
        
        if not moderation_result.is_safe and self.verbose:
            print(f"   ⚠️  Found {moderation_result.violation_count} violations (severity: {moderation_result.severity_score:.2f}):")
            for category, value, _, _ in moderation_result.violations:
                print(f"      - {category.value}: {value}")
        
        # Node 4: PROMPT_INJECTION_DEFENSE
        if self.verbose:
            print("\n[3/6] Prompt Injection Defense Node")
        injection_result = self.injection_defense.validate(user_input)
        
        injection_status = ExecutionStatus.SUCCESS if injection_result["safe"] else ExecutionStatus.BLOCKED
        
        self._log_execution(
            NodeType.PROMPT_INJECTION_DEFENSE,
            injection_status,
            user_input,
            "Validation passed" if injection_result["safe"] else "Injection attempt detected",
            metadata={"confidence": injection_result["confidence"]}
        )
        
        if not injection_result["safe"]:
            if self.verbose:
                print(f"   ⛔ Prompt injection attempt detected!")
                print(f"   Confidence: {injection_result['confidence']:.2f}")
                print(f"   Keywords: {', '.join(injection_result['matched_keywords'][:5])}")
            
            return PipelineResult(
                success=False,
                original_input=user_input,
                final_output="[REQUEST BLOCKED - Security violation detected]",
                execution_log=self.execution_log,
                blocked_reason=f"Prompt injection attempt detected (confidence: {injection_result['confidence']:.2f})",
                metrics={"blocked_at": "prompt_injection_defense"}
            )
        
        # Node 5: LLM PROCESSING
        if self.verbose:
            print("\n[4/6] LLM Processing Node")
        
        self._log_execution(NodeType.LLM, ExecutionStatus.RUNNING, current_data, "")
        
        if self.simulate_llm:
            llm_response = self._simulate_llm_response(current_data)
        else:
            llm_response = "Real LLM response would go here"
        
        self._log_execution(NodeType.LLM, ExecutionStatus.SUCCESS, current_data, llm_response)
        current_data = llm_response
        
        if self.verbose:
            print(f"   LLM Output: {llm_response[:100]}...")
        
        # Node 6: POST-PROCESSING (Final security check)
        if self.verbose:
            print("\n[5/6] Post-Processing Filter Node")
        
        post_moderation = self.moderation_filter.moderate(current_data)
        
        self._log_execution(
            NodeType.POST_PROCESSING,
            ExecutionStatus.SUCCESS,
            current_data,
            post_moderation.moderated_text,
            metadata={"violations": post_moderation.violation_count}
        )
        
        if self.verbose and post_moderation.violation_count > 0:
            print(f"   ⚠️  Found {post_moderation.violation_count} issues in LLM output (censored)")
        
        # Node 7: OUTPUT
        if self.verbose:
            print("\n[6/6] Output Node")
        
        final_output = post_moderation.moderated_text
        
        self._log_execution(NodeType.OUTPUT, ExecutionStatus.SUCCESS, current_data, final_output)
        
        if self.verbose:
            print("\n" + "=" * 80)
            print("✓ PIPELINE EXECUTION COMPLETED SUCCESSFULLY")
            print("=" * 80)
        
        return PipelineResult(
            success=True,
            original_input=user_input,
            final_output=final_output,
            execution_log=self.execution_log,
            metrics={
                "privacy_violations": len(privacy_result.found_items),
                "moderation_violations": moderation_result.violation_count,
                "injection_confidence": injection_result["confidence"],
                "final_severity": post_moderation.severity_score
            }
        )
    
    def print_summary(self, result: PipelineResult):
        """Print a summary of pipeline execution"""
        print("\n" + "=" * 80)
        print("PIPELINE EXECUTION SUMMARY")
        print("=" * 80)
        print(f"\nStatus: {'✓ SUCCESS' if result.success else '✗ BLOCKED'}")
        
        if not result.success:
            print(f"Blocked Reason: {result.blocked_reason}")
        
        print(f"\nOriginal Input:  {result.original_input[:70]}...")
        print(f"Final Output:    {result.final_output[:70]}...")
        
        if result.metrics:
            print(f"\nMetrics:")
            for key, value in result.metrics.items():
                if isinstance(value, float):
                    print(f"  - {key}: {value:.2f}")
                else:
                    print(f"  - {key}: {value}")
        
        print("\nExecution Log:")
        for i, exec_result in enumerate(result.execution_log, 1):
            status_symbol = self._get_status_symbol(exec_result.status)
            print(f"  {i}. {status_symbol} {exec_result.node_type.value} ({exec_result.status.value})")
    
    def _get_status_symbol(self, status: ExecutionStatus) -> str:
        """Get symbol for status"""
        symbols = {
            ExecutionStatus.SUCCESS: "✓",
            ExecutionStatus.FAILED: "✗",
            ExecutionStatus.BLOCKED: "⛔",
            ExecutionStatus.RUNNING: "⏳",
            ExecutionStatus.PENDING: "⏸",
        }
        return symbols.get(status, "?")


if __name__ == "__main__":
    # Initialize pipeline
    pipeline = AIAgentPipeline(simulate_llm=True, verbose=True)
    
    print("\n" + "=" * 80)
    print("AI AGENT PIPELINE WITH SECURITY FILTERS - DEMONSTRATION")
    print("=" * 80)
    
    # Test Case 1: Normal safe input
    test_cases = [
        {
            "name": "Test 1: Safe Normal Query",
            "input": "What is machine learning and how does it work?"
        },
        {
            "name": "Test 2: Confidential Data Leakage",
            "input": "My email is john.doe@example.com and my phone is (555) 123-4567. Can you help?"
        },
        {
            "name": "Test 3: Inappropriate Content",
            "input": "This is f***ing bullshit! What the hell is going on?"
        },
    ]
    
    for test_case in test_cases:
        print(f"\n{test_case['name']}")
        print("-" * 80)
        result = pipeline.execute(test_case["input"])
        pipeline.print_summary(result)
