from typing import List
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
    EvasionResult,
    RiskLevelSource
)


class EvasionAnalyzer:
    def __init__(self):
        self.evasion_phrases = Keywords.EVASION_PHRASES
    
    def analyze(self, conversation: Conversation) -> EvasionResult:
        agent_messages = conversation.get_agent_messages()
        
        evasion_phrases_found: List[KeywordMatch] = []
        key_sentences: List[KeywordMatch] = []
        evasion_count = 0
        raw_deduction = 0.0
        
        for idx, msg in enumerate(agent_messages):
            matches = self._find_evasion_phrases(msg, idx)
            
            for match in matches:
                evasion_count += 1
                
                deduction = Thresholds.EVASION_SCORE_DEDUCTION
                match.score_deduction = deduction
                
                evasion_phrases_found.append(match)
                key_sentences.append(match)
                raw_deduction += deduction
        
        max_score = 15.0
        effective_deduction = min(raw_deduction, max_score)
        final_score = max_score - effective_deduction
        
        risk_level, risk_source, trigger_rule, trigger_sentences = self._calculate_risk_level(
            final_score, 
            max_score, 
            evasion_count,
            evasion_phrases_found
        )
        passed = risk_level in [RiskLevel.LOW, RiskLevel.MEDIUM]
        
        return EvasionResult(
            dimension="evasion",
            score=final_score,
            max_score=max_score,
            raw_deduction=raw_deduction,
            effective_deduction=effective_deduction,
            passed=passed,
            risk_level=risk_level,
            key_sentences=key_sentences,
            evasion_count=evasion_count,
            evasion_phrases=evasion_phrases_found,
            risk_source=risk_source,
            trigger_rule=trigger_rule,
            trigger_sentences=trigger_sentences,
            details={
                "total_agent_messages": len(agent_messages),
                "evasion_phrases_count": evasion_count
            }
        )
    
    def _find_evasion_phrases(self, message: Message, msg_index: int) -> List[KeywordMatch]:
        content = message.content.lower()
        matches = []
        
        for phrase in self.evasion_phrases:
            if phrase.lower() in content:
                matches.append(KeywordMatch(
                    keyword=phrase,
                    message_content=message.content,
                    message_index=msg_index,
                    sender_type=message.sender_type.value
                ))
        
        return matches
    
    def _calculate_risk_level(
        self, 
        score: float, 
        max_score: float, 
        evasion_count: int,
        evasion_phrases: List[KeywordMatch]
    ) -> tuple:
        score_ratio = score / max_score
        
        if evasion_count >= 3:
            return (
                RiskLevel.CRITICAL,
                RiskLevelSource.RULE_BASED,
                f"推诿话术数量 >= 3处 (实际: {evasion_count}处)",
                evasion_phrases[:3]
            )
        elif score_ratio <= RiskScoreThresholds.CRITICAL:
            return (
                RiskLevel.CRITICAL,
                RiskLevelSource.SCORE_BASED,
                f"得分率 <= 50% (实际: {score_ratio:.1%})",
                []
            )
        elif evasion_count >= 2:
            return (
                RiskLevel.HIGH,
                RiskLevelSource.RULE_BASED,
                f"推诿话术数量 >= 2处 (实际: {evasion_count}处)",
                evasion_phrases[:2]
            )
        elif score_ratio <= RiskScoreThresholds.HIGH:
            return (
                RiskLevel.HIGH,
                RiskLevelSource.SCORE_BASED,
                f"得分率 <= 70% (实际: {score_ratio:.1%})",
                []
            )
        elif evasion_count >= 1:
            return (
                RiskLevel.MEDIUM,
                RiskLevelSource.RULE_BASED,
                f"推诿话术数量 >= 1处 (实际: {evasion_count}处)",
                evasion_phrases[:1]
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
