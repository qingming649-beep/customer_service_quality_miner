from typing import List, Dict, Any
from config.settings import (
    Keywords,
    Thresholds,
    RiskLevel,
    RiskScoreThresholds,
    AnalysisWeights
)
from models.conversation import Conversation
from models.message import Message, SenderType
from models.quality_report import (
    KeywordMatch,
    SentimentResult,
    RiskLevelSource
)


class SentimentAnalyzer:
    def __init__(self):
        self.negative_keywords = Keywords.NEGATIVE_EMOTION
        self.positive_keywords = Keywords.POSITIVE_EMOTION
        self.negation_words = ["不", "没", "无", "未", "别", "不要", "没有", "不是"]
    
    def analyze(self, conversation: Conversation) -> SentimentResult:
        customer_messages = conversation.get_customer_messages()
        
        sentiment_distribution = {
            "positive": 0,
            "neutral": 0,
            "negative": 0
        }
        
        key_sentences: List[KeywordMatch] = []
        critical_sentiments: List[KeywordMatch] = []
        raw_deduction = 0.0
        
        for idx, msg in enumerate(customer_messages):
            sentiment = self._analyze_single_message(msg)
            sentiment_distribution[sentiment] += 1
            
            if sentiment == "negative":
                matches = self._find_keyword_matches(msg, self.negative_keywords, idx)
                for match in matches:
                    match.score_deduction = Thresholds.NEGATIVE_SENTIMENT_SCORE_DEDUCTION
                    key_sentences.append(match)
                    critical_sentiments.append(match)
                    raw_deduction += Thresholds.NEGATIVE_SENTIMENT_SCORE_DEDUCTION
        
        dominant_sentiment = self._get_dominant_sentiment(sentiment_distribution)
        
        max_score = 25.0
        effective_deduction = min(raw_deduction, max_score)
        final_score = max_score - effective_deduction
        
        risk_level, risk_source, trigger_rule, trigger_sentences = self._calculate_risk_level(
            final_score, max_score, critical_sentiments
        )
        passed = risk_level in [RiskLevel.LOW, RiskLevel.MEDIUM]
        
        return SentimentResult(
            dimension="sentiment",
            score=final_score,
            max_score=max_score,
            raw_deduction=raw_deduction,
            effective_deduction=effective_deduction,
            passed=passed,
            risk_level=risk_level,
            key_sentences=key_sentences,
            dominant_sentiment=dominant_sentiment,
            sentiment_distribution=sentiment_distribution,
            critical_sentiments=critical_sentiments,
            risk_source=risk_source,
            trigger_rule=trigger_rule,
            trigger_sentences=trigger_sentences,
            details={
                "total_customer_messages": len(customer_messages),
                "negative_ratio": sentiment_distribution["negative"] / max(1, len(customer_messages))
            }
        )
    
    def _analyze_single_message(self, message: Message) -> str:
        content = message.content.lower()
        
        has_negative = any(kw in content for kw in self.negative_keywords)
        has_positive = any(kw in content for kw in self.positive_keywords)
        
        if has_negative and has_positive:
            neg_count = sum(1 for nw in self.negation_words if nw in content)
            if neg_count > 0:
                return "negative"
            return "neutral"
        elif has_negative:
            neg_count = sum(1 for nw in self.negation_words if nw in content)
            if neg_count > 0:
                return "neutral"
            return "negative"
        elif has_positive:
            return "positive"
        else:
            return "neutral"
    
    def _find_keyword_matches(
        self, 
        message: Message, 
        keywords: List[str], 
        msg_index: int
    ) -> List[KeywordMatch]:
        content = message.content.lower()
        matches = []
        
        for kw in keywords:
            if kw in content:
                matches.append(KeywordMatch(
                    keyword=kw,
                    message_content=message.content,
                    message_index=msg_index,
                    sender_type=message.sender_type.value
                ))
        
        return matches
    
    def _get_dominant_sentiment(self, distribution: Dict[str, int]) -> str:
        if not distribution:
            return "neutral"
        
        max_count = max(distribution.values())
        dominant = [k for k, v in distribution.items() if v == max_count]
        
        if "negative" in dominant:
            return "negative"
        elif "positive" in dominant:
            return "positive"
        else:
            return "neutral"
    
    def _calculate_risk_level(
        self, 
        score: float, 
        max_score: float, 
        critical_sentiments: List[KeywordMatch]
    ) -> tuple:
        score_ratio = score / max_score
        
        negative_count = len(critical_sentiments)
        
        if negative_count >= 3:
            return (
                RiskLevel.CRITICAL,
                RiskLevelSource.RULE_BASED,
                f"负面情绪数量 >= 3 (实际: {negative_count}处)",
                critical_sentiments[:3]
            )
        elif score_ratio <= RiskScoreThresholds.CRITICAL:
            return (
                RiskLevel.CRITICAL,
                RiskLevelSource.SCORE_BASED,
                f"得分率 <= 50% (实际: {score_ratio:.1%})",
                []
            )
        elif negative_count >= 2:
            return (
                RiskLevel.HIGH,
                RiskLevelSource.RULE_BASED,
                f"负面情绪数量 >= 2 (实际: {negative_count}处)",
                critical_sentiments[:2]
            )
        elif score_ratio <= RiskScoreThresholds.HIGH:
            return (
                RiskLevel.HIGH,
                RiskLevelSource.SCORE_BASED,
                f"得分率 <= 70% (实际: {score_ratio:.1%})",
                []
            )
        elif negative_count >= 1:
            return (
                RiskLevel.MEDIUM,
                RiskLevelSource.RULE_BASED,
                f"负面情绪数量 >= 1 (实际: {negative_count}处)",
                critical_sentiments[:1]
            )
        elif score_ratio <= RiskScoreThresholds.MEDIUM:
            return (
                RiskLevel.MEDIUM,
                RiskLevelSource.SCORE_BASED,
                f"得分率 <= 90% (实际: {score_ratio:.1%})",
                []
            )
        else:
            return (
                RiskLevel.LOW,
                RiskLevelSource.SCORE_BASED,
                f"得分率 > 90% (实际: {score_ratio:.1%})",
                []
            )
