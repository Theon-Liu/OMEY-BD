#!/usr/bin/env python3
"""
Claude API 配置切换工具
遍历上级目录下所有 .claude/settings.local.json 并更新 API 配置
"""

import json
import os
from pathlib import Path


def load_api_configs(config_path: Path) -> list:
    """加载 API 配置列表"""
    if not config_path.exists():
        print(f"错误: 配置文件不存在: {config_path}")
        return []

    with open(config_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    return data.get('configs', [])


def find_settings_files(base_dir: Path) -> list:
    """递归查找所有 .claude/settings.local.json 文件"""
    settings_files = []
    for root, dirs, files in os.walk(base_dir):
        # 跳过当前目录本身
        if Path(root) == base_dir:
            continue
        # 检查是否是 .claude 目录
        if Path(root).name == '.claude' and 'settings.local.json' in files:
            settings_files.append(Path(root) / 'settings.local.json')
    return settings_files


def mask_key(key: str) -> str:
    """遮蔽 key 中间部分，只显示前6位和后4位"""
    if len(key) <= 14:
        return key[:4] + '****' + key[-4:]
    return key[:6] + '****' + key[-4:]


def display_configs(configs: list) -> None:
    """显示可选的配置列表"""
    print("\n可用的 API 配置:")
    print("-" * 60)
    for i, cfg in enumerate(configs, 1):
        print(f"  [{i}] {cfg['name']}")
        print(f"      URL: {cfg['url']}")
        print(f"      Key: {mask_key(cfg['key'])}")
        print()


def update_settings_file(file_path: Path, url: str, key: str) -> bool:
    """更新单个 settings.local.json 文件"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        # 确保 env 字段存在
        if 'env' not in data:
            data['env'] = {}

        data['env']['ANTHROPIC_BASE_URL'] = url
        data['env']['ANTHROPIC_AUTH_TOKEN'] = key

        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        return True
    except Exception as e:
        print(f"  错误: {e}")
        return False


def main():
    # 获取脚本所在目录
    script_dir = Path(__file__).parent.resolve()
    config_path = script_dir / 'api_configs.json'

    print("=" * 60)
    print("Claude API 配置切换工具")
    print("=" * 60)

    # 加载配置
    configs = load_api_configs(config_path)
    if not configs:
        input("\n按回车键退出...")
        return

    # 查找上级目录下所有 settings 文件
    search_dir = script_dir.parent
    settings_files = find_settings_files(search_dir)
    if not settings_files:
        print(f"\n未找到任何 .claude/settings.local.json 文件")
        print(f"搜索目录: {search_dir}")
        input("\n按回车键退出...")
        return

    print(f"\n找到 {len(settings_files)} 个配置文件:")
    for f in settings_files:
        rel_path = f.relative_to(search_dir)
        print(f"  - {rel_path}")

    # 显示每个文件当前使用的配置
    print(f"\n各项目当前配置:")
    print("-" * 60)
    for file_path in settings_files:
        rel_path = file_path.relative_to(search_dir)
        # 取 .claude 之前的路径作为项目名，如 AIParadigm/api
        claude_idx = rel_path.parts.index('.claude') if '.claude' in rel_path.parts else -1
        if claude_idx > 0:
            project_name = '/'.join(rel_path.parts[:claude_idx])
        else:
            project_name = str(rel_path)
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                current = json.load(f)
            current_key = current.get('env', {}).get('ANTHROPIC_AUTH_TOKEN', '')
            current_url = current.get('env', {}).get('ANTHROPIC_BASE_URL', '')
            if current_key:
                matched = next((c['name'] for c in configs if c['key'] == current_key), None)
                name_str = matched if matched else '未知配置'
                print(f"  {project_name}: [{name_str}] ({mask_key(current_key)})")
            else:
                print(f"  {project_name}: 未设置")
        except Exception:
            print(f"  {project_name}: 读取失败")

    # 显示可选配置
    display_configs(configs)

    # 用户选择
    while True:
        choice = input(f"请选择配置 [1-{len(configs)}] (输入 q 退出): ").strip()
        if choice.lower() == 'q':
            print("已取消")
            return
        try:
            idx = int(choice) - 1
            if 0 <= idx < len(configs):
                break
            print(f"请输入 1 到 {len(configs)} 之间的数字")
        except ValueError:
            print("请输入有效的数字")

    selected = configs[idx]
    print(f"\n已选择: {selected['name']}")
    print(f"URL: {selected['url']}")
    print(f"Key: {mask_key(selected['key'])}")

    # 确认
    confirm = input("\n确认更新所有配置文件? [y/N]: ").strip().lower()
    if confirm != 'y':
        print("已取消")
        input("\n按回车键退出...")
        return

    # 执行更新
    print("\n正在更新...")
    success_count = 0
    for file_path in settings_files:
        rel_path = file_path.relative_to(search_dir)
        if update_settings_file(file_path, selected['url'], selected['key']):
            print(f"  ✓ {rel_path}")
            success_count += 1
        else:
            print(f"  ✗ {rel_path}")

    print(f"\n完成! 成功更新 {success_count}/{len(settings_files)} 个文件")
    input("\n按回车键退出...")


if __name__ == '__main__':
    main()
