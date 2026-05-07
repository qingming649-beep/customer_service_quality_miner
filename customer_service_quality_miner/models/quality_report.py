from datetime import datetime
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field


@dataclass
class KeywordMatch:
    keyword: str
    message_content: str
    message_index: int
    sender_type: str
    score_deduction: float = 0.0


class RiskLevelSource:
    SCORE_BASED = "分数触发"
    RULE_BASED = "规则触发"


@dataclass
class DimensionResult:
    dimension: str
    score: float
    max_score: float
    raw_deduction: float
    effective_deduction: float
    passed: bool
    risk_level: str
    key_sentences: List[KeywordMatch] = field(default_factory=list)
    details: Dict[str, Any] = field(default_factory=dict)
    
    risk_source: str = RiskLevelSource.SCORE_BASED
    trigger_rule: str = ""
    trigger_sentences: List[KeywordMatch] = field(default_factory=list)
    
    @property
    def score_deduction(self) -> float:
        return self.effective_deduction


@dataclass
class SentimentResult(DimensionResult):
    dominant_sentiment: str = "neutral"
    sentiment_distribution: Dict[str, int] = field(default_factory=dict)
    critical_sentiments: List[KeywordMatch] = field(default_factory=list)


@dataclass
class SensitiveWordResult(DimensionResult):
    sensitive_words_found: List[str] = field(default_factory=list)
    critical_sensitive_words: List[KeywordMatch] = field(default_factory=list)


@dataclass
class ResponseTimeResult(DimensionResult):
    avg_response_time_seconds: float = 0.0
    max_response_time_seconds: float = 0.0
    slow_responses_count: int = 0
    critical_slow_responses_count: int = 0
    response_times: List[float] = field(default_factory=list)


@dataclass
class ProblemSolvedResult(DimensionResult):
    is_problem_solved: bool = False
    confidence: float = 0.0
    solved_indicators: List[KeywordMatch] = field(default_factory=list)
    unsolved_indicators: List[KeywordMatch] = field(default_factory=list)


@dataclass
class EvasionResult(DimensionResult):
    evasion_count: int = 0
    evasion_phrases: List[KeywordMatch] = field(default_factory=list)


@dataclass
class RiskLevelOrigin:
    score_based_risk: str
    highest_dimension_risk: str
    highest_dimension_name: str
    highest_dimension_score_ratio: float
    is_upgraded: bool
    upgrade_reason: str
    dimension_risks: Dict[str, str] = field(default_factory=dict)


@dataclass
class QualityReport:
    conversation_id: str
    overall_score: float
    max_score: float
    risk_level: str
    generated_at: datetime
    
    sentiment_result: Optional[SentimentResult] = None
    sensitive_word_result: Optional[SensitiveWordResult] = None
    response_time_result: Optional[ResponseTimeResult] = None
    problem_solved_result: Optional[ProblemSolvedResult] = None
    evasion_result: Optional[EvasionResult] = None
    
    deduction_reasons: List[str] = field(default_factory=list)
    key_sentences: List[KeywordMatch] = field(default_factory=list)
    improvement_suggestions: List[str] = field(default_factory=list)
    
    risk_level_origin: Optional[RiskLevelOrigin] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "conversation_id": self.conversation_id,
            "overall_score": self.overall_score,
            "max_score": self.max_score,
            "risk_level": self.risk_level,
            "generated_at": self.generated_at.isoformat(),
            "sentiment_result": self._dimension_to_dict(self.sentiment_result),
            "sensitive_word_result": self._dimension_to_dict(self.sensitive_word_result),
            "response_time_result": self._dimension_to_dict(self.response_time_result),
            "problem_solved_result": self._dimension_to_dict(self.problem_solved_result),
            "evasion_result": self._dimension_to_dict(self.evasion_result),
            "deduction_reasons": self.deduction_reasons,
            "key_sentences": [self._keyword_match_to_dict(km) for km in self.key_sentences],
            "improvement_suggestions": self.improvement_suggestions
        }
    
    def _dimension_to_dict(self, result: Optional[DimensionResult]) -> Optional[Dict[str, Any]]:
        if result is None:
            return None
        
        raw_deduction = getattr(result, 'raw_deduction', result.score_deduction)
        effective_deduction = getattr(result, 'effective_deduction', result.score_deduction)
        
        base_dict = {
            "dimension": result.dimension,
            "score": result.score,
            "max_score": result.max_score,
            "raw_deduction": raw_deduction,
            "effective_deduction": effective_deduction,
            "score_deduction": result.score_deduction,
            "passed": result.passed,
            "risk_level": result.risk_level,
            "key_sentences": [self._keyword_match_to_dict(km) for km in result.key_sentences],
            "details": result.details
        }
        
        if isinstance(result, SentimentResult):
            base_dict.update({
                "dominant_sentiment": result.dominant_sentiment,
                "sentiment_distribution": result.sentiment_distribution,
                "critical_sentiments": [self._keyword_match_to_dict(km) for km in result.critical_sentiments]
            })
        elif isinstance(result, SensitiveWordResult):
            base_dict.update({
                "sensitive_words_found": result.sensitive_words_found,
                "critical_sensitive_words": [self._keyword_match_to_dict(km) for km in result.critical_sensitive_words]
            })
        elif isinstance(result, ResponseTimeResult):
            base_dict.update({
                "avg_response_time_seconds": result.avg_response_time_seconds,
                "max_response_time_seconds": result.max_response_time_seconds,
                "slow_responses_count": result.slow_responses_count,
                "critical_slow_responses_count": result.critical_slow_responses_count,
                "response_times": result.response_times
            })
        elif isinstance(result, ProblemSolvedResult):
            base_dict.update({
                "is_problem_solved": result.is_problem_solved,
                "confidence": result.confidence,
                "solved_indicators": [self._keyword_match_to_dict(km) for km in result.solved_indicators],
                "unsolved_indicators": [self._keyword_match_to_dict(km) for km in result.unsolved_indicators]
            })
        elif isinstance(result, EvasionResult):
            base_dict.update({
                "evasion_count": result.evasion_count,
                "evasion_phrases": [self._keyword_match_to_dict(km) for km in result.evasion_phrases]
            })
        
        return base_dict
    
    def _keyword_match_to_dict(self, km: KeywordMatch) -> Dict[str, Any]:
        return {
            "keyword": km.keyword,
            "message_content": km.message_content,
            "message_index": km.message_index,
            "sender_type": km.sender_type,
            "score_deduction": km.score_deduction
        }
