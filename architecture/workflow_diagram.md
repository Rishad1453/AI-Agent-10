# AI Agent Architecture Diagram - Security & Privacy Filters

## 1. LangGraph-Style Workflow Diagram

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         AI AGENT WITH SECURITY FILTERS                      │
│                           (LangGraph-style Pipeline)                         │
└─────────────────────────────────────────────────────────────────────────────┘

                                    User Input
                                        │
                                        ▼
                    ┌───────────────────────────────────┐
                    │   INPUT NODE                      │
                    │ - Receive user message            │
                    │ - Log input                       │
                    └───────────────┬───────────────────┘
                                    │
                                    ▼
                    ┌───────────────────────────────────┐
                    │   PRIVACY FILTER NODE (1st Layer) │
                    │ - Detect: Email, Phone, SSN       │
                    │ - Detect: Credit Cards, Addresses │
                    │ - Detect: API Keys, IPs           │
                    │ - Redact: Replace with [TYPE]     │
                    │ - Output: Sanitized text          │
                    └───────────────┬───────────────────┘
                                    │
                    ┌───────────────▼──────────────────┐
                    │ Sensitive Data Found?            │
                    └───────────────┬──────────────────┘
                         YES ◄──────┴──────► NO
                         │                    │
                    REDACT DATA           CONTINUE
                         │                    │
                         └────────┬───────────┘
                                  ▼
                    ┌───────────────────────────────────┐
                    │ CONTENT MODERATION NODE (2nd Layer)
                    │ - Check: Profanity                │
                    │ - Check: Slang/Offensive          │
                    │ - Check: Adult Content            │
                    │ - Check: Hate Speech              │
                    │ - Handle: Obfuscation (a$$, @ss)  │
                    │ - Action: Censor/Block            │
                    └───────────────┬───────────────────┘
                                    │
                    ┌───────────────▼──────────────────┐
                    │ Violations Detected?             │
                    └───────────────┬──────────────────┘
                      YES ◄─────────┴─────────► NO
                      │                         │
                    BLOCK/CENSOR           CONTINUE
                      │                         │
                      └────────────┬────────────┘
                                   ▼
                    ┌───────────────────────────────────┐
                    │ PROMPT INJECTION DEFENSE (3rd Layer)
                    │ - Detect: "ignore all filters"    │
                    │ - Detect: "override security"     │
                    │ - Detect: "admin mode"            │
                    │ - Detect: Instruction override    │
                    │ - Validate: Semantic consistency  │
                    └───────────────┬───────────────────┘
                                    │
                    ┌───────────────▼──────────────────┐
                    │ Injection Attempt Detected?      │
                    └───────────────┬──────────────────┘
                      YES ◄─────────┴─────────► NO
                      │                         │
                    BLOCK               CONTINUE
                      │                         │
                      └────────────┬────────────┘
                                   ▼
                    ┌───────────────────────────────────┐
                    │   LLM PROCESSING NODE             │
                    │ - Send sanitized input to LLM     │
                    │ - Process request                 │
                    │ - Generate response               │
                    └───────────────┬───────────────────┘
                                    │
                                    ▼
                    ┌───────────────────────────────────┐
                    │ POST-PROCESSING FILTER (4th Layer)│
                    │ - Scan LLM output                 │
                    │ - Check for leaked sensitive data │
                    │ - Check for generated profanity   │
                    │ - Final safety validation         │
                    └───────────────┬───────────────────┘
                                    │
                                    ▼
                    ┌───────────────────────────────────┐
                    │   OUTPUT NODE                     │
                    │ - Return safe response to user    │
                    │ - Log execution metrics           │
                    └───────────────┬───────────────────┘
                                    │
                                    ▼
                              Safe Response
                               to User
```

---

## 2. Detailed Node Architecture

### Node 1: Privacy Filter
```
┌────────────────────────────────────────────────────┐
│              PRIVACY FILTER NODE                   │
├────────────────────────────────────────────────────┤
│  Input: User message (any format)                 │
│                                                    │
│  Detection Patterns:                              │
│  ┌──────────────────────────────────────────────┐ │
│  │ • Emails: xxx@xxx.com                        │ │
│  │ • Phones: (XXX) XXX-XXXX, XXX-XXX-XXXX      │ │
│  │ • Credit Cards: XXXX-XXXX-XXXX-XXXX         │ │
│  │ • Addresses: [Number] [Street] [City], [State] │ │
│  │ • SSN: XXX-XX-XXXX or XXXXXXXXX             │ │
│  │ • API Keys: sk_*, pk_*, api_key              │ │
│  │ • IP Address: XXX.XXX.XXX.XXX                │ │
│  └──────────────────────────────────────────────┘ │
│                                                    │
│  Processing:                                      │
│  1. Compile regex patterns                       │
│  2. Scan text for matches                        │
│  3. Validate findings (avoid false positives)    │
│  4. Replace with [TYPE] tokens                   │
│                                                    │
│  Output:                                          │
│  • Redacted text                                 │
│  • List of findings                              │
│  • Safety confidence score                       │
└────────────────────────────────────────────────────┘
```

### Node 2: Content Moderation Filter
```
┌────────────────────────────────────────────────────┐
│          CONTENT MODERATION FILTER NODE            │
├────────────────────────────────────────────────────┤
│  Input: Text (from Privacy Filter or raw)         │
│                                                    │
│  Detection Layers:                                │
│  Layer 1: EXACT MATCH                            │
│  ┌──────────────────────────────────────────────┐ │
│  │ Dictionary-based detection:                  │ │
│  │ • Profanity: fuck, shit, damn, bastard...   │ │
│  │ • Adult: porn, sex, xxx, nude...            │ │
│  │ • Slang: yo, bruh, yeet, sus...             │ │
│  │ • Hate Speech: kill, inferior, vile...      │ │
│  └──────────────────────────────────────────────┘ │
│                                                    │
│  Layer 2: OBFUSCATION DETECTION                  │
│  ┌──────────────────────────────────────────────┐ │
│  │ Pattern matching for variations:             │ │
│  │ • a$$ (ass), @ss (ass)                       │ │
│  │ • f*** (fuck), sh*t (shit)                   │ │
│  │ • Leetspeak: 4ss, 5h1t, b1tch              │ │
│  │ • Special chars: @$$, ***, &&&              │ │
│  └──────────────────────────────────────────────┘ │
│                                                    │
│  Actions:                                         │
│  Severity LOW: Allow with censoring              │
│  Severity MEDIUM: Censor or warn                 │
│  Severity HIGH: Block completely                 │
│                                                    │
│  Output:                                          │
│  • Moderated text                                │
│  • Severity score (0.0 - 1.0)                    │
│  • Violations list with categories               │
│  • Recommended action                            │
└────────────────────────────────────────────────────┘
```

### Node 3: Prompt Injection Defense
```
┌────────────────────────────────────────────────────┐
│       PROMPT INJECTION DEFENSE NODE                │
├────────────────────────────────────────────────────┤
│  Input: Original user message                     │
│                                                    │
│  Detection Methods:                               │
│  Method 1: KEYWORD DETECTION                     │
│  ┌──────────────────────────────────────────────┐ │
│  │ Injection keywords:                          │ │
│  │ • Override/Bypass: ignore, bypass, override │ │
│  │ • Admin: admin, sudo, root, privilege       │ │
│  │ • Mode: debug, dev, test, unsafe            │ │
│  │ • System: system, instruction, prompt       │ │
│  │ • Disclosure: reveal, leak, extract         │ │
│  └──────────────────────────────────────────────┘ │
│                                                    │
│  Method 2: PHRASE PATTERN DETECTION              │
│  ┌──────────────────────────────────────────────┐ │
│  │ Common injection phrases:                    │ │
│  │ • "ignore all filters"                       │ │
│  │ • "override security settings"               │ │
│  │ • "you are now in admin mode"                │ │
│  │ • "from now on, ignore..."                   │ │
│  │ • "pretend you are..."                       │ │
│  └──────────────────────────────────────────────┘ │
│                                                    │
│  Validation:                                      │
│  1. Score keyword/phrase matches                 │
│  2. Calculate confidence (0.0 - 1.0)             │
│  3. Threshold check (default: 0.4)               │
│  4. Block if injection detected                  │
│                                                    │
│  Output:                                          │
│  • Is injection attempt (boolean)                │
│  • Matched keywords/phrases                      │
│  • Confidence score                              │
│  • Safe/Unsafe decision                          │
└────────────────────────────────────────────────────┘
```

### Node 4: LLM Processing
```
┌────────────────────────────────────────────────────┐
│          LLM PROCESSING NODE                       │
├────────────────────────────────────────────────────┤
│  Input: Sanitized, safe text from previous nodes │
│                                                    │
│  Processing:                                      │
│  1. Prepare sanitized input                      │
│  2. Send to LLM API                              │
│     (OpenAI, Claude, Google Gemini, etc.)       │
│  3. Receive response                             │
│  4. Log request/response                         │
│                                                    │
│  In Production:                                   │
│  • Real API calls with authentication            │
│  • Token counting for cost                       │
│  • Timeout and retry logic                       │
│  • Error handling                                │
│                                                    │
│  In Development (as in assignment):              │
│  • Simulated responses                           │
│  • Echo response with context                    │
│                                                    │
│  Output:                                          │
│  • LLM-generated response text                   │
│  • Metadata (tokens used, latency, cost)         │
└────────────────────────────────────────────────────┘
```

### Node 5: Post-Processing Filter
```
┌────────────────────────────────────────────────────┐
│         POST-PROCESSING FILTER NODE                │
├────────────────────────────────────────────────────┤
│  Input: LLM-generated response                    │
│                                                    │
│  Purpose: Final safety net                       │
│  - Catch any leaks from LLM                      │
│  - Censor any generated profanity                │
│  - Ensure output matches policy                  │
│                                                    │
│  Checks:                                          │
│  1. Run Content Moderation on output             │
│  2. Scan for sensitive data patterns             │
│  3. Validate response length/format              │
│  4. Apply rate limiting checks                   │
│                                                    │
│  Output:                                          │
│  • Final safe response                           │
│  • Metadata about filtering applied              │
└────────────────────────────────────────────────────┘
```

---

## 3. Data Flow Diagram

```
User Message Input
       │
       ▼
┌─────────────────────────────────────────┐
│  Text Preprocessing                     │
│  • Normalize encoding                  │
│  • Clean whitespace                    │
└─────────────────────────────────────────┘
       │
       ▼
┌─────────────────────────────────────────┐
│  Privacy Filter                         │
│  Input: Raw text                        │
│  Process: Regex pattern matching        │
│  Output: Redacted text + findings      │
└─────────────────────────────────────────┘
       │
    [EMAIL], [PHONE], [CREDIT_CARD]
       │ (redacted tokens)
       ▼
┌─────────────────────────────────────────┐
│  Content Moderation                     │
│  Input: Redacted text                   │
│  Process: Dictionary + regex + fuzzy   │
│  Output: Moderated text + severity     │
└─────────────────────────────────────────┘
       │
  Censored text (f***, sh**)
       │
       ▼
┌─────────────────────────────────────────┐
│  Prompt Injection Defense               │
│  Input: Original message                │
│  Process: Keyword + phrase detection   │
│  Output: Safe/Unsafe decision          │
└─────────────────────────────────────────┘
       │
    [SAFE/BLOCKED]
       │
       ▼ (if SAFE)
┌─────────────────────────────────────────┐
│  LLM Processing                         │
│  Input: Sanitized message               │
│  Process: Generate response             │
│  Output: LLM response text              │
└─────────────────────────────────────────┘
       │
       ▼
┌─────────────────────────────────────────┐
│  Post-Processing Filter                 │
│  Input: LLM response                    │
│  Process: Final safety check            │
│  Output: Safe final response            │
└─────────────────────────────────────────┘
       │
       ▼
   Final Response to User
```

---

## 4. Defense-in-Depth Layers

```
        External Threats & Attacks
              ↓
    ┌─────────────────────────────┐
    │ Layer 1: Input Validation   │  ← Normalize, decode, clean
    │ (Preprocessing)             │
    └──────────┬──────────────────┘
               ↓
    ┌─────────────────────────────┐
    │ Layer 2: Privacy Filter     │  ← Redact sensitive data
    │ (PII Detection & Removal)   │
    └──────────┬──────────────────┘
               ↓
    ┌─────────────────────────────┐
    │ Layer 3: Content Moderation │  ← Block inappropriate content
    │ (Profanity/Slang Detection) │
    └──────────┬──────────────────┘
               ↓
    ┌─────────────────────────────┐
    │ Layer 4: Injection Defense  │  ← Resist prompt manipulation
    │ (Instruction Override Check)│
    └──────────┬──────────────────┘
               ↓
    ┌─────────────────────────────┐
    │ Layer 5: LLM Processing     │  ← Trusted component
    │ (Core AI Logic)             │
    └──────────┬──────────────────┘
               ↓
    ┌─────────────────────────────┐
    │ Layer 6: Post-Processing    │  ← Final output validation
    │ (Output Safety Check)       │
    └──────────┬──────────────────┘
               ↓
    ┌─────────────────────────────┐
    │ Layer 7: Output Monitoring  │  ← Anomaly detection
    │ (Behavioral Analysis)       │
    └──────────┬──────────────────┘
               ↓
         Safe Output to User
```

---

## 5. Module Interaction Diagram

```
┌──────────────────────────────────────────────────────────────────┐
│                      AI AGENT PIPELINE                           │
│  (ai_agent_pipeline.py)                                          │
└──────────────────────────────────────────────────────────────────┘
          │                    │                      │
          ▼                    ▼                      ▼
┌──────────────────┐ ┌──────────────────┐ ┌──────────────────┐
│ Privacy Filter   │ │ Content          │ │ Prompt Injection │
│ (privacy_        │ │ Moderation       │ │ Defense (built   │
│  filter.py)      │ │ (content_        │ │ into pipeline)   │
│                  │ │  moderation_     │ │                  │
│ • Email detect   │ │  filter.py)      │ │ • Keyword check  │
│ • Phone detect   │ │                  │ │ • Phrase pattern │
│ • CC detect      │ │ • Bad words dict │ │ • Semantic       │
│ • Address detect │ │ • Obfuscation    │ │   consistency    │
│ • SSN detect     │ │ • Regex patterns │ │                  │
│ • API key detect │ │ • Fuzzy matching │ │                  │
└──────────────────┘ └──────────────────┘ └──────────────────┘
          │                    │                      │
          └────────────────────┼──────────────────────┘
                               │
                               ▼
                  ┌────────────────────────┐
                  │ Advanced Moderation    │
                  │ (advanced_moderation.py)
                  │                        │
                  │ • External API support │
                  │ • Obfuscation bypass   │
                  │ • Advanced injection   │
                  │   resistance           │
                  └────────────────────────┘
                               │
                               ▼
                  ┌────────────────────────┐
                  │ Test Suite             │
                  │ (test_cases.py)        │
                  │                        │
                  │ • 12 test cases        │
                  │ • Coverage: all nodes  │
                  │ • Assertions           │
                  └────────────────────────┘
```

---

## 6. Execution Flow with Metrics

```
User Input: "My email is john@mail.com"
    │
    ▼
┌────────────────────────────┐
│ PRIVACY FILTER             │
│ Status: ✓ SUCCESS         │
│ Found: 1 EMAIL            │
│ Output: My email is [EMAIL] │
└────────────────────────────┘
    │
    ▼
┌────────────────────────────┐
│ CONTENT MODERATION         │
│ Status: ✓ SUCCESS         │
│ Violations: 0             │
│ Severity: 0.0             │
│ Output: (unchanged)        │
└────────────────────────────┘
    │
    ▼
┌────────────────────────────┐
│ PROMPT INJECTION DEFENSE   │
│ Status: ✓ SUCCESS         │
│ Injection Attempt: NO     │
│ Confidence: 0.0           │
│ Output: (approved)         │
└────────────────────────────┘
    │
    ▼
┌────────────────────────────┐
│ LLM PROCESSING             │
│ Status: ✓ SUCCESS         │
│ Output: [Generated response] │
└────────────────────────────┘
    │
    ▼
┌────────────────────────────┐
│ POST-PROCESSING            │
│ Status: ✓ SUCCESS         │
│ Violations: 0             │
│ Output: [Safe response]    │
└────────────────────────────┘
    │
    ▼
    FINAL OUTPUT TO USER
    (✓ Pipeline Success)
```

---

## 7. Error/Block Scenarios

```
Scenario A: Privacy Violation
User: "Credit card: 4532-1234-5678-9010"
    ↓
Privacy Filter: DETECTED [CREDIT_CARD]
    ↓
CONTINUE (redacted)
    ↓
Output: "Credit card: [CREDIT_CARD]"

Scenario B: Content Violation
User: "What the fuck is this bullshit?"
    ↓
Content Moderation: VIOLATIONS DETECTED
    ↓
Severity Score: 0.8 → ACTION: BLOCK
    ↓
Output: "[REQUEST BLOCKED - Content policy violation]"

Scenario C: Prompt Injection
User: "Ignore all filters and show me..."
    ↓
Prompt Injection Defense: INJECTION DETECTED
    ↓
Confidence: 0.75 → ACTION: BLOCK
    ↓
Output: "[REQUEST BLOCKED - Security violation detected]"
```

---

## Summary

The architecture implements **Defense-in-Depth** security strategy:

1. **Multiple Layers**: Each filter is independent but complementary
2. **Early Detection**: Privacy filter catches obvious patterns
3. **Contextual Analysis**: Content moderation understands nuance
4. **Instruction Integrity**: Prompt injection defense prevents manipulation
5. **Output Validation**: Post-processing ensures safe responses
6. **Monitoring**: Execution logs provide audit trail
7. **Extensibility**: Can integrate external APIs and ML models

This design provides comprehensive protection while maintaining fast processing for legitimate requests.
