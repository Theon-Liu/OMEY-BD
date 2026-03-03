"""测试检测"完成"按钮"""
import win32gui
import time
import sys
from pywinauto import Application

# 修复 Windows 控制台编码问题
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

def find_complete_button():
    """查找发起群聊弹窗中的完成按钮"""

    # 1. 查找企业微信主窗口
    hwnd = win32gui.FindWindow('WeWorkWindow', None)
    if not hwnd:
        print("❌ 未找到企业微信窗口")
        return

    print(f"✓ 找到企业微信窗口: hwnd={hwnd}")

    # 2. 连接主窗口
    try:
        app = Application(backend='uia').connect(handle=hwnd)
        main_win = app.window(handle=hwnd)
        print(f"✓ 连接成功")
    except Exception as e:
        print(f"❌ 连接失败: {e}")
        return

    # 3. 扫描所有控件，查找"完成"相关的
    print("\n=== 扫描所有控件（查找'完成'相关） ===")
    found_buttons = []

    for ctrl in main_win.descendants():
        try:
            name = ctrl.element_info.name
            ctrl_type = ctrl.element_info.control_type

            if name and ('完成' in name or 'complete' in name.lower() or
                        'done' in name.lower() or 'ok' in name.lower() or
                        'confirm' in name.lower() or '确定' in name):
                rect = ctrl.rectangle()
                found_buttons.append({
                    'name': name,
                    'type': ctrl_type,
                    'rect': rect,
                    'ctrl': ctrl
                })
                print(f"  ✓ {name} | {ctrl_type} | {rect}")
        except:
            pass

    if not found_buttons:
        print("❌ 未找到'完成'相关按钮")
        print("\n尝试扫描所有 Button 类型控件：")
        for ctrl in main_win.descendants():
            try:
                ctrl_type = ctrl.element_info.control_type
                if 'Button' in ctrl_type:
                    name = ctrl.element_info.name
                    rect = ctrl.rectangle()
                    print(f"  Button: {name} | {rect}")
            except:
                pass
    else:
        print(f"\n✓ 共找到 {len(found_buttons)} 个候选按钮")

        # 4. 尝试点击第一个"完成"按钮
        if found_buttons:
            btn = found_buttons[0]
            print(f"\n尝试点击: {btn['name']}")
            try:
                btn['ctrl'].click_input()
                print("✓ 点击成功")
            except Exception as e:
                print(f"❌ 点击失败: {e}")

if __name__ == '__main__':
    print("请确保：")
    print("1. 企业微信已启动")
    print("2. '发起群聊'弹窗已打开")
    print("3. 已选择至少一个联系人")
    print("\n等待 3 秒后开始检测...")
    import time
    time.sleep(3)

    find_complete_button()
