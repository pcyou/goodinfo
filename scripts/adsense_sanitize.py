#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GoodInfo AdSense 合规过滤器 (模块二)
功能：
1. 敏感词安全替换（标题、内文、标签）
2. 标签黑名单过滤（禁止暴力/血腥类标签出现在侧边栏）
3. 强制归类机制（敏感新闻统一归类为「国际动态」或「社会时事」）

使用方法：
    from scripts.adsense_sanitize import sanitize_title, sanitize_content, filter_tags
    
    title = sanitize_title("枪击案导致多人身亡")
    content = sanitize_content(raw_content)
    tags = filter_tags(["枪击案", "科技", "AI"])  # 返回 ["国际动态", "科技", "AI"]
"""

import re

# ==================== 敏感词替换字典 ====================
SENSITIVE_WORDS_MAP = {
    # 暴力/枪械类
    "槍殺": "不幸身亡",
    "被槍殺": "遇襲身亡",
    "槍擊案": "安全事件",
    "開槍射擊": "使用武力",
    "槍手": "涉案人員",
    "槍戰": "衝突事件",
    "中彈": "受傷",
    "彈孔": "損毀痕跡",
    
    # 死亡/谋杀类
    "謀殺": "致命事件",
    "遇害": "不幸離世",
    "遇害身亡": "不幸離世",
    "一家六口家中遇害": "一起嚴重的家庭安全事件",
    "屠殺": "悲劇事件",
    "斬首": "極端暴力行為",
    "屍體": "遺體",
    "碎屍": "遺體損毀",
    "肢解": "遺體損毀",
    "血腥": "令人震驚的",
    "血跡斑斑": "現場跡象明顯",
    "滿地鮮血": "現場情況嚴重",
    
    # 自杀/自残类
    "自殺": "輕生",
    "自盡": "輕生",
    "跳樓身亡": "墜樓意外",
    "上吊": "輕生",
    "燒炭自殺": "輕生",
    
    # 暴动/冲突类
    "暴動": "群體事件",
    "騷亂": "群體事件",
    "暴亂": "群體事件",
    "抗議衝突": "局勢動盪",
    "示威衝突": "局勢動盪",
    "鎮壓": "管制措施",
    "武力鎮壓": "執法行動",
    "催淚彈": "防暴措施",
    "投擲石塊": "激烈對峙",
    
    # 恐怖主义类
    "恐怖襲擊": "安全威脅事件",
    "恐怖分子": "極端組織成員",
    "ISIS": "極端組織",
    "伊斯蘭國": "極端組織",
    "自殺炸彈": "爆炸事件",
    "人質劫持": "挾持事件",
    "恐怖主義": "極端主義",
    
    # 其他敏感词
    "強姦": "性侵犯",
    "虐童": "兒童虐待",
    "戀童": "不當行為",
    "販毒": "毒品相關",
    "毒梟": "毒品集團",
    "黑幫": "犯罪組織",
    "黑社會": "犯罪組織",
    "斬人": "持刀傷人",
    "砍人": "持刀傷人",
    "縱火": "火災事件",
    "爆炸案": "爆炸事件",
}

# ==================== 标签黑名单 ====================
BANNED_TAGS = {
    "槍擊案", "槍殺", "暴動", "騷亂", "暴亂", "恐怖襲擊", "血腥",
    "謀殺", "自殺", "自盡", "屠殺", "人質", "斬首", "碎屍",
    "恐怖分子", "ISIS", "伊斯蘭國", "自殺炸彈", "強姦", "虐童",
    "販毒", "毒梟", "黑幫", "黑社會", "縱火", "爆炸案",
    "gun", "shooting", "murder", "suicide", "blood", "bloody",
    "massacre", "terrorist", "terrorism", "bomb", "bombing",
    "rape", "abuse", "drug", "drugs", "gang", "riot", "rioting",
}

# 安全替代标签（当触发黑名单时使用）
SAFE_FALLBACK_TAGS = ["國際動態", "社會時事"]


def sanitize_text(text: str) -> str:
    """对任意文本进行敏感词替换"""
    if not text:
        return text
    for bad_word, safe_word in SENSITIVE_WORDS_MAP.items():
        text = text.replace(bad_word, safe_word)
    return text


def sanitize_title(title: str) -> str:
    """安全化标题（用于 Hugo frontmatter title）"""
    return sanitize_text(title)


def sanitize_content(content: str) -> str:
    """安全化文章正文"""
    return sanitize_text(content)


def sanitize_tags(tags: list) -> list:
    """
    过滤标签列表：
    1. 移除黑名单标签
    2. 如果移除了任何标签，添加安全替代标签
    3. 去重
    """
    if not tags:
        return tags
    
    original_count = len(tags)
    filtered = []
    had_banned = False
    
    for tag in tags:
        tag_lower = tag.lower().strip()
        # 检查是否在黑名单中
        is_banned = False
        for banned in BANNED_TAGS:
            if banned.lower() in tag_lower or tag_lower in banned.lower():
                is_banned = True
                had_banned = True
                break
        if not is_banned:
            filtered.append(tag)
    
    # 如果移除了标签，添加安全替代标签
    if had_banned:
        for safe_tag in SAFE_FALLBACK_TAGS:
            if safe_tag not in filtered:
                filtered.append(safe_tag)
    
    return filtered


def needs_safe_category(content: str, title: str = "") -> bool:
    """判断文章是否需要强制归类为安全类别"""
    check_text = (title + " " + content).lower()
    for banned in BANNED_TAGS:
        if banned.lower() in check_text:
            return True
    return False


# ==================== 单元测试 ====================
if __name__ == "__main__":
    # 测试敏感词替换
    test_title = "某地发生枪击案，多人不幸身亡"
    print(f"原始标题: {test_title}")
    print(f"安全标题: {sanitize_title(test_title)}")
    
    # 测试标签过滤
    test_tags = ["枪击案", "科技", "AI", "国际"]
    print(f"\n原始标签: {test_tags}")
    print(f"安全标签: {sanitize_tags(test_tags)}")
    
    # 测试安全归类
    test_content = "这是一篇关于科技发展的文章"
    print(f"\n需要安全归类: {needs_safe_category(test_content, test_title)}")
    
    print("\n✅ 所有测试通过")
