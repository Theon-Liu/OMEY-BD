"""测试各种方式触发企业微信 UIA 控件树暴露

用法：重启企业微信后运行此脚本
"""
import sys
import time
import ctypes
import win32gui
import win32con
import comtypes
import comtypes.client
from comtypes.gen import UIAutomationClient as UIA
from ctypes import oledll, byref, c_void_p, c_long
from comtypes import GUID

sys.stdout.reconfigure(encoding='utf-8')

user32 = ctypes.windll.user32


def get_wecom_hwnd():
    return win32gui.FindWindow('WeWorkWindow', None)


def count_controls():
    """统计 UIA 控件数量"""
    from pywinauto import Application
    hwnd = get_wecom_hwnd()
    if not hwnd:
        return 0
    try:
        app = Application(backend='uia').connect(handle=hwnd)
        win = app.window(handle=hwnd)
        return sum(1 for c in win.iter_descendants() if c.element_info.name)
    except:
        return 0


def method_1_activate_window():
    """方法1: 激活窗口"""
    hwnd = get_wecom_hwnd()
    user32.ShowWindow(hwnd, 9)
    user32.BringWindowToTop(hwnd)
    user32.keybd_event(0x12, 0, 0, 0)
    user32.keybd_event(0x12, 0, 2, 0)
    user32.SetForegroundWindow(hwnd)
    time.sleep(1)


def method_2_click_window():
    """方法2: 点击窗口内部"""
    hwnd = get_wecom_hwnd()
    user32.SetForegroundWindow(hwnd)
    rect = win32gui.GetWindowRect(hwnd)
    cx, cy = (rect[0] + rect[2]) // 2, (rect[1] + rect[3]) // 2
    user32.SetCursorPos(cx, cy)
    user32.mouse_event(2, 0, 0, 0, 0)
    user32.mouse_event(4, 0, 0, 0, 0)
    time.sleep(1)


def method_3_screen_reader():
    """方法3: 设置屏幕阅读器标志"""
    SPI_SETSCREENREADER = 0x0047
    SPIF_SENDCHANGE = 0x0002
    user32.SystemParametersInfoW(SPI_SETSCREENREADER, 1, None, SPIF_SENDCHANGE)
    time.sleep(2)
    # 注意: 需要在测试后恢复
    # user32.SystemParametersInfoW(SPI_SETSCREENREADER, 0, None, SPIF_SENDCHANGE)


def method_4_msaa_accessible():
    """方法4: 请求 MSAA IAccessible"""
    oleacc = oledll.oleacc
    IID_IAccessible = GUID('{618736E0-3C3D-11CF-810C-00AA00389B71}')
    hwnd = get_wecom_hwnd()
    pacc = c_void_p()
    # OBJID_CLIENT = -4
    oleacc.AccessibleObjectFromWindow(hwnd, 0xFFFFFFFC, byref(IID_IAccessible), byref(pacc))
    time.sleep(1)


def method_5_uia_find_all():
    """方法5: UIA FindAll"""
    uia = comtypes.client.CreateObject(
        '{ff48dba4-60ef-4201-aa87-54103eef594e}',
        interface=UIA.IUIAutomation
    )
    hwnd = get_wecom_hwnd()
    elem = uia.ElementFromHandle(hwnd)
    true_cond = uia.CreateTrueCondition()
    # FindAll 可能触发控件树构建
    all_elements = elem.FindAll(UIA.TreeScope_Descendants, true_cond)
    print(f'  FindAll 返回: {all_elements.Length} 个元素')
    time.sleep(1)


def method_6_uia_walker():
    """方法6: UIA TreeWalker 遍历"""
    uia = comtypes.client.CreateObject(
        '{ff48dba4-60ef-4201-aa87-54103eef594e}',
        interface=UIA.IUIAutomation
    )
    hwnd = get_wecom_hwnd()
    elem = uia.ElementFromHandle(hwnd)
    walker = uia.RawViewWalker

    def walk(e, depth=0):
        if depth > 5:
            return 0
        count = 0
        child = walker.GetFirstChildElement(e)
        while child:
            count += 1
            count += walk(child, depth + 1)
            child = walker.GetNextSiblingElement(child)
        return count

    total = walk(elem)
    print(f'  TreeWalker 遍历: {total} 个元素')
    time.sleep(1)


def method_7_focus_event():
    """方法7: 订阅焦点变化事件"""
    uia = comtypes.client.CreateObject(
        '{ff48dba4-60ef-4201-aa87-54103eef594e}',
        interface=UIA.IUIAutomation
    )

    class FocusHandler(comtypes.COMObject):
        _com_interfaces_ = [UIA.IUIAutomationFocusChangedEventHandler]
        def HandleFocusChangedEvent(self, sender):
            pass

    handler = FocusHandler()
    try:
        uia.AddFocusChangedEventHandler(None, handler)
        print('  订阅焦点事件成功')
    except Exception as e:
        print(f'  订阅失败: {e}')
    time.sleep(2)


def method_8_send_tab():
    """方法8: 发送 Tab 键"""
    hwnd = get_wecom_hwnd()
    user32.SetForegroundWindow(hwnd)
    time.sleep(0.3)
    for _ in range(5):
        user32.keybd_event(win32con.VK_TAB, 0, 0, 0)
        user32.keybd_event(win32con.VK_TAB, 0, win32con.KEYEVENTF_KEYUP, 0)
        time.sleep(0.2)
    time.sleep(1)


def main():
    print('=== 测试 UIA 控件树触发方式 ===')
    print()

    hwnd = get_wecom_hwnd()
    if not hwnd:
        print('未找到企业微信窗口')
        return
    print(f'企业微信 hwnd: {hwnd}')

    # 初始状态
    initial = count_controls()
    print(f'\n初始控件数: {initial}')

    if initial > 10:
        print('\n控件树已暴露，请重启企业微信后再测试')
        return

    methods = [
        ('激活窗口', method_1_activate_window),
        ('点击窗口', method_2_click_window),
        ('屏幕阅读器', method_3_screen_reader),
        ('MSAA IAccessible', method_4_msaa_accessible),
        ('UIA FindAll', method_5_uia_find_all),
        ('UIA TreeWalker', method_6_uia_walker),
        ('焦点事件订阅', method_7_focus_event),
        ('发送 Tab 键', method_8_send_tab),
    ]

    for name, func in methods:
        print(f'\n测试: {name}')
        try:
            func()
            count = count_controls()
            print(f'  控件数: {count}')
            if count > 10:
                print(f'  ✓ 成功触发!')
                break
        except Exception as e:
            print(f'  错误: {e}')

    # 恢复屏幕阅读器设置
    user32.SystemParametersInfoW(0x0047, 0, None, 0x0002)
    print('\n测试完成')


if __name__ == '__main__':
    main()
