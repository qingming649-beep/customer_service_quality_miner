from datetime import datetime
from typing import List, Any, Dict
import json

from config.settings import (
    AnalysisWeights,
    RiskLevel,
    RiskScoreThresholds
)
from models.conversation import Conversation
from models.message import Message, SenderType
from models.quality_report import (
    KeywordMatch,
    QualityReport,
    SentimentResult,
    SensitiveWordResult,
    ResponseTimeResult,
    ProblemSolvedResult,
    EvasionResult,
    RiskLevelOrigin
)
from analyzers import (
    SentimentAnalyzer,
    SensitiveWordAnalyzer,
    ResponseTimeAnalyzer,
    ProblemSolvedAnalyzer,
    EvasionAnalyzer
)


class QualityMiner:
    def __init__(self):
        self.sentiment_analyzer = SentimentAnalyzer()
        self.sensitive_word_analyzer = SensitiveWordAnalyzer()
        self.response_time_analyzer = ResponseTimeAnalyzer()
        self.problem_solved_analyzer = ProblemSolvedAnalyzer()
        self.evasion_analyzer = EvasionAnalyzer()
    
    def analyze_conversation(self, conversation: Conversation) -> QualityReport:
        sentiment_result = self.sentiment_analyzer.analyze(conversation)
        sensitive_word_result = self.sensitive_word_analyzer.analyze(conversation)
        response_time_result = self.response_time_analyzer.analyze(conversation)
        problem_solved_result = self.problem_solved_analyzer.analyze(conversation)
        evasion_result = self.evasion_analyzer.analyze(conversation)
        
        overall_score, max_score = self._calculate_overall_score([
            sentiment_result,
            sensitive_word_result,
            response_time_result,
            problem_solved_result,
            evasion_result
        ])
        
        dimension_results = {
            "客户情绪": sentiment_result,
            "敏感词检测": sensitive_word_result,
            "响应及时性": response_time_result,
            "问题解决判断": problem_solved_result,
            "推诿话术检测": evasion_result
        }
        
        dimension_risks = {}
        dimension_ratios = {}
        for name, result in dimension_results.items():
            dimension_risks[name] = result.risk_level
            dimension_ratios[name] = result.score / result.max_score if result.max_score > 0 else 0
        
        risk_level_origin = self._calculate_risk_level_origin(
            overall_score,
            max_score,
            dimension_risks,
            dimension_ratios
        )
        
        overall_risk_level = risk_level_origin.highest_dimension_risk if risk_level_origin.is_upgraded else risk_level_origin.score_based_risk
        
        deduction_reasons = self._generate_deduction_reasons(
            sentiment_result,
            sensitive_word_result,
            response_time_result,
            problem_solved_result,
            evasion_result
        )
        
        key_sentences = self._collect_key_sentences([
            sentiment_result,
            sensitive_word_result,
            response_time_result,
            problem_solved_result,
            evasion_result
        ])
        
        improvement_suggestions = self._generate_improvement_suggestions(
            sentiment_result,
            sensitive_word_result,
            response_time_result,
            problem_solved_result,
            evasion_result
        )
        
        return QualityReport(
            conversation_id=conversation.conversation_id,
            overall_score=overall_score,
            max_score=max_score,
            risk_level=overall_risk_level,
            generated_at=datetime.now(),
            sentiment_result=sentiment_result,
            sensitive_word_result=sensitive_word_result,
            response_time_result=response_time_result,
            problem_solved_result=problem_solved_result,
            evasion_result=evasion_result,
            deduction_reasons=deduction_reasons,
            key_sentences=key_sentences,
            improvement_suggestions=improvement_suggestions,
            risk_level_origin=risk_level_origin
        )
    
    def _calculate_risk_level_origin(
        self,
        overall_score: float,
        max_score: float,
        dimension_risks: Dict[str, str],
        dimension_ratios: Dict[str, float]
    ) -> RiskLevelOrigin:
        risk_order = {
            RiskLevel.LOW: 0,
            RiskLevel.MEDIUM: 1,
            RiskLevel.HIGH: 2,
            RiskLevel.CRITICAL: 3
        }
        
        score_based_risk = self._get_risk_by_score(overall_score, max_score)
        
        highest_dimension_risk = RiskLevel.LOW
        highest_dimension_name = ""
        highest_dimension_ratio = 1.0
        
        for name, risk in dimension_risks.items():
            if risk_order[risk] > risk_order[highest_dimension_risk]:
                highest_dimension_risk = risk
                highest_dimension_name = name
                highest_dimension_ratio = dimension_ratios[name]
            elif risk_order[risk] == risk_order[highest_dimension_risk] and risk != RiskLevel.LOW:
                if dimension_ratios[name] < highest_dimension_ratio:
                    highest_dimension_ratio = dimension_ratios[name]
                    highest_dimension_name = name
        
        is_upgraded = risk_order[highest_dimension_risk] > risk_order[score_based_risk]
        
        if is_upgraded:
            upgrade_reason = f"按总分应为{score_based_risk}，但【{highest_dimension_name}】维度风险等级为{highest_dimension_risk}，已升级"
        else:
            if highest_dimension_risk == score_based_risk:
                upgrade_reason = f"按总分应为{score_based_risk}，各维度最高风险也为{highest_dimension_risk}，无需升级"
            else:
                upgrade_reason = f"按总分应为{score_based_risk}，各维度最高风险为{highest_dimension_risk}，无需升级"
        
        return RiskLevelOrigin(
            score_based_risk=score_based_risk,
            highest_dimension_risk=highest_dimension_risk,
            highest_dimension_name=highest_dimension_name,
            highest_dimension_score_ratio=highest_dimension_ratio,
            is_upgraded=is_upgraded,
            upgrade_reason=upgrade_reason,
            dimension_risks=dimension_risks.copy()
        )
    
    def _get_risk_by_score(self, score: float, max_score: float) -> str:
        score_ratio = score / max_score if max_score > 0 else 0
        
        if score_ratio >= RiskScoreThresholds.MEDIUM:
            return RiskLevel.LOW
        elif score_ratio >= RiskScoreThresholds.HIGH:
            return RiskLevel.MEDIUM
        elif score_ratio >= RiskScoreThresholds.CRITICAL:
            return RiskLevel.HIGH
        else:
            return RiskLevel.CRITICAL
    
    def _calculate_overall_score(self, results: List[Any]) -> tuple:
        total_score = 0.0
        total_max_score = 0.0
        
        for result in results:
            total_score += result.score
            total_max_score += result.max_score
        
        return round(total_score, 2), round(total_max_score, 2)
    
    def _generate_deduction_reasons(
        self,
        sentiment_result: SentimentResult,
        sensitive_word_result: SensitiveWordResult,
        response_time_result: ResponseTimeResult,
        problem_solved_result: ProblemSolvedResult,
        evasion_result: EvasionResult
    ) -> List[str]:
        reasons = []
        
        if sentiment_result.score_deduction > 0:
            reasons.append(
                f"客户情绪问题: 检测到 {len(sentiment_result.critical_sentiments)} 处负面情绪表达，扣分 {sentiment_result.score_deduction:.1f} 分"
            )
        
        if sensitive_word_result.score_deduction > 0:
            reasons.append(
                f"敏感词问题: 检测到 {len(sensitive_word_result.sensitive_words_found)} 个敏感词，扣分 {sensitive_word_result.score_deduction:.1f} 分"
            )
        
        if response_time_result.score_deduction > 0:
            reasons.append(
                f"响应及时性问题: 检测到 {response_time_result.slow_responses_count} 次慢速响应（其中 {response_time_result.critical_slow_responses_count} 次严重超时），扣分 {response_time_result.score_deduction:.1f} 分"
            )
        
        if problem_solved_result.score_deduction > 0:
            reasons.append(
                f"问题解决问题: 客户问题未得到有效解决（置信度 {problem_solved_result.confidence:.0%}），扣分 {problem_solved_result.score_deduction:.1f} 分"
            )
        
        if evasion_result.score_deduction > 0:
            reasons.append(
                f"推诿话术问题: 检测到 {evasion_result.evasion_count} 处推诿话术，扣分 {evasion_result.score_deduction:.1f} 分"
            )
        
        if not reasons:
            reasons.append("本次会话无明显扣分项，各项指标表现良好")
        
        return reasons
    
    def _collect_key_sentences(self, results: List[Any]) -> List[KeywordMatch]:
        all_sentences = []
        
        for result in results:
            if hasattr(result, 'key_sentences') and result.key_sentences:
                all_sentences.extend(result.key_sentences)
        
        seen = set()
        unique_sentences = []
        for sent in all_sentences:
            key = (sent.keyword, sent.message_index, sent.sender_type)
            if key not in seen:
                seen.add(key)
                unique_sentences.append(sent)
        
        return unique_sentences
    
    def _calculate_overall_risk_level(
        self,
        score: float,
        max_score: float,
        risk_levels: List[str]
    ) -> str:
        score_ratio = score / max_score
        
        if RiskLevel.CRITICAL in risk_levels:
            return RiskLevel.CRITICAL
        elif RiskLevel.HIGH in risk_levels:
            return RiskLevel.HIGH
        elif RiskLevel.MEDIUM in risk_levels:
            return RiskLevel.MEDIUM
        else:
            if score_ratio >= 0.9:
                return RiskLevel.LOW
            elif score_ratio >= 0.7:
                return RiskLevel.MEDIUM
            else:
                return RiskLevel.HIGH
    
    def _generate_improvement_suggestions(
        self,
        sentiment_result: SentimentResult,
        sensitive_word_result: SensitiveWordResult,
        response_time_result: ResponseTimeResult,
        problem_solved_result: ProblemSolvedResult,
        evasion_result: EvasionResult
    ) -> List[str]:
        suggestions = []
        
        if sentiment_result.risk_level in [RiskLevel.CRITICAL, RiskLevel.HIGH]:
            suggestions.append(
                "【情绪安抚】客户存在明显负面情绪，建议客服加强情绪安抚能力，使用同理心表达，主动道歉并提供解决方案"
            )
        elif sentiment_result.risk_level == RiskLevel.MEDIUM:
            suggestions.append(
                "【情绪关注】客户情绪存在波动，建议客服在对话中更加关注客户感受，及时回应情绪变化"
            )
        
        if sensitive_word_result.risk_level in [RiskLevel.CRITICAL, RiskLevel.HIGH]:
            suggestions.append(
                "【敏感词处理】对话中出现敏感词汇，建议客服及时识别并化解冲突，必要时升级处理，避免事态扩大"
            )
        
        if response_time_result.risk_level in [RiskLevel.CRITICAL, RiskLevel.HIGH]:
            avg_time = response_time_result.avg_response_time_seconds
            suggestions.append(
                f"【响应速度】平均响应时间 {avg_time:.0f} 秒，存在多次超时。建议优化响应流程，使用快捷回复，保持与客户的持续互动"
            )
        elif response_time_result.risk_level == RiskLevel.MEDIUM:
            suggestions.append(
                "【响应优化】响应速度有待提升，建议在处理复杂问题时先告知客户，避免客户长时间等待"
            )
        
        if not problem_solved_result.is_problem_solved:
            if problem_solved_result.confidence >= 0.7:
                suggestions.append(
                    "【问题解决】客户问题未得到有效解决，建议重新审视客户需求，提供具体可行的解决方案，必要时跟进处理"
                )
            else:
                suggestions.append(
                    "【问题跟进】客户问题解决情况不明确，建议主动询问客户是否满意，确认问题是否完全解决"
                )
        
        if evasion_result.risk_level in [RiskLevel.CRITICAL, RiskLevel.HIGH]:
            suggestions.append(
                "【服务态度】存在推诿话术，建议客服提升责任意识，主动承担问题，给出明确解决方案，而非推托"
            )
        elif evasion_result.risk_level == RiskLevel.MEDIUM:
            suggestions.append(
                "【沟通方式】部分话术存在推诿倾向，建议使用更积极的表达方式，如'我来帮您处理'而非'这个不归我管'"
            )
        
        if not suggestions:
            suggestions.append(
                "【优秀表现】本次会话各项指标表现良好，建议继续保持：1. 响应及时；2. 情绪安抚到位；3. 问题解决彻底；4. 服务态度专业"
            )
        
        return suggestions
    
    def format_report_text(self, report: QualityReport) -> str:
        lines = []
        
        lines.append("=" * 80)
        lines.append("                    客 服 质 检 分 析 报 告")
        lines.append("=" * 80)
        lines.append(f"会话ID: {report.conversation_id}")
        lines.append(f"生成时间: {report.generated_at.strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append("-" * 80)
        
        score_ratio = report.overall_score / report.max_score if report.max_score > 0 else 0
        lines.append(f"\n【风险等级规则】")
        lines.append(f"  - 低风险:   得分率 >= 90%")
        lines.append(f"  - 中风险:   得分率 >= 70% 且 < 90%")
        lines.append(f"  - 高风险:   得分率 >= 50% 且 < 70%")
        lines.append(f"  - 严重风险: 得分率 < 50% 或任一维度风险等级为严重")
        
        lines.append("-" * 80)
        lines.append(f"\n【整体评分汇总】")
        lines.append(f"  原始得分: {report.overall_score:.2f} 分")
        lines.append(f"  满      分: {report.max_score:.2f} 分")
        lines.append(f"  得分率:   {score_ratio:.1%}")
        lines.append(f"  最终风险等级: {report.risk_level}")
        
        if report.risk_level_origin:
            origin = report.risk_level_origin
            lines.append(f"\n【风险等级来源说明】")
            lines.append(f"  按总分计算应为: {origin.score_based_risk}")
            lines.append(f"  各维度最高风险: {origin.highest_dimension_risk} (维度: {origin.highest_dimension_name})")
            lines.append(f"  最高风险维度得分率: {origin.highest_dimension_score_ratio:.1%}")
            lines.append(f"  是否触发等级升级: {'是' if origin.is_upgraded else '否'}")
            lines.append(f"  升级原因: {origin.upgrade_reason}")
        
        lines.append("-" * 80)
        
        lines.append(f"\n【评分构成明细】")
        lines.append(f"  说明: 原始扣分为按规则计算的总扣分，有效扣分不超过该维度满分")
        lines.append(f"  {'维度':<15} {'满分':<6} {'得分':<6} {'原始扣分':<10} {'有效扣分':<10} {'得分率':<10} {'风险等级'}")
        lines.append(f"  {'-'*14} {'-'*5} {'-'*5} {'-'*9} {'-'*9} {'-'*9} {'-'*8}")
        
        total_raw_deduction = 0.0
        total_effective_deduction = 0.0
        
        def format_deduction(res):
            raw = getattr(res, 'raw_deduction', res.score_deduction)
            effective = getattr(res, 'effective_deduction', res.score_deduction)
            return raw, effective
        
        if report.sentiment_result:
            res = report.sentiment_result
            ratio = res.score / res.max_score if res.max_score > 0 else 0
            raw, effective = format_deduction(res)
            total_raw_deduction += raw
            total_effective_deduction += effective
            lines.append(f"  客户情绪{'':<9} {res.max_score:<6.0f} {res.score:<6.1f} {raw:<10.1f} {effective:<10.1f} {ratio:.1%}{'':<4} {res.risk_level}")
        
        if report.sensitive_word_result:
            res = report.sensitive_word_result
            ratio = res.score / res.max_score if res.max_score > 0 else 0
            raw, effective = format_deduction(res)
            total_raw_deduction += raw
            total_effective_deduction += effective
            lines.append(f"  敏感词检测{'':<7} {res.max_score:<6.0f} {res.score:<6.1f} {raw:<10.1f} {effective:<10.1f} {ratio:.1%}{'':<4} {res.risk_level}")
        
        if report.response_time_result:
            res = report.response_time_result
            ratio = res.score / res.max_score if res.max_score > 0 else 0
            raw, effective = format_deduction(res)
            total_raw_deduction += raw
            total_effective_deduction += effective
            lines.append(f"  响应及时性{'':<7} {res.max_score:<6.0f} {res.score:<6.1f} {raw:<10.1f} {effective:<10.1f} {ratio:.1%}{'':<4} {res.risk_level}")
        
        if report.problem_solved_result:
            res = report.problem_solved_result
            ratio = res.score / res.max_score if res.max_score > 0 else 0
            raw, effective = format_deduction(res)
            total_raw_deduction += raw
            total_effective_deduction += effective
            lines.append(f"  问题解决判断{'':<6} {res.max_score:<6.0f} {res.score:<6.1f} {raw:<10.1f} {effective:<10.1f} {ratio:.1%}{'':<4} {res.risk_level}")
        
        if report.evasion_result:
            res = report.evasion_result
            ratio = res.score / res.max_score if res.max_score > 0 else 0
            raw, effective = format_deduction(res)
            total_raw_deduction += raw
            total_effective_deduction += effective
            lines.append(f"  推诿话术检测{'':<6} {res.max_score:<6.0f} {res.score:<6.1f} {raw:<10.1f} {effective:<10.1f} {ratio:.1%}{'':<4} {res.risk_level}")
        
        lines.append(f"  {'-'*14} {'-'*5} {'-'*5} {'-'*9} {'-'*9} {'-'*9} {'-'*8}")
        lines.append(f"  合计{'':<11} {report.max_score:<6.0f} {report.overall_score:<6.1f} {total_raw_deduction:<10.1f} {total_effective_deduction:<10.1f} {score_ratio:.1%}{'':<4} {report.risk_level}")
        lines.append(f"\n  验证: 满分 - 有效扣分 = 得分")
        lines.append(f"        {report.max_score:.0f} - {total_effective_deduction:.1f} = {report.max_score - total_effective_deduction:.1f}")
        lines.append(f"        (报告中得分为: {report.overall_score:.1f})")
        lines.append("-" * 80)
        
        lines.append(f"\n【扣分原因详细说明】")
        for i, reason in enumerate(report.deduction_reasons, 1):
            lines.append(f"  {i}. {reason}")
        
        lines.append("\n" + "-" * 75)
        lines.append(f"\n【关键命中句子】")
        if report.key_sentences:
            deduction_sentences = [s for s in report.key_sentences if s.score_deduction > 0]
            if deduction_sentences:
                for i, sent in enumerate(deduction_sentences, 1):
                    sender_type = "客户" if sent.sender_type == "customer" else "客服"
                    lines.append(f"\n  【第{i}条】")
                    lines.append(f"  发言方: {sender_type}")
                    lines.append(f"  原文内容: \"{sent.message_content}\"")
                    lines.append(f"  命中原因: 检测到关键词/模式 \"{sent.keyword}\"")
                    lines.append(f"  扣 分 值: {sent.score_deduction:.1f} 分")
            else:
                lines.append("  无扣分项的关键句子")
            
            positive_sentences = [s for s in report.key_sentences if s.score_deduction == 0]
            if positive_sentences:
                lines.append(f"\n  【正面/中性关键句子】")
                for i, sent in enumerate(positive_sentences, 1):
                    sender_type = "客户" if sent.sender_type == "customer" else "客服"
                    lines.append(f"    {i}. [{sender_type}] \"{sent.message_content}\"")
        else:
            lines.append("  无关键问题句子")
        
        lines.append("\n" + "-" * 75)
        lines.append(f"\n【各维度详细分析】")
        
        if report.sentiment_result:
            res = report.sentiment_result
            lines.append(f"\n  ▶ 客户情绪分析 (权重: 25分)")
            lines.append(f"    得分: {res.score:.1f}/{res.max_score:.1f} 分")
            lines.append(f"    扣分: {res.score_deduction:.1f} 分")
            lines.append(f"    主导情绪: {res.dominant_sentiment}")
            lines.append(f"    情绪分布: 正面{res.sentiment_distribution.get('positive',0)}次, "
                          f"中性{res.sentiment_distribution.get('neutral',0)}次, "
                          f"负面{res.sentiment_distribution.get('negative',0)}次")
            if res.critical_sentiments:
                lines.append(f"    负面情绪命中:")
                for cs in res.critical_sentiments:
                    lines.append(f"      - \"{cs.message_content}\" -> 命中: \"{cs.keyword}\"")
            lines.append(f"    风险等级: {res.risk_level}")
            lines.append(f"    通过检查: {'是' if res.passed else '否'}")
        
        if report.sensitive_word_result:
            res = report.sensitive_word_result
            lines.append(f"\n  ▶ 敏感词检测 (权重: 20分)")
            lines.append(f"    得分: {res.score:.1f}/{res.max_score:.1f} 分")
            lines.append(f"    扣分: {res.score_deduction:.1f} 分")
            lines.append(f"    检测到敏感词数量: {len(res.sensitive_words_found)} 个")
            if res.sensitive_words_found:
                lines.append(f"    敏感词列表: {', '.join(res.sensitive_words_found)}")
            if res.critical_sensitive_words:
                lines.append(f"    敏感词命中详情:")
                for idx, cs in enumerate(res.critical_sensitive_words, 1):
                    sender_type = "客户" if cs.sender_type == "customer" else "客服"
                    lines.append(f"      {idx}. [{sender_type}] \"{cs.message_content}\"")
                    lines.append(f"         命中: \"{cs.keyword}\", 扣分: {cs.score_deduction:.1f}分")
            lines.append(f"    风险等级: {res.risk_level}")
            lines.append(f"    通过检查: {'是' if res.passed else '否'}")
        
        if report.response_time_result:
            res = report.response_time_result
            lines.append(f"\n  ▶ 响应及时性 (权重: 15分)")
            lines.append(f"    得分: {res.score:.1f}/{res.max_score:.1f} 分")
            lines.append(f"    扣分: {res.score_deduction:.1f} 分")
            lines.append(f"    平均响应时间: {res.avg_response_time_seconds:.1f} 秒")
            lines.append(f"    最长响应时间: {res.max_response_time_seconds:.1f} 秒")
            lines.append(f"    慢速响应次数: {res.slow_responses_count} 次（阈值: 60秒）")
            lines.append(f"    严重超时次数: {res.critical_slow_responses_count} 次（阈值: 180秒）")
            if res.key_sentences:
                lines.append(f"    超时响应详情:")
                for idx, ks in enumerate(res.key_sentences, 1):
                    lines.append(f"      {idx}. {ks.keyword}")
                    lines.append(f"         对话: {ks.message_content}")
            lines.append(f"    风险等级: {res.risk_level}")
            lines.append(f"    通过检查: {'是' if res.passed else '否'}")
        
        if report.problem_solved_result:
            res = report.problem_solved_result
            lines.append(f"\n  ▶ 问题解决判断 (权重: 25分)")
            lines.append(f"    得分: {res.score:.1f}/{res.max_score:.1f} 分")
            lines.append(f"    扣分: {res.score_deduction:.1f} 分")
            lines.append(f"    是否解决问题: {'是' if res.is_problem_solved else '否'}")
            lines.append(f"    判断置信度: {res.confidence:.0%}")
            if res.solved_indicators:
                lines.append(f"    解决问题的正面信号:")
                for si in res.solved_indicators:
                    sender_type = "客户" if si.sender_type == "customer" else "客服"
                    lines.append(f"      - [{sender_type}] \"{si.message_content}\" -> 命中: \"{si.keyword}\"")
            if res.unsolved_indicators:
                lines.append(f"    未解决问题的负面信号:")
                for ui in res.unsolved_indicators:
                    sender_type = "客户" if ui.sender_type == "customer" else "客服"
                    lines.append(f"      - [{sender_type}] \"{ui.message_content}\" -> 命中: \"{ui.keyword}\"")
            lines.append(f"    风险等级: {res.risk_level}")
            lines.append(f"    通过检查: {'是' if res.passed else '否'}")
        
        if report.evasion_result:
            res = report.evasion_result
            lines.append(f"\n  ▶ 推诿话术检测 (权重: 15分)")
            lines.append(f"    得分: {res.score:.1f}/{res.max_score:.1f} 分")
            lines.append(f"    扣分: {res.score_deduction:.1f} 分")
            lines.append(f"    检测到推诿话术: {res.evasion_count} 处")
            if res.evasion_phrases:
                lines.append(f"    推诿话术详情:")
                for idx, ep in enumerate(res.evasion_phrases, 1):
                    lines.append(f"      {idx}. 原文: \"{ep.message_content}\"")
                    lines.append(f"          命中推诿模式: \"{ep.keyword}\"")
                    lines.append(f"          扣分: {ep.score_deduction:.1f}分")
            lines.append(f"    风险等级: {res.risk_level}")
            lines.append(f"    通过检查: {'是' if res.passed else '否'}")
        
        lines.append("\n" + "-" * 75)
        lines.append(f"\n【改进建议】")
        for i, suggestion in enumerate(report.improvement_suggestions, 1):
            lines.append(f"  {i}. {suggestion}")
        
        lines.append("\n" + "=" * 75)
        lines.append("                              报告结束")
        lines.append("=" * 75)
        
        return "\n".join(lines)
    
    def format_report_json(self, report: QualityReport) -> str:
        return json.dumps(report.to_dict(), ensure_ascii=False, indent=2)
