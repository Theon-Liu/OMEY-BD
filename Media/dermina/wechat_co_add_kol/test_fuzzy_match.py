"""测试模糊匹配函数"""
import sys
from step2.poll_contacts import fuzzy_match_name

# 测试用例
test_cases = [
    ("张三", "张三", True, "完全匹配"),
    ("张三", "张三（抖音）", True, "包含匹配"),
    ("小丁3", "小丁3", True, "完全匹配"),
    ("zhy", "zhy", True, "完全匹配"),
    ("分热度", "分热度", True, "完全匹配"),
    ("张三", "李四", False, "完全不同"),
    ("小辉.", "小辉", True, "标点符号差异"),
    ("张 三", "张三", True, "空格差异"),
    ("小丁3", "小丁３", False, "全角半角差异（相似度0.67<0.75）"),
    ("abc", "xyz", False, "完全不同"),
    ("小丁", "小丁3", True, "包含关系"),
    ("张三丰", "张三", True, "包含关系"),
]

print("=" * 60)
print("模糊匹配测试")
print("=" * 60)

passed = 0
failed = 0

for name1, name2, expected, desc in test_cases:
    result = fuzzy_match_name(name1, name2, threshold=0.75)
    status = "[OK]" if result == expected else "[FAIL]"

    if result == expected:
        passed += 1
    else:
        failed += 1

    # 使用 encode 避免 Windows 编码问题
    msg = f"{status} {desc}: '{name1}' vs '{name2}' -> {result} (期望: {expected})"
    try:
        print(msg)
    except UnicodeEncodeError:
        print(msg.encode('gbk', errors='replace').decode('gbk'))

print("=" * 60)
print(f"测试结果: {passed} 通过, {failed} 失败")
print("=" * 60)

if failed == 0:
    print("[OK] 所有测试通过！")
else:
    print(f"[FAIL] 有 {failed} 个测试失败")
