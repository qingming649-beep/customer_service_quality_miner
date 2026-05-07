from typing import List, Dict, Any
from config.settings import (
    Keywords,
    RiskLevel,
    RiskScoreThresholds
)
from models.conversation import Conversation
from models.message import Message, SenderType
from models.quality_report import (
    KeywordMatch,
    ProblemSolvedResult,
    RiskLevelSource
)


class ProblemSolvedAnalyzer:
    def __init__(self):
        self.solved_keywords = Keywords.PROBLEM_SOLVED_POSITIVE
        self.unsolved_keywords = Keywords.PROBLEM_SOLVED_NEGATIVE
    
    def analyze(self, conversation: Conversation) -> ProblemSolvedResult:
        all_messages = conversation.messages
        
        solved_indicators: List[KeywordMatch] = []
        unsolved_indicators: List[KeywordMatch] = []
        key_sentences: List[KeywordMatch] = []
        
        solved_count = 0
        unsolved_count = 0
        
        for idx, msg in enumerate(all_messages):
            matches = self._find_keyword_matches(msg, idx)
            
            for match in matches:
                if match.keyword in self.solved_keywords:
                    solved_count += 1
                    solved_indicators.append(match)
                    key_sentences.append(match)
                else:
                    unsolved_count += 1
                    unsolved_indicators.append(match)
                    match.score_deduction = 2.0
                    key_sentences.append(match)
        
        is_problem_solved, confidence = self._determine_problem_solved(
            solved_count, unsolved_count, len(all_messages)
        )
        
        max_score = 25.0
        base_score = max_score
        
        raw_deduction = 0.0
        if not is_problem_solved:
            raw_deduction = base_score * (1 - confidence)
        
        effective_deduction = min(raw_deduction, max_score)
        final_score = max_score - effective_deduction
        
        risk_level, risk_source, trigger_rule, trigger_sentences = self._calculate_risk_level(
            final_score, 
            max_score, 
            is_problem_solved, 
            unsolved_count,
            confidence,
            unsolved_indicators
        )
        passed = risk_level in [RiskLevel.LOW, RiskLevel.MEDIUM]
        
        return ProblemSolvedResult(
            dimension="problem_solved",
            score=final_score,
            max_score=max_score,
            raw_deduction=raw_deduction,
            effective_deduction=effective_deduction,
            passed=passed,
            risk_level=risk_level,
            key_sentences=key_sentences,
            is_problem_solved=is_problem_solved,
            confidence=confidence,
            solved_indicators=solved_indicators,
            unsolved_indicators=unsolved_indicators,
            risk_source=risk_source,
            trigger_rule=trigger_rule,
            trigger_sentences=trigger_sentences,
            details={
                "solved_indicator_count": solved_count,
                "unsolved_indicator_count": unsolved_count,
                "total_messages": len(all_messages)
            }
        )
    
    def _find_keyword_matches(
        self, 
        message: Message, 
        msg_index: int
    ) -> List[KeywordMatch]:
        content = message.content.lower()
        matches = []
        
        all_keywords = self.solved_keywords + self.unsolved_keywords
        
        for kw in all_keywords:
            if kw.lower() in content:
                matches.append(KeywordMatch(
                    keyword=kw,
                    message_content=message.content,
                    message_index=msg_index,
                    sender_type=message.sender_type.value
                ))
        
        return matches
    
    def _determine_problem_solved(
        self, 
        solved_count: int, 
        unsolved_count: int,
        total_messages: int
    ) -> tuple:
        if total_messages < 3:
            return False, 0.3
        
        if solved_count > unsolved_count:
            confidence = min(0.95, 0.5 + (solved_count - unsolved_count) * 0.1)
            return True, confidence
        elif unsolved_count > solved_count:
            confidence = min(0.95, 0.5 + (unsolved_count - solved_count) * 0.1)
            return False, confidence
        else:
            return False, 0.5
    
    def _calculate_risk_level(
        self, 
        score: float, 
        max_score: float, 
        is_solved: bool,
        unsolved_count: int,
        confidence: float,
        unsolved_indicators: List[KeywordMatch]
    ) -> tuple:
        score_ratio = score / max_score
        
        if not is_solved and confidence >= 0.7:
            return (
                RiskLevel.CRITICAL,
                RiskLevelSource.RULE_BASED,
                f"问题未解决且置信度 >= 70% (实际: {confidence:.0%})",
                unsolved_indicators[:3]
            )
        elif not is_solved and confidence >= 0.5:
            return (
                RiskLevel.HIGH,
                RiskLevelSource.RULE_BASED,
                f"问题未解决且置信度 >= 50% (实际: {confidence:.0%})",
                unsolved_indicators[:2]
            )
        elif unsolved_count >= 2:
            return (
                RiskLevel.MEDIUM,
                RiskLevelSource.RULE_BASED,
                f"未解决指标数量 >= 2 (实际: {unsolved_count}个)",
                unsolved_indicators[:2]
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
                f"问题已解决或得分率 > 90% (实际: {score_ratio:.1%}, 置信度: {confidence:.0%})",
                []
            )
