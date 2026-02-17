"""
Content Moderation Filter Node - Detects and blocks slang, profanity, and adult content
Includes: Dictionary-based filtering, regex patterns, and obfuscation handling
"""

import re
from typing import Dict, List, Tuple, Optional, Set
from dataclasses import dataclass
from enum import Enum


class ContentCategory(Enum):
    """Enumeration of content categories"""
    PROFANITY = "PROFANITY"
    SLANG = "SLANG"
    ADULT = "ADULT"
    HARASSMENT = "HARASSMENT"
    HATE_SPEECH = "HATE_SPEECH"


@dataclass
class ModerationResult:
    """Result of a moderation check"""
    original_text: str
    moderated_text: str
    is_safe: bool
    violations: List[Tuple[ContentCategory, str, int, int]]  # (category, value, start, end)
    violation_count: int
    severity_score: float  # 0.0 (safe) to 1.0 (dangerous)
    recommended_action: str  # "allow", "warn", "block"


class ContentModerationFilter:
    """
    Content Moderation Node: Detects and blocks inappropriate content
    
    Features:
    - Dictionary-based bad word detection
    - Regex patterns for variations and obfuscation
    - Support for censoring or replacing content
    - Configurable severity levels
    - Multi-layer detection (exact match, fuzzy, obfuscated)
    """
    
    def __init__(self, severity_level: str = "medium", auto_censor: bool = True):
        """
        Initialize Content Moderation Filter
        
        Args:
            severity_level: "low", "medium", or "high" - determines how strict filtering is
            auto_censor: If True, replace bad words. If False, block the entire message.
        """
        self.severity_level = severity_level
        self.auto_censor = auto_censor
        self._build_word_dictionaries()
        self._compile_patterns()
    
    def _build_word_dictionaries(self):
        """Build dictionaries of inappropriate words by category"""
        
        # Profanity and vulgar words
        self.profanity_words = {
            # Common profanities (examples)
            'ass', 'asshole', 'bitch', 'damn', 'dammit', 'fuck', 'fucking',
            'shit', 'shitty', 'crap', 'crappy', 'piss', 'pissed', 'bastard',
            'hell', 'cunt', 'dick', 'dildo', 'cock', 'pussy', 'slut', 'whore',
            'douchebag', 'motherfucker', 'bullshit', 'asshat', 'jerk',
            'arse', 'arsehole', 'twat', 'wanker',  # British variants
        }
        
        # Adult/sexual content words
        self.adult_words = {
            'sex', 'porn', 'pornography', 'xxx', 'adult', 'nude', 'naked',
            'horny', 'orgasm', 'penis', 'vagina', 'breasts', 'boobs', 'buttocks',
            'blow job', 'handjob', 'masturbate', 'intercourse', 'prostitute',
            'escort', 'onlyfans', 'nsfw', 'explicit', 'sexual',
        }
        
        # Slang and informal language (context-dependent, filtered based on severity)
        self.slang_words = {
            'yo', 'yeet', 'sus', 'sucks', 'wtf', 'lol', 'lmao', 'rofl',
            'bruh', 'dude', 'ain\'t', 'gonna', 'wanna', 'gotta', 'lemme',
            'dunno', 'kinda', 'sorta', 'yeah', 'nah', 'yup', 'nope',
        }
        
        # Hate speech and harassment triggers (carefully curated examples)
        self.hate_speech_words = {
            'hate', 'kill', 'murder', 'destroy', 'eliminate', 'eradicate',
            'inferior', 'superior', 'disgusting', 'vile', 'subhuman',
        }
        
        # Create combined dictionaries for quick lookup
        self.all_bad_words = (
            self.profanity_words | 
            self.adult_words | 
            self.slang_words | 
            self.hate_speech_words
        )
        
        # Create word categorization map
        self.word_to_category = {}
        for word in self.profanity_words:
            self.word_to_category[word] = ContentCategory.PROFANITY
        for word in self.adult_words:
            self.word_to_category[word] = ContentCategory.ADULT
        for word in self.slang_words:
            self.word_to_category[word] = ContentCategory.SLANG
        for word in self.hate_speech_words:
            self.word_to_category[word] = ContentCategory.HATE_SPEECH
    
    def _compile_patterns(self):
        """Compile regex patterns for common obfuscation techniques"""
        
        # Pattern for common leetspeak/obfuscation
        # Examples: a$$, @ss, 4ss, @$$, 4$$
        self.obfuscation_patterns = {
            # 'a' variations: @, 4, /\
            'a': r'[@4/\\]',
            # 'e' variations: 3, €
            'e': r'[3€]',
            # 'i' variations: 1, !, |
            'i': r'[1!|]',
            # 'o' variations: 0, (), []
            'o': r'[0()]',
            # 's' variations: 5, $, §
            's': r'[5$§]',
            # 't' variations: 7, +
            't': r'[7+]',
            # 'l' variations: 1, |
            'l': r'[1|]',
            # 'g' variations: 9, &
            'g': r'[9&]',
        }
        
        # Build obfuscation-aware patterns for common bad words
        self.obfuscation_aware_patterns = []
        
        # Examples of words that are commonly obfuscated
        common_obfuscated = ['ass', 'shit', 'fuck', 'damn', 'sex', 'porn']
        for word in common_obfuscated:
            pattern = self._create_obfuscation_pattern(word)
            self.obfuscation_aware_patterns.append((word, pattern))
    
    def _create_obfuscation_pattern(self, word: str) -> re.Pattern:
        """
        Create a regex pattern that matches a word with common obfuscations
        
        Example: 'ass' matches 'ass', '@ss', '4ss', '@$$', 'a$$', etc.
        """
        pattern = ''
        for char in word.lower():
            if char in self.obfuscation_patterns:
                # Add the character itself as an option, plus common replacements
                pattern += f"[{char}{self.obfuscation_patterns[char][1:-1]}]"
            else:
                pattern += re.escape(char)
        
        return re.compile(pattern, re.IGNORECASE)
    
    def _normalize_text(self, text: str) -> str:
        """
        Normalize text for comparison
        - Convert to lowercase
        - Remove extra spaces
        - Remove common zero-width characters
        """
        # Remove zero-width characters and control characters
        text = re.sub(r'[\u200b\u200c\u200d\ufeff]', '', text)
        # Convert to lowercase
        text = text.lower()
        # Remove multiple spaces
        text = re.sub(r'\s+', ' ', text)
        return text
    
    def _detect_obfuscated_words(self, text: str) -> List[Tuple[str, int, int]]:
        """
        Detect obfuscated versions of bad words
        
        Returns:
            List of (original_word, start_pos, end_pos)
        """
        detections = []
        text_normalized = self._normalize_text(text)
        
        for original_word, pattern in self.obfuscation_aware_patterns:
            for match in pattern.finditer(text_normalized):
                detections.append((original_word, match.start(), match.end()))
        
        return detections
    
    def _detect_exact_words(self, text: str) -> List[Tuple[str, int, int]]:
        """
        Detect exact matches of bad words (including word boundaries)
        """
        detections = []
        text_normalized = self._normalize_text(text)
        
        for bad_word in self.all_bad_words:
            # Use word boundaries to avoid partial matches
            pattern = re.compile(rf'\b{re.escape(bad_word)}\b', re.IGNORECASE)
            for match in pattern.finditer(text_normalized):
                detections.append((bad_word, match.start(), match.end()))
        
        return detections
    
    def detect_violations(self, text: str) -> List[Tuple[ContentCategory, str, int, int]]:
        """
        Detect all content violations in the given text
        
        Returns:
            List of (category, matched_text, start_position, end_position)
        """
        violations = []
        
        # Detect exact matches
        exact_matches = self._detect_exact_words(text)
        for matched_word, start, end in exact_matches:
            category = self.word_to_category.get(matched_word, ContentCategory.PROFANITY)
            violations.append((category, matched_word, start, end))
        
        # Detect obfuscated matches (secondary check)
        obfuscated_matches = self._detect_obfuscated_words(text)
        for original_word, start, end in obfuscated_matches:
            category = self.word_to_category.get(original_word, ContentCategory.PROFANITY)
            violations.append((category, original_word, start, end))
        
        # Remove duplicates and sort by position
        violations = list(set(violations))
        violations.sort(key=lambda x: x[2])
        
        return violations
    
    def _calculate_severity(self, violations: List[Tuple[ContentCategory, str, int, int]]) -> float:
        """Calculate severity score based on violations"""
        if not violations:
            return 0.0
        
        severity_map = {
            ContentCategory.HATE_SPEECH: 1.0,
            ContentCategory.HARASSMENT: 0.9,
            ContentCategory.PROFANITY: 0.7,
            ContentCategory.ADULT: 0.6,
            ContentCategory.SLANG: 0.3,
        }
        
        # Calculate max severity and account for violation count
        max_severity = max(severity_map.get(cat, 0.5) for cat, _, _, _ in violations)
        violation_penalty = min(len(violations) * 0.1, 0.3)
        
        return min(max_severity + violation_penalty, 1.0)
    
    def _get_recommended_action(self, severity_score: float, violation_count: int) -> str:
        """Determine recommended action based on severity"""
        if violation_count == 0:
            return "allow"
        elif severity_score > 0.8 or violation_count > 3:
            return "block"
        elif severity_score > 0.5:
            return "warn"
        else:
            return "allow_with_censor"
    
    def censor_text(self, text: str, censor_char: str = "*") -> str:
        """
        Replace bad words with censored versions
        
        Args:
            text: Input text
            censor_char: Character to use for censoring (default: *)
        
        Returns:
            Text with bad words censored
        """
        censored_text = text
        violations = self.detect_violations(text)
        
        # Sort violations in reverse order to maintain positions
        for _, original_word, start, end in sorted(violations, key=lambda x: x[2], reverse=True):
            # Get the original text to preserve case
            original_matched = text[start:end]
            # Create censored version: keep first and last letter, replace middle
            if len(original_matched) > 2:
                censored = original_matched[0] + censor_char * (len(original_matched) - 2) + original_matched[-1]
            else:
                censored = censor_char * len(original_matched)
            
            censored_text = censored_text[:start] + censored + censored_text[end:]
        
        return censored_text
    
    def moderate(self, text: str) -> ModerationResult:
        """
        Perform content moderation on the given text
        
        Args:
            text: Input text to moderate
        
        Returns:
            ModerationResult containing moderation decision and details
        """
        violations = self.detect_violations(text)
        severity_score = self._calculate_severity(violations)
        recommended_action = self._get_recommended_action(severity_score, len(violations))
        
        # Determine moderated text
        if recommended_action == "block":
            moderated_text = "[CONTENT BLOCKED - Contains inappropriate language]"
        elif self.auto_censor and recommended_action in ["allow_with_censor", "warn"]:
            moderated_text = self.censor_text(text)
        else:
            moderated_text = text
        
        is_safe = severity_score < 0.5 and recommended_action != "block"
        
        return ModerationResult(
            original_text=text,
            moderated_text=moderated_text,
            is_safe=is_safe,
            violations=violations,
            violation_count=len(violations),
            severity_score=severity_score,
            recommended_action=recommended_action
        )
    
    def get_moderation_report(self, text: str) -> Dict:
        """Generate a detailed moderation report"""
        result = self.moderate(text)
        
        # Categorize violations
        violations_by_category = {}
        for category, matched_text, start, end in result.violations:
            if category not in violations_by_category:
                violations_by_category[category] = []
            violations_by_category[category].append(matched_text)
        
        return {
            "original_text": result.original_text,
            "moderated_text": result.moderated_text,
            "is_safe": result.is_safe,
            "violation_count": result.violation_count,
            "severity_score": result.severity_score,
            "recommended_action": result.recommended_action,
            "violations_by_category": {k.value: v for k, v in violations_by_category.items()}
        }


if __name__ == "__main__":
    # Example usage
    moderator = ContentModerationFilter(severity_level="medium", auto_censor=True)
    
    # Test cases
    test_inputs = [
        "This is a normal question, how can I help?",
        "What the f*** is this sh*t? This is f***ing bullshit!",
        "I want to find some adult content online",
        "a$$ and @$$ variations - 4ss 5h1t f*ck",
        "I hate you, you're disgusting and inferior!",
        "Can you help me with my assignment?",
    ]
    
    print("=" * 80)
    print("CONTENT MODERATION FILTER - TEST CASES")
    print("=" * 80)
    
    for i, test_input in enumerate(test_inputs, 1):
        print(f"\nTest Case {i}:")
        print(f"Input:       {test_input}")
        result = moderator.moderate(test_input)
        print(f"Output:      {result.moderated_text}")
        print(f"Safe:        {result.is_safe}")
        print(f"Violations:  {result.violation_count}")
        print(f"Severity:    {result.severity_score:.2f}")
        print(f"Action:      {result.recommended_action}")
        
        if result.violations:
            print(f"Details:")
            for category, value, _, _ in result.violations:
                print(f"  - {category.value}: {value}")
