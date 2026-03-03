"""查找企业微信窗口的诊断工具"""
import win32gui
import win32con

def enum_windows_callback(hwnd, results):
    """枚举所有窗口"""
    if win32gui.IsWindowVisible(hwnd):
        class_name = win32gui.GetClassName(hwnd)
        title = win32gui.GetWindowText(hwnd)
        if title:  # 只显示有标题的窗口
            results.append((hwnd, class_name, title))

def find_wework_windows():
    """查找所有可能的企业微信窗口"""
    results = []
    win32gui.EnumWindows(enum_windows_callback, results)

    print("=== 所有可见窗口 ===")
    for hwnd, class_name, title in results:
        try:
            print(f"hwnd={hwnd:8d} | class={class_name:30s} | title={title}")
        except UnicodeEncodeError:
            print(f"hwnd={hwnd:8d} | class={class_name:30s} | title=[编码错误]")

    print("\n=== 可能的企业微信窗口 ===")
    wework_candidates = [
        (hwnd, class_name, title)
        for hwnd, class_name, title in results
        if '企业微信' in title or 'WeWork' in class_name or 'WeCom' in class_name
    ]

    if wework_candidates:
        for hwnd, class_name, title in wework_candidates:
            print(f"✓ hwnd={hwnd} | class={class_name} | title={title}")
    else:
        print("未找到企业微信窗口")
        print("\n提示：")
        print("1. 请确保企业微信已经启动")
        print("2. 窗口类名可能不是 'WeWorkWindow'")
        print("3. 检查上面的窗口列表，找到企业微信对应的类名")

if __name__ == '__main__':
    find_wework_windows()
