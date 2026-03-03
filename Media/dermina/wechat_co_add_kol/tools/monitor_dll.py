"""监控企业微信进程的 DLL 加载

用法：
1. 运行此脚本
2. 用影刀捕获企业微信元素
3. 观察是否有新 DLL 被加载
"""
import sys
import time
import psutil

sys.stdout.reconfigure(encoding='utf-8')

def get_wxwork_pids():
    """获取所有企业微信进程 PID"""
    pids = []
    for proc in psutil.process_iter(['name', 'pid']):
        name = proc.info['name'] or ''
        if 'WXWork' in name or 'wxwork' in name.lower():
            pids.append(proc.info['pid'])
    return pids

def get_loaded_dlls(pid):
    """获取进程已加载的 DLL 列表"""
    try:
        proc = psutil.Process(pid)
        dlls = set()
        for m in proc.memory_maps():
            path = m.path.lower()
            if path.endswith('.dll'):
                dlls.add(path)
        return dlls
    except Exception as e:
        print(f'获取 DLL 列表失败: {e}')
        return set()

def main():
    print('=== 企业微信 DLL 监控 ===')
    print()

    # 找企业微信进程
    pids = get_wxwork_pids()
    if not pids:
        print('未找到企业微信进程，请先启动企业微信')
        return

    print(f'找到 {len(pids)} 个企业微信进程:')
    for pid in pids:
        print(f'  PID: {pid}')
    print()

    # 获取当前 DLL 列表
    print('获取当前 DLL 列表...')
    all_dlls = {}
    for pid in pids:
        all_dlls[pid] = get_loaded_dlls(pid)
        print(f'  PID {pid}: {len(all_dlls[pid])} 个 DLL')
    print()

    print('>>> 现在请用影刀捕获企业微信元素 <<<')
    print('>>> 完成后按 Ctrl+C 结束监控 <<<')
    print()

    # 持续监控
    try:
        check_count = 0
        while True:
            time.sleep(1)
            check_count += 1

            for pid in pids:
                try:
                    new_dlls = get_loaded_dlls(pid)
                    added = new_dlls - all_dlls.get(pid, set())
                    removed = all_dlls.get(pid, set()) - new_dlls

                    if added:
                        print(f'\n[{check_count}s] PID {pid} 新加载的 DLL:')
                        for dll in sorted(added):
                            print(f'  + {dll}')
                        all_dlls[pid] = new_dlls

                    if removed:
                        print(f'\n[{check_count}s] PID {pid} 卸载的 DLL:')
                        for dll in sorted(removed):
                            print(f'  - {dll}')
                        all_dlls[pid] = new_dlls

                except psutil.NoSuchProcess:
                    print(f'\n[{check_count}s] PID {pid} 进程已退出')
                    pids.remove(pid)

            if check_count % 10 == 0:
                print(f'[{check_count}s] 监控中...')

    except KeyboardInterrupt:
        print('\n\n监控结束')
        print('\n如果没有发现新 DLL，可能影刀使用了其他方式（如 hook、内存修改等）')

if __name__ == '__main__':
    main()
