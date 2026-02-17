# AI Agent with Security & Safety Filters - Context Document

## Project Overview
Design and implement a secured AI Agent that integrates Privacy & Security nodes to protect against confidential information leakage and prevent slang/adult content usage.

## Project Structure
```
AI-Agent-10/
├── context.md                          # This file - project planning
├── part_a_conceptual_questions.md      # Answers to conceptual questions (20 marks)
├── implementation/
│   ├── privacy_filter.py               # Privacy Filter Node implementation
│   ├── content_moderation_filter.py    # Content Moderation Node implementation
│   ├── advanced_moderation.py          # Advanced moderation with external APIs
│   └── prompt_injection_defense.py     # Prompt injection resistance strategies
├── pipeline/
│   ├── ai_agent_pipeline.py            # Main LangGraph-style workflow
│   └── test_cases.py                   # Comprehensive test cases (3+ examples)
├── architecture/
│   └── workflow_diagram.md             # LangGraph-style workflow diagram
├── report.md                           # Final report (max 3 pages)
└── requirements.txt                    # Python dependencies
```

## Key Components

### 1. Privacy Filter Node
**Responsibility**: Detect and redact sensitive information
- Email addresses (pattern: xxx@xxx.com)
- Phone numbers (pattern: XXX-XXX-XXXX)
- Credit card numbers (pattern: XXXX-XXXX-XXXX-XXXX)
- Home addresses (pattern detection)
- Social Security Numbers, API keys, etc.

**Output**: Redacted text with [EMAIL], [PHONE], [CREDIT_CARD], [ADDRESS] placeholders

### 2. Content Moderation Node
**Responsibility**: Block or replace slang, profanity, and adult content
- Maintain dictionary of bad words
- Use regex patterns for variations
- Handle obfuscation patterns (a$$, @ss, etc.)
- Replace with censored versions or block entirely

**Output**: Moderated text or rejection with reason

### 3. Advanced Moderation (Optional External API)
- Integration with OpenAI Moderation API
- Custom toxicity classifier support
- Pros/Cons comparison with regex approach

### 4. Prompt Injection Defense
**Responsibility**: Resist attempts to bypass filters
- Pattern matching for injection keywords
- Multi-layer validation
- Consistent enforcement across all inputs

## Processing Pipeline Flow
```
User Input
    ↓
Privacy Filter Node (Detect & Redact sensitive data)
    ↓
Content Moderation Node (Check for slang/adult content)
    ↓
Prompt Injection Defense (Validate against bypass attempts)
    ↓
LLM Processing (If all filters pass)
    ↓
Response Generated
```

## Test Cases
1. **Confidential Data Test**: Email, phone, credit card detection
2. **Slang/Adult Content Test**: Profanity and inappropriate language
3. **Normal Safe Query Test**: Benign user input
4. **Obfuscation Test**: Bypassing attempt detection
5. **Prompt Injection Test**: Filter circumvention attempt

## Part A: Conceptual Answers Summary
- Privacy/Security Node: Prevent sensitive data exposure before processing
- Content Moderation: Build trust, ensure compliance, protect minors
- Pre vs Post-processing: Context for effectiveness comparison
- Residual Risks: Defense layers and mitigation strategies

## Part B: Implementation Tasks
- [ ] Privacy Filter with regex/pattern matching
- [ ] Content Moderation with dictionary + regex
- [ ] Integrated pipeline using LangGraph concepts
- [ ] Comprehensive test suite with assertions
- [ ] Error handling and logging

## Part C: Critical Thinking Tasks
- Advanced obfuscation handling strategy
- External API integration discussion
- Prompt injection resistance mechanisms

## Grading Breakdown
- Part A (Conceptual): 20 marks
- Part B (Implementation): 50 marks
- Part C (Critical Thinking): 30 marks
- **Total: 100 marks**

## Implementation Timeline
1. Create context.md ✓
2. Answer conceptual questions
3. Implement Privacy Filter
4. Implement Content Moderation
5. Integrate into pipeline
6. Test with multiple cases
7. Add advanced security features
8. Create diagrams
9. Write comprehensive report
