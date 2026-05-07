class AnalysisWeights:
    SENTIMENT = 0.25
    SENSITIVE_WORDS = 0.20
    RESPONSE_TIME = 0.15
    PROBLEM_SOLVED = 0.25
    EVASION = 0.15


class Thresholds:
    SLOW_RESPONSE_SECONDS = 60
    CRITICAL_SLOW_RESPONSE_SECONDS = 180
    SENSITIVE_WORD_SCORE_DEDUCTION = 5.0
    EVASION_SCORE_DEDUCTION = 3.0
    NEGATIVE_SENTIMENT_SCORE_DEDUCTION = 2.0
    SLOW_RESPONSE_SCORE_DEDUCTION = 1.0
    CRITICAL_SLOW_RESPONSE_SCORE_DEDUCTION = 3.0


class Keywords:
    NEGATIVE_EMOTION = [
        "生气", "愤怒", "恼火", "不满", "失望", "难过", "伤心", "郁闷",
        "烦躁", "无语", "崩溃", "无语了", "什么东西", "垃圾", "太差了",
        "糟糕", "不满意", "不高兴", "烦", "气人", "可恶", "讨厌",
        "退款", "退货", "投诉", "举报", "赔偿", "道歉", "对不起",
        "根本不行", "完全没用", "没有用", "没效果", "骗人", "忽悠"
    ]
    
    POSITIVE_EMOTION = [
        "谢谢", "感谢", "太好了", "很棒", "满意", "满意的", "没问题",
        "可以", "好的", "没问题", "很满意", "不错", "挺好", "优秀",
        "太棒了", "完美", "解决了", "处理好了", "感谢您", "多谢"
    ]
    
    SENSITIVE_WORDS = [
        "滚", "傻逼", "脑残", "垃圾", "去死", "废物", "没用", "骗子",
        "坑爹", "套路", "诈骗", "欺诈", "虚假", "假的", "伪劣",
        "恐吓", "威胁", "勒索", "敲诈", "黑店", "黑平台", "投诉",
        "举报", "媒体", "曝光", "315", "消协", "工商局", "起诉",
        "律师", "法院", "法律", "维权", "索赔", "赔偿", "十倍赔偿",
        "假一赔十", "退一赔三", "霸王条款", "强制消费", "欺骗消费者"
    ]
    
    PROBLEM_SOLVED_POSITIVE = [
        "解决了", "处理好了", "已经处理", "已解决", "问题解决",
        "可以了", "没问题了", "搞定了", "成功了", "恢复了",
        "退款成功", "已退款", "已退货", "已补发", "已补偿",
        "感谢", "谢谢", "满意", "很好", "不错"
    ]
    
    PROBLEM_SOLVED_NEGATIVE = [
        "没解决", "没有解决", "还是不行", "依然有问题", "没有用",
        "没效果", "还是一样", "问题依旧", "没有处理", "不给解决",
        "拒绝", "不同意", "不退款", "不退货", "不补偿",
        "再等等", "还在处理", "需要时间", "请耐心等待"
    ]
    
    EVASION_PHRASES = [
        "这个我不太清楚", "这个我不知道", "这个不是我负责的",
        "这个需要问领导", "这个要问上级", "这个要等通知",
        "这个没办法", "这个我们做不了", "这个规定就是这样",
        "这个是公司规定", "这个我们也没办法", "这个解决不了",
        "这个超出我的权限", "这个不在我的职责范围内",
        "这个需要其他部门处理", "这个不归我管", "这个我管不了",
        "你找别人吧", "你去问别人", "这个你要联系客服",
        "这个你要联系售后", "这个你要联系技术", "这个要走流程",
        "这个流程就是这样的", "这个需要审批", "这个需要审核",
        "这个需要时间", "这个要等", "这个急不来",
        "这个我们会处理的", "这个会有人联系你的", "请耐心等待",
        "稍后给您回复", "请您等待", "请您等候"
    ]


class RiskLevel:
    CRITICAL = "严重"
    HIGH = "高"
    MEDIUM = "中"
    LOW = "低"


class RiskScoreThresholds:
    CRITICAL = 0.5
    HIGH = 0.7
    MEDIUM = 0.9


class RiskLevelRules:
    LOW_SCORE_THRESHOLD = 90.0
    MEDIUM_SCORE_THRESHOLD = 70.0
    HIGH_SCORE_THRESHOLD = 50.0
    
    @staticmethod
    def get_risk_level_by_score(score: float, max_score: float) -> str:
        score_ratio = score / max_score if max_score > 0 else 0
        
        if score_ratio >= RiskScoreThresholds.MEDIUM:
            return RiskLevel.LOW
        elif score_ratio >= RiskScoreThresholds.HIGH:
            return RiskLevel.MEDIUM
        elif score_ratio >= RiskScoreThresholds.CRITICAL:
            return RiskLevel.HIGH
        else:
            return RiskLevel.CRITICAL
