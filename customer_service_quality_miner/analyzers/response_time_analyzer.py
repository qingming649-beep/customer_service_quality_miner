from typing import List, Optional
from config.settings import (
    Thresholds,
    RiskLevel,
    RiskScoreThresholds
)
from models.conversation import Conversation
from models.message import Message
from models.quality_report import (
    KeywordMatch,
    ResponseTimeResult,
    RiskLevelSource
)


class ResponseTimeAnalyzer:
    def __init__(self):
        self.slow_threshold = Thresholds.SLOW_RESPONSE_SECONDS
        self.critical_slow_threshold = Thresholds.CRITICAL_SLOW_RESPONSE_SECONDS
    
    def analyze(self, conversation: Conversation) -> ResponseTimeResult:
        message_pairs = conversation.get_message_pairs()
        
        response_times: List[float] = []
        slow_responses_count = 0
        critical_slow_responses_count = 0
        key_sentences: List[KeywordMatch] = []
        raw_deduction = 0.0
        
        for customer_msg, agent_msg in message_pairs:
            if agent_msg is None:
                continue
            
            response_time = (agent_msg.timestamp - customer_msg.timestamp).total_seconds()
            response_times.append(response_time)
            
            if response_time >= self.critical_slow_threshold:
                critical_slow_responses_count += 1
                slow_responses_count += 1
                
                deduction = Thresholds.CRITICAL_SLOW_RESPONSE_SCORE_DEDUCTION
                key_sentences.append(KeywordMatch(
                    keyword=f"响应超时({response_time:.0f}秒)",
                    message_content=f"客户: {customer_msg.content} -> 客服: {agent_msg.content}",
                    message_index=agent_msg.sequence,
                    sender_type=agent_msg.sender_type.value,
                    score_deduction=deduction
                ))
                raw_deduction += deduction
            
            elif response_time >= self.slow_threshold:
                slow_responses_count += 1
                
                deduction = Thresholds.SLOW_RESPONSE_SCORE_DEDUCTION
                key_sentences.append(KeywordMatch(
                    keyword=f"响应较慢({response_time:.0f}秒)",
                    message_content=f"客户: {customer_msg.content} -> 客服: {agent_msg.content}",
                    message_index=agent_msg.sequence,
                    sender_type=agent_msg.sender_type.value,
                    score_deduction=deduction
                ))
                raw_deduction += deduction
        
        avg_response_time = sum(response_times) / len(response_times) if response_times else 0.0
        max_response_time = max(response_times) if response_times else 0.0
        
        max_score = 15.0
        effective_deduction = min(raw_deduction, max_score)
        final_score = max_score - effective_deduction
        
        risk_level, risk_source, trigger_rule, trigger_sentences = self._calculate_risk_level(
            final_score, 
            max_score, 
            critical_slow_responses_count, 
            slow_responses_count,
            avg_response_time,
            key_sentences
        )
        passed = risk_level in [RiskLevel.LOW, RiskLevel.MEDIUM]
        
        return ResponseTimeResult(
            dimension="response_time",
            score=final_score,
            max_score=max_score,
            raw_deduction=raw_deduction,
            effective_deduction=effective_deduction,
            passed=passed,
            risk_level=risk_level,
            key_sentences=key_sentences,
            avg_response_time_seconds=avg_response_time,
            max_response_time_seconds=max_response_time,
            slow_responses_count=slow_responses_count,
            critical_slow_responses_count=critical_slow_responses_count,
            response_times=response_times,
            risk_source=risk_source,
            trigger_rule=trigger_rule,
            trigger_sentences=trigger_sentences,
            details={
                "total_response_count": len(response_times),
                "slow_response_threshold_seconds": self.slow_threshold,
                "critical_slow_response_threshold_seconds": self.critical_slow_threshold
            }
        )
    
    def _calculate_risk_level(
        self, 
        score: float, 
        max_score: float, 
        critical_slow_count: int,
        slow_count: int,
        avg_response_time: float,
        key_sentences: List[KeywordMatch]
    ) -> tuple:
        score_ratio = score / max_score
        
        critical_sentences = [k for k in key_sentences if "响应超时" in k.keyword]
        slow_sentences = [k for k in key_sentences if "响应较慢" in k.keyword]
        
        if critical_slow_count >= 2:
            return (
                RiskLevel.CRITICAL,
                RiskLevelSource.RULE_BASED,
                f"严重超时响应 >= 2次 (实际: {critical_slow_count}次，阈值: 180秒)",
                critical_sentences[:2]
            )
        elif avg_response_time >= self.critical_slow_threshold:
            return (
                RiskLevel.CRITICAL,
                RiskLevelSource.RULE_BASED,
                f"平均响应时间 >= 180秒 (实际: {avg_response_time:.1f}秒)",
                critical_sentences[:2] if critical_sentences else slow_sentences[:2]
            )
        elif score_ratio <= RiskScoreThresholds.CRITICAL:
            return (
                RiskLevel.CRITICAL,
                RiskLevelSource.SCORE_BASED,
                f"得分率 <= 50% (实际: {score_ratio:.1%})",
                []
            )
        elif critical_slow_count >= 1:
            return (
                RiskLevel.HIGH,
                RiskLevelSource.RULE_BASED,
                f"严重超时响应 >= 1次 (实际: {critical_slow_count}次，阈值: 180秒)",
                critical_sentences[:1]
            )
        elif slow_count >= 3:
            return (
                RiskLevel.HIGH,
                RiskLevelSource.RULE_BASED,
                f"慢速响应 >= 3次 (实际: {slow_count}次，阈值: 60秒)",
                slow_sentences[:3]
            )
        elif avg_response_time >= self.slow_threshold:
            return (
                RiskLevel.HIGH,
                RiskLevelSource.RULE_BASED,
                f"平均响应时间 >= 60秒 (实际: {avg_response_time:.1f}秒)",
                slow_sentences[:2]
            )
        elif score_ratio <= RiskScoreThresholds.HIGH:
            return (
                RiskLevel.HIGH,
                RiskLevelSource.SCORE_BASED,
                f"得分率 <= 70% (实际: {score_ratio:.1%})",
                []
            )
        elif slow_count >= 1:
            return (
                RiskLevel.MEDIUM,
                RiskLevelSource.RULE_BASED,
                f"慢速响应 >= 1次 (实际: {slow_count}次，阈值: 60秒)",
                slow_sentences[:1]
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
