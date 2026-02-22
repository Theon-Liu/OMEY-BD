"""Step3 飞书话术读取模块

从飞书多维表格读取话术文字和附件，供 step3/main.py 和统一入口调用。
"""
from pathlib import Path
import sys

_HERE = Path(__file__).parent
sys.path.insert(0, str(_HERE.parent))

from feishu_client import FeishuClient


def fetch_message(config: dict,
                  save_dir: Path = None
                  ) -> tuple[str, str]:
    """从飞书多维表格读取话术。

    返回 (text, file_path)，file_path 为空字符串表示无附件。
    """
    feishu_cfg = config.get('feishu', {})
    client = FeishuClient(
        feishu_cfg.get('app_id', ''),
        feishu_cfg.get('app_secret', ''))

    msg_cfg = config.get('message', {})
    app_token = msg_cfg.get('bitable_app_token', '')
    table_id = msg_cfg.get('bitable_table_id', '')
    if not app_token or not table_id:
        print("[话术] 未配置 message.bitable_app_token")
        return '', ''

    records = client.fetch_message_records(
        app_token, table_id)

    for rec in records:
        fields = rec.get('fields', {})
        text = client._text_val(fields.get('话术', ''))
        if not text:
            continue

        # 处理附件
        file_path = ''
        attachments = fields.get('话术附件', [])
        if attachments and save_dir:
            att = attachments[0]
            name = att.get('name', 'file')
            ft = att.get('file_token', '')
            save_dir.mkdir(exist_ok=True)
            dest = str(save_dir / name)
            if client.download_file(ft, dest):
                file_path = dest
                print(f"[话术] 附件已保存: {dest}")
            else:
                print("[话术] 附件下载失败")

        return text, file_path

    print("[话术] 表格中没有有效话术记录")
    return '', ''
