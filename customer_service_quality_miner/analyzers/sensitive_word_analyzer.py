from typing import List, Set
from config.settings import (
    Keywords,
    Thresholds,
    RiskLevel,
    RiskScoreThresholds
)
from models.conversation import Conversation
from models.message import Message
from models.quality_report import (
    KeywordMatch,
    SensitiveWordResult,
    RiskLevelSource
)


class SensitiveWordAnalyzer:
    def __init__(self):
        self.sensitive_words = Keywords.SENSITIVE_WORDS
        self.sensitive_words_lower = [kw.lower() for kw in self.sensitive_words]
    
    def analyze(self, conversation: Conversation) -> SensitiveWordResult:
        all_messages = conversation.messages
        
        found_sensitive_words: Set[str] = set()
        key_sentences: List[KeywordMatch] = []
        critical_matches: List[KeywordMatch] = []
        raw_deduction = 0.0
        
        for idx, msg in enumerate(all_messages):
            matches = self._find_sensitive_words(msg, idx)
            
            for match in matches:
                found_sensitive_words.add(match.keyword)
                
                deduction = Thresholds.SENSITIVE_WORD_SCORE_DEDUCTION
                match.score_deduction = deduction
                
                key_sentences.append(match)
                
                if msg.is_customer():
                    critical_matches.append(match)
                    raw_deduction += deduction
                else:
                    raw_deduction += deduction * 0.5
        
        max_score = 20.0
        effective_deduction = min(raw_deduction, max_score)
        final_score = max_score - effective_deduction
        
        risk_level, risk_source, trigger_rule, trigger_sentences = self._calculate_risk_level(
            final_score, 
            max_score, 
            critical_matches, 
            len(found_sensitive_words)
        )
        passed = risk_level in [RiskLevel.LOW, RiskLevel.MEDIUM]
        
        return SensitiveWordResult(
            dimension="sensitive_words",
            score=final_score,
            max_score=max_score,
            raw_deduction=raw_deduction,
            effective_deduction=effective_deduction,
            passed=passed,
            risk_level=risk_level,
            key_sentences=key_sentences,
            sensitive_words_found=list(found_sensitive_words),
            critical_sensitive_words=critical_matches,
            risk_source=risk_source,
            trigger_rule=trigger_rule,
            trigger_sentences=trigger_sentences,
            details={
                "total_messages_checked": len(all_messages),
                "sensitive_word_count": len(found_sensitive_words),
                "customer_sensitive_count": len(critical_matches)
            }
        )
    
    def _find_sensitive_words(self, message: Message, msg_index: int) -> List[KeywordMatch]:
        content = message.content.lower()
        matches = []
        
        for original_kw, lower_kw in zip(self.sensitive_words, self.sensitive_words_lower):
            if lower_kw in content:
                matches.append(KeywordMatch(
                    keyword=original_kw,
                    message_content=message.content,
                    message_index=msg_index,
                    sender_type=message.sender_type.value
                ))
        
        return matches
    
    def _calculate_risk_level(
        self, 
        score: float, 
        max_score: float, 
        critical_matches: List[KeywordMatch],
        total_sensitive_words: int
    ) -> tuple:
        score_ratio = score / max_score
        critical_count = len(critical_matches)
        
        if critical_count >= 2:
            return (
                RiskLevel.CRITICAL,
                RiskLevelSource.RULE_BASED,
                f"客户敏感词数量 >= 2 (实际: {critical_count}个)",
                critical_matches[:2]
            )
        elif total_sensitive_words >= 3:
            return (
                RiskLevel.CRITICAL,
                RiskLevelSource.RULE_BASED,
                f"敏感词总数 >= 3 (实际: {total_sensitive_words}个)",
                critical_matches[:3] if critical_matches else []
            )
        elif score_ratio <= RiskScoreThresholds.CRITICAL:
            return (
                RiskLevel.CRITICAL,
                RiskLevelSource.SCORE_BASED,
                f"得分率 <= 50% (实际: {score_ratio:.1%})",
                []
            )
        elif critical_count >= 1:
            return (
                RiskLevel.HIGH,
                RiskLevelSource.RULE_BASED,
                f"客户敏感词数量 >= 1 (实际: {critical_count}个)",
                critical_matches[:1]
            )
        elif total_sensitive_words >= 2:
            return (
                RiskLevel.HIGH,
                RiskLevelSource.RULE_BASED,
                f"敏感词总数 >= 2 (实际: {total_sensitive_words}个)",
                critical_matches[:2] if critical_matches else []
            )
        elif score_ratio <= RiskScoreThresholds.HIGH:
            return (
                RiskLevel.HIGH,
                RiskLevelSource.SCORE_BASED,
                f"得分率 <= 70% (实际: {score_ratio:.1%})",
                []
            )
        elif total_sensitive_words >= 1:
            return (
                RiskLevel.MEDIUM,
                RiskLevelSource.RULE_BASED,
                f"敏感词总数 >= 1 (实际: {total_sensitive_words}个)",
                critical_matches[:1] if critical_matches else []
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
