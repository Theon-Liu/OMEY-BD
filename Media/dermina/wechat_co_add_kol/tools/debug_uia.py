"""UIA 控件调试脚本 - 在客户电脑运行

用法：python debug_uia.py
"""
import sys
import time
import ctypes
import win32gui

if sys.stdout:
    sys.stdout.reconfigure(encoding='utf-8')

print("=" * 60)
print("企业微信 UIA 控件调试")
print("=" * 60)

# 1. 找企业微信
hwnd = win32gui.FindWindow('WeWorkWindow', None)
if not hwnd:
    print("未找到企业微信窗口，请先打开企业微信")
    input("按回车退出...")
    sys.exit(1)

print(f"\n1. 企业微信 hwnd: {hwnd}")
rect = win32gui.GetWindowRect(hwnd)
print(f"   窗口位置: {rect}")

# 2. 激活窗口
print("\n2. 激活窗口...")
user32 = ctypes.windll.user32
user32.ShowWindow(hwnd, 9)
user32.BringWindowToTop(hwnd)
user32.keybd_event(0x12, 0, 0, 0)
user32.keybd_event(0x12, 0, 2, 0)
user32.SetForegroundWindow(hwnd)
time.sleep(0.5)

# 点击窗口
rect = win32gui.GetWindowRect(hwnd)
cx = (rect[0] + rect[2]) // 2
cy = (rect[1] + rect[3]) // 2
user32.SetCursorPos(cx, cy)
user32.mouse_event(2, 0, 0, 0, 0)
user32.mouse_event(4, 0, 0, 0, 0)
time.sleep(1)

# 3. 连接 UIA
print("\n3. 连接 UIA...")
try:
    from pywinauto import Application
    app = Application(backend='uia').connect(handle=hwnd)
    win = app.window(handle=hwnd)
except Exception as e:
    print(f"   连接失败: {e}")
    input("按回车退出...")
    sys.exit(1)

# 4. 统计控件
print("\n4. 扫描控件树...")
all_controls = []
for ctrl in win.iter_descendants():
    try:
        name = ctrl.element_info.name
        ctype = ctrl.element_info.control_type
        rect = ctrl.rectangle()
        if name:
            all_controls.append((name, ctype, rect))
    except:
        pass

print(f"   总控件数: {len(all_controls)}")

# 5. 关键控件
print("\n5. 关键控件:")
keywords = ['org', 'item', 'search', 'add', 'external', 'contact', 'con_op', 'new']
for name, ctype, rect in all_controls:
    name_lower = name.lower()
    if any(kw in name_lower for kw in keywords):
        print(f"   {name} | {ctype} | {rect}")

# 6. 所有 TreeItem
print("\n6. 所有 TreeItem 控件:")
treeitems = [(n, c, r) for n, c, r in all_controls if c == 'TreeItem']
for name, ctype, rect in treeitems[:30]:
    print(f"   {name} | {rect}")
if len(treeitems) > 30:
    print(f"   ... 共 {len(treeitems)} 个")

# 7. 所有 Tree 控件
print("\n7. 所有 Tree 控件:")
trees = [(n, c, r) for n, c, r in all_controls if c == 'Tree']
for name, ctype, rect in trees[:20]:
    print(f"   {name} | {rect}")
if len(trees) > 20:
    print(f"   ... 共 {len(trees)} 个")

print("\n" + "=" * 60)
print("调试完成，请将上面的输出发送给开发者")
print("=" * 60)
input("按回车退出...")
