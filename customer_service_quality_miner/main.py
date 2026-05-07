#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
客服质检分析工具 - 验证脚本
包含5个标准测试会话用于验证评分口径和规则命中
"""

from datetime import datetime, timedelta
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from models.message import Message, SenderType
from models.conversation import Conversation
from core.quality_miner import QualityMiner


def create_excellent_conversation() -> Conversation:
    """
    测试会话1: 优秀会话
    特征:
    - 响应及时 (平均<30秒)
    - 客户情绪正面 (有感谢、满意等)
    - 问题明确解决
    - 无敏感词
    - 无推诿话术
    """
    conv_id = "TEST_001_EXCELLENT"
    base_time = datetime(2026, 5, 4, 10, 0, 0)
    
    messages = [
        Message(
            message_id=f"{conv_id}_001",
            conversation_id=conv_id,
            sender_type=SenderType.CUSTOMER,
            sender_name="张小明",
            content="您好，我想查一下我的积分什么时候能到账？",
            timestamp=base_time,
            sequence=0
        ),
        Message(
            message_id=f"{conv_id}_002",
            conversation_id=conv_id,
            sender_type=SenderType.AGENT,
            sender_name="客服小莉",
            content="您好张小明！很高兴为您服务。请您提供一下会员手机号，我马上帮您查询积分情况。",
            timestamp=base_time + timedelta(seconds=18),
            sequence=1
        ),
        Message(
            message_id=f"{conv_id}_003",
            conversation_id=conv_id,
            sender_type=SenderType.CUSTOMER,
            sender_name="张小明",
            content="手机号是13800138000，上周五在你们店消费了500多，说有积分的。",
            timestamp=base_time + timedelta(seconds=35),
            sequence=2
        ),
        Message(
            message_id=f"{conv_id}_004",
            conversation_id=conv_id,
            sender_type=SenderType.AGENT,
            sender_name="客服小莉",
            content="好的，我正在为您查询积分记录，请稍等...",
            timestamp=base_time + timedelta(seconds=48),
            sequence=3
        ),
        Message(
            message_id=f"{conv_id}_005",
            conversation_id=conv_id,
            sender_type=SenderType.AGENT,
            sender_name="客服小莉",
            content="查询到啦！您上周五（4月28日）的消费确实产生了520积分，这笔积分已经在今天上午9:30成功入账到您的会员账户了。您现在可以在会员中心查看到积分余额。",
            timestamp=base_time + timedelta(seconds=75),
            sequence=4
        ),
        Message(
            message_id=f"{conv_id}_006",
            conversation_id=conv_id,
            sender_type=SenderType.CUSTOMER,
            sender_name="张小明",
            content="太好了，谢谢你们！我刚才还担心积分没到呢，这下放心了。",
            timestamp=base_time + timedelta(seconds=95),
            sequence=5
        ),
        Message(
            message_id=f"{conv_id}_007",
            conversation_id=conv_id,
            sender_type=SenderType.AGENT,
            sender_name="客服小莉",
            content="不客气呢！如果后续有任何问题，欢迎随时联系我们。祝您生活愉快，记得给个五星好评哦~",
            timestamp=base_time + timedelta(seconds=110),
            sequence=6
        ),
        Message(
            message_id=f"{conv_id}_008",
            conversation_id=conv_id,
            sender_type=SenderType.CUSTOMER,
            sender_name="张小明",
            content="好的，满意的，没问题。",
            timestamp=base_time + timedelta(seconds=125),
            sequence=7
        )
    ]
    
    return Conversation(
        conversation_id=conv_id,
        messages=messages,
        session_start=base_time,
        session_end=base_time + timedelta(seconds=135),
        customer_id="CUST_1001",
        agent_id="AGENT_001",
        channel="在线客服"
    )


def create_sensitive_words_conversation() -> Conversation:
    """
    测试会话2: 敏感词投诉会话
    特征:
    - 客户情绪负面 (生气、不满)
    - 出现多个敏感词: 投诉、举报、曝光、消协、霸王条款
    - 响应基本及时
    - 问题未解决
    - 客服无明显推诿
    """
    conv_id = "TEST_002_SENSITIVE"
    base_time = datetime(2026, 5, 4, 14, 30, 0)
    
    messages = [
        Message(
            message_id=f"{conv_id}_001",
            conversation_id=conv_id,
            sender_type=SenderType.CUSTOMER,
            sender_name="李女士",
            content="你们这是什么垃圾服务？我要投诉！",
            timestamp=base_time,
            sequence=0
        ),
        Message(
            message_id=f"{conv_id}_002",
            conversation_id=conv_id,
            sender_type=SenderType.AGENT,
            sender_name="客服小张",
            content="您好，非常抱歉让您感到不满。请问具体发生了什么事情呢？",
            timestamp=base_time + timedelta(seconds=35),
            sequence=1
        ),
        Message(
            message_id=f"{conv_id}_003",
            conversation_id=conv_id,
            sender_type=SenderType.CUSTOMER,
            sender_name="李女士",
            content="我昨天买的那个套餐，根本就是骗人的！宣传说免费用三个月，结果今天就收到短信说要收费了。这不是霸王条款吗？",
            timestamp=base_time + timedelta(seconds=55),
            sequence=2
        ),
        Message(
            message_id=f"{conv_id}_004",
            conversation_id=conv_id,
            sender_type=SenderType.AGENT,
            sender_name="客服小张",
            content="非常抱歉给您带来困扰。请您提供一下订单号，我帮您核实一下套餐情况。",
            timestamp=base_time + timedelta(seconds=75),
            sequence=3
        ),
        Message(
            message_id=f"{conv_id}_005",
            conversation_id=conv_id,
            sender_type=SenderType.CUSTOMER,
            sender_name="李女士",
            content="订单号DD202605039999。我告诉你们，如果不给我一个满意的答复，我就要去消协举报，还要找媒体曝光你们的虚假宣传！",
            timestamp=base_time + timedelta(seconds=100),
            sequence=4
        ),
        Message(
            message_id=f"{conv_id}_006",
            conversation_id=conv_id,
            sender_type=SenderType.AGENT,
            sender_name="客服小张",
            content="非常理解您的心情，我们一定会认真处理您的问题。请您稍等，我马上查询您的订单。",
            timestamp=base_time + timedelta(seconds=125),
            sequence=5
        ),
        Message(
            message_id=f"{conv_id}_007",
            conversation_id=conv_id,
            sender_type=SenderType.CUSTOMER,
            sender_name="李女士",
            content="别跟我说稍等！我已经等了一天了，你们就是在推托！我要维权到底！",
            timestamp=base_time + timedelta(seconds=145),
            sequence=6
        )
    ]
    
    return Conversation(
        conversation_id=conv_id,
        messages=messages,
        session_start=base_time,
        session_end=base_time + timedelta(seconds=160),
        customer_id="CUST_2002",
        agent_id="AGENT_002",
        channel="在线客服"
    )


def create_slow_response_conversation() -> Conversation:
    """
    测试会话3: 响应超时会话
    特征:
    - 多次响应超时 (>60秒)
    - 有一次严重超时 (>180秒)
    - 客户情绪逐渐不耐烦
    - 最终问题未明确解决
    - 无明显推诿话术
    """
    conv_id = "TEST_003_SLOW_RESPONSE"
    base_time = datetime(2026, 5, 4, 16, 0, 0)
    
    messages = [
        Message(
            message_id=f"{conv_id}_001",
            conversation_id=conv_id,
            sender_type=SenderType.CUSTOMER,
            sender_name="王先生",
            content="您好，有人在吗？我想咨询一下退款的事情。",
            timestamp=base_time,
            sequence=0
        ),
        Message(
            message_id=f"{conv_id}_002",
            conversation_id=conv_id,
            sender_type=SenderType.AGENT,
            sender_name="客服小陈",
            content="您好，请问有什么可以帮您的？",
            timestamp=base_time + timedelta(seconds=95),
            sequence=1
        ),
        Message(
            message_id=f"{conv_id}_003",
            conversation_id=conv_id,
            sender_type=SenderType.CUSTOMER,
            sender_name="王先生",
            content="怎么这么久才回复？我要申请退货退款，订单号DD202605021234。",
            timestamp=base_time + timedelta(seconds=115),
            sequence=2
        ),
        Message(
            message_id=f"{conv_id}_004",
            conversation_id=conv_id,
            sender_type=SenderType.AGENT,
            sender_name="客服小陈",
            content="好的，我帮您查看一下订单情况。",
            timestamp=base_time + timedelta(seconds=220),
            sequence=3
        ),
        Message(
            message_id=f"{conv_id}_005",
            conversation_id=conv_id,
            sender_type=SenderType.CUSTOMER,
            sender_name="王先生",
            content="人呢？怎么又没消息了？你们这客服效率也太低了吧！",
            timestamp=base_time + timedelta(seconds=280),
            sequence=4
        ),
        Message(
            message_id=f"{conv_id}_006",
            conversation_id=conv_id,
            sender_type=SenderType.AGENT,
            sender_name="客服小陈",
            content="非常抱歉，系统有点慢。您的订单我已经看到了，可以申请退货退款。您需要先寄回商品，收到后7个工作日内退款。",
            timestamp=base_time + timedelta(seconds=350),
            sequence=5
        ),
        Message(
            message_id=f"{conv_id}_007",
            conversation_id=conv_id,
            sender_type=SenderType.CUSTOMER,
            sender_name="王先生",
            content="寄回去邮费谁出？还有为什么要等7个工作日？",
            timestamp=base_time + timedelta(seconds=370),
            sequence=6
        ),
        Message(
            message_id=f"{conv_id}_008",
            conversation_id=conv_id,
            sender_type=SenderType.AGENT,
            sender_name="客服小陈",
            content="这个需要看具体情况，邮费的话如果是质量问题我们承担，如果是个人原因您承担。退款流程就是这样规定的。",
            timestamp=base_time + timedelta(seconds=500),
            sequence=7
        )
    ]
    
    return Conversation(
        conversation_id=conv_id,
        messages=messages,
        session_start=base_time,
        session_end=base_time + timedelta(seconds=520),
        customer_id="CUST_3003",
        agent_id="AGENT_003",
        channel="在线客服"
    )


def create_evasion_unsolved_conversation() -> Conversation:
    """
    测试会话4: 推诿未解决会话
    特征:
    - 客服使用推诿话术: "不清楚"、"不归我管"、"要走流程"、"请耐心等待"
    - 问题明确未解决
    - 客户情绪负面
    - 响应基本及时
    - 无严重敏感词
    """
    conv_id = "TEST_004_EVASION"
    base_time = datetime(2026, 5, 4, 11, 0, 0)
    
    messages = [
        Message(
            message_id=f"{conv_id}_001",
            conversation_id=conv_id,
            sender_type=SenderType.CUSTOMER,
            sender_name="赵先生",
            content="您好，我之前申请的优惠券补发什么时候能到？",
            timestamp=base_time,
            sequence=0
        ),
        Message(
            message_id=f"{conv_id}_002",
            conversation_id=conv_id,
            sender_type=SenderType.AGENT,
            sender_name="客服小刘",
            content="这个我不太清楚，优惠券的问题可能是其他部门负责的。",
            timestamp=base_time + timedelta(seconds=25),
            sequence=1
        ),
        Message(
            message_id=f"{conv_id}_003",
            conversation_id=conv_id,
            sender_type=SenderType.CUSTOMER,
            sender_name="赵先生",
            content="那你帮我问问啊，你们客服不是应该解决问题的吗？",
            timestamp=base_time + timedelta(seconds=45),
            sequence=2
        ),
        Message(
            message_id=f"{conv_id}_004",
            conversation_id=conv_id,
            sender_type=SenderType.AGENT,
            sender_name="客服小刘",
            content="这个不在我的职责范围内，我没办法直接查询优惠券的问题。你要联系的话需要打400电话找专门的客服。",
            timestamp=base_time + timedelta(seconds=65),
            sequence=3
        ),
        Message(
            message_id=f"{conv_id}_005",
            conversation_id=conv_id,
            sender_type=SenderType.CUSTOMER,
            sender_name="赵先生",
            content="你们这是什么意思？我在你们平台消费，遇到问题就推来推去？",
            timestamp=base_time + timedelta(seconds=85),
            sequence=4
        ),
        Message(
            message_id=f"{conv_id}_006",
            conversation_id=conv_id,
            sender_type=SenderType.AGENT,
            sender_name="客服小刘",
            content="这个规定就是这样的，我们也没办法。要不你先打400电话问问，或者请耐心等待一下，也许过几天就自动到账了。",
            timestamp=base_time + timedelta(seconds=110),
            sequence=5
        ),
        Message(
            message_id=f"{conv_id}_007",
            conversation_id=conv_id,
            sender_type=SenderType.CUSTOMER,
            sender_name="赵先生",
            content="太让人生气了！这就是你们的服务态度？",
            timestamp=base_time + timedelta(seconds=130),
            sequence=6
        ),
        Message(
            message_id=f"{conv_id}_008",
            conversation_id=conv_id,
            sender_type=SenderType.AGENT,
            sender_name="客服小刘",
            content="这个我理解您的心情，但这个要走流程，您要是着急的话可以再打400咨询一下。",
            timestamp=base_time + timedelta(seconds=155),
            sequence=7
        )
    ]
    
    return Conversation(
        conversation_id=conv_id,
        messages=messages,
        session_start=base_time,
        session_end=base_time + timedelta(seconds=170),
        customer_id="CUST_4004",
        agent_id="AGENT_004",
        channel="在线客服"
    )


def create_mixed_high_risk_conversation() -> Conversation:
    """
    测试会话5: 混合高风险会话
    特征:
    - 客户情绪极度负面
    - 多个敏感词: 投诉、举报、曝光、消协、法律
    - 响应严重超时
    - 大量推诿话术
    - 问题完全未解决
    - 综合风险等级: 严重
    """
    conv_id = "TEST_005_MIXED_HIGH_RISK"
    base_time = datetime(2026, 5, 4, 15, 0, 0)
    
    messages = [
        Message(
            message_id=f"{conv_id}_001",
            conversation_id=conv_id,
            sender_type=SenderType.CUSTOMER,
            sender_name="孙女士",
            content="客服在吗？我要投诉！你们这是什么垃圾产品？",
            timestamp=base_time,
            sequence=0
        ),
        Message(
            message_id=f"{conv_id}_002",
            conversation_id=conv_id,
            sender_type=SenderType.AGENT,
            sender_name="客服小周",
            content="您好，请问有什么可以帮您？",
            timestamp=base_time + timedelta(seconds=200),
            sequence=1
        ),
        Message(
            message_id=f"{conv_id}_003",
            conversation_id=conv_id,
            sender_type=SenderType.CUSTOMER,
            sender_name="孙女士",
            content="怎么才回复？！我买的那个净水器，刚用三天就漏水了，把我家地板都泡坏了！你们这不是骗人吗？我要求赔偿！",
            timestamp=base_time + timedelta(seconds=220),
            sequence=2
        ),
        Message(
            message_id=f"{conv_id}_004",
            conversation_id=conv_id,
            sender_type=SenderType.AGENT,
            sender_name="客服小周",
            content="这个我不太清楚，质量问题可能需要联系售后部门。",
            timestamp=base_time + timedelta(seconds=400),
            sequence=3
        ),
        Message(
            message_id=f"{conv_id}_005",
            conversation_id=conv_id,
            sender_type=SenderType.CUSTOMER,
            sender_name="孙女士",
            content="什么叫不清楚？你们客服不就是解决问题的吗？我告诉你们，如果不给我一个说法，我就去消协举报，找媒体曝光，还要走法律程序起诉你们！",
            timestamp=base_time + timedelta(seconds=425),
            sequence=4
        ),
        Message(
            message_id=f"{conv_id}_006",
            conversation_id=conv_id,
            sender_type=SenderType.AGENT,
            sender_name="客服小周",
            content="这个不在我的职责范围内，我没办法处理赔偿的事情。这个要走流程，你要联系售后的话需要打专门的电话，或者请耐心等待一下。",
            timestamp=base_time + timedelta(seconds=600),
            sequence=5
        ),
        Message(
            message_id=f"{conv_id}_007",
            conversation_id=conv_id,
            sender_type=SenderType.CUSTOMER,
            sender_name="孙女士",
            content="太过分了！你们这是霸王条款！我要维权到底！你们就等着被投诉吧！",
            timestamp=base_time + timedelta(seconds=625),
            sequence=6
        ),
        Message(
            message_id=f"{conv_id}_008",
            conversation_id=conv_id,
            sender_type=SenderType.AGENT,
            sender_name="客服小周",
            content="这个规定就是这样的，我们也没办法。你愿意投诉就投诉吧。",
            timestamp=base_time + timedelta(seconds=750),
            sequence=7
        ),
        Message(
            message_id=f"{conv_id}_009",
            conversation_id=conv_id,
            sender_type=SenderType.CUSTOMER,
            sender_name="孙女士",
            content="什么态度？！我对你们的服务非常不满意！我要让所有人都知道你们的所作所为！",
            timestamp=base_time + timedelta(seconds=770),
            sequence=8
        )
    ]
    
    return Conversation(
        conversation_id=conv_id,
        messages=messages,
        session_start=base_time,
        session_end=base_time + timedelta(seconds=790),
        customer_id="CUST_5005",
        agent_id="AGENT_005",
        channel="在线客服"
    )


def run_verification():
    """运行验证脚本，对5个标准测试会话进行分析"""
    
    print("\n" + "=" * 80)
    print("                    客 服 质 检 分 析 工 具 - 验 证 报 告")
    print("=" * 80)
    print(f"\n验证时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"测试会话数量: 5个")
    print("\n【评分口径说明】")
    print("  总分: 100分制")
    print("  各维度权重:")
    print("    - 客户情绪: 25分")
    print("    - 敏感词检测: 20分")
    print("    - 响应及时性: 15分")
    print("    - 问题解决判断: 25分")
    print("    - 推诿话术检测: 15分")
    print("\n【扣分规则】")
    print("  - 负面情绪: 每次扣2分")
    print("  - 敏感词: 客户说的扣5分，客服说的扣2.5分")
    print("  - 响应超时(>60秒): 每次扣1分")
    print("  - 严重超时(>180秒): 每次扣3分")
    print("  - 问题未解决: 按置信度扣分(最多扣25分)")
    print("  - 推诿话术: 每次扣3分")
    
    miner = QualityMiner()
    
    test_cases = [
        ("【测试会话1】优秀会话", create_excellent_conversation, 
         "预期: 满分100分，风险等级低，无扣分"),
        ("【测试会话2】敏感词投诉会话", create_sensitive_words_conversation,
         "预期: 敏感词严重扣分，风险等级高/严重，客户情绪负面"),
        ("【测试会话3】响应超时会话", create_slow_response_conversation,
         "预期: 响应及时性严重扣分，多次超时，风险等级高"),
        ("【测试会话4】推诿未解决会话", create_evasion_unsolved_conversation,
         "预期: 推诿话术扣分，问题未解决扣分，风险等级高"),
        ("【测试会话5】混合高风险会话", create_mixed_high_risk_conversation,
         "预期: 所有维度均严重扣分，风险等级严重，总分低")
    ]
    
    results_summary = []
    
    for name, conv_creator, description in test_cases:
        print("\n" + "=" * 80)
        print(f"\n{name}")
        print(f"描述: {description}")
        print("-" * 80)
        
        conversation = conv_creator()
        report = miner.analyze_conversation(conversation)
        
        print(miner.format_report_text(report))
        
        origin = report.risk_level_origin
        
        dimension_details = {}
        if report.sentiment_result:
            res = report.sentiment_result
            dimension_details["客户情绪"] = {
                "score": res.score,
                "max_score": res.max_score,
                "ratio": res.score / res.max_score if res.max_score > 0 else 0,
                "risk_level": res.risk_level,
                "risk_source": getattr(res, 'risk_source', '分数触发'),
                "trigger_rule": getattr(res, 'trigger_rule', ''),
                "trigger_sentences": getattr(res, 'trigger_sentences', [])
            }
        
        if report.sensitive_word_result:
            res = report.sensitive_word_result
            dimension_details["敏感词检测"] = {
                "score": res.score,
                "max_score": res.max_score,
                "ratio": res.score / res.max_score if res.max_score > 0 else 0,
                "risk_level": res.risk_level,
                "risk_source": getattr(res, 'risk_source', '分数触发'),
                "trigger_rule": getattr(res, 'trigger_rule', ''),
                "trigger_sentences": getattr(res, 'trigger_sentences', [])
            }
        
        if report.response_time_result:
            res = report.response_time_result
            dimension_details["响应及时性"] = {
                "score": res.score,
                "max_score": res.max_score,
                "ratio": res.score / res.max_score if res.max_score > 0 else 0,
                "risk_level": res.risk_level,
                "risk_source": getattr(res, 'risk_source', '分数触发'),
                "trigger_rule": getattr(res, 'trigger_rule', ''),
                "trigger_sentences": getattr(res, 'trigger_sentences', [])
            }
        
        if report.problem_solved_result:
            res = report.problem_solved_result
            dimension_details["问题解决判断"] = {
                "score": res.score,
                "max_score": res.max_score,
                "ratio": res.score / res.max_score if res.max_score > 0 else 0,
                "risk_level": res.risk_level,
                "risk_source": getattr(res, 'risk_source', '分数触发'),
                "trigger_rule": getattr(res, 'trigger_rule', ''),
                "trigger_sentences": getattr(res, 'trigger_sentences', [])
            }
        
        if report.evasion_result:
            res = report.evasion_result
            dimension_details["推诿话术检测"] = {
                "score": res.score,
                "max_score": res.max_score,
                "ratio": res.score / res.max_score if res.max_score > 0 else 0,
                "risk_level": res.risk_level,
                "risk_source": getattr(res, 'risk_source', '分数触发'),
                "trigger_rule": getattr(res, 'trigger_rule', ''),
                "trigger_sentences": getattr(res, 'trigger_sentences', [])
            }
        
        highest_dimension = origin.highest_dimension_name if origin else ""
        highest_dimension_detail = dimension_details.get(highest_dimension, {})
        
        results_summary.append({
            "name": name,
            "score": report.overall_score,
            "max_score": report.max_score,
            "ratio": report.overall_score / report.max_score if report.max_score > 0 else 0,
            "risk_level": report.risk_level,
            "score_based_risk": origin.score_based_risk if origin else report.risk_level,
            "highest_dimension": highest_dimension,
            "highest_dimension_risk": origin.highest_dimension_risk if origin else report.risk_level,
            "highest_dimension_ratio": highest_dimension_detail.get('ratio', 0),
            "highest_dimension_source": highest_dimension_detail.get('risk_source', '分数触发'),
            "highest_dimension_rule": highest_dimension_detail.get('trigger_rule', ''),
            "highest_dimension_sentences": highest_dimension_detail.get('trigger_sentences', []),
            "is_upgraded": origin.is_upgraded if origin else False,
            "upgrade_reason": origin.upgrade_reason if origin else "",
            "dimension_details": dimension_details
        })
    
    print("\n" + "=" * 120)
    print("                                          测 试 结 果 汇 总")
    print("=" * 120)
    
    print(f"\n{'测试会话':<22} {'得分':<8} {'得分率':<10} {'按总分风险':<10} {'最终风险':<10} {'是否升级':<8} {'最高风险维度':<12} {'维度风险来源':<10}")
    print("-" * 115)
    for result in results_summary:
        upgraded = "是" if result['is_upgraded'] else "否"
        print(f"{result['name']:<22} {result['score']:<8.2f} {result['ratio']:<10.1%} "
              f"{result['score_based_risk']:<10} {result['risk_level']:<10} "
              f"{upgraded:<8} {result['highest_dimension']:<12} {result['highest_dimension_source']:<10}")
    
    print(f"\n{'='*120}")
    print("                                      等 级 来 源 详 细 说 明")
    print("=" * 120)
    for result in results_summary:
        print(f"\n【{result['name']}】")
        print(f"  {'='*60}")
        print(f"  总分: {result['score']:.2f}分 ({result['ratio']:.1%})")
        print(f"  按总分计算应为: {result['score_based_risk']}")
        print(f"  最终风险等级: {result['risk_level']}")
        print(f"  是否触发等级升级: {'是' if result['is_upgraded'] else '否'}")
        print(f"  升级原因: {result['upgrade_reason']}")
        
        if result['highest_dimension']:
            print(f"\n  【最高风险维度详情】")
            print(f"    维度名称: {result['highest_dimension']}")
            print(f"    维度得分率: {result['highest_dimension_ratio']:.1%}")
            print(f"    维度风险等级: {result['highest_dimension_risk']}")
            print(f"    维度风险来源: {result['highest_dimension_source']}")
            print(f"    触发规则: {result['highest_dimension_rule']}")
            
            if result['highest_dimension_sentences']:
                print(f"\n    触发句子:")
                for idx, sent in enumerate(result['highest_dimension_sentences'], 1):
                    sender = "客户" if sent.sender_type == "customer" else "客服"
                    print(f"      {idx}. [{sender}] \"{sent.message_content}\"")
                    if sent.keyword:
                        print(f"         命中关键词: \"{sent.keyword}\"")
    
    print("\n" + "=" * 80)
    print("                            验 证 完 成")
    print("=" * 80)
    print("\n关键验证点:")
    print("  1. 总分口径统一为100分制（25+20+15+25+15）")
    print("  2. 每个维度显示: 满分、得分、扣分、得分率、风险等级")
    print("  3. 关键命中句子显示: 原文内容、命中关键词/模式、扣分值")
    print("  4. 5个测试会话覆盖: 优秀、敏感词、超时、推诿、混合高风险")
    
    return results_summary


if __name__ == "__main__":
    run_verification()
