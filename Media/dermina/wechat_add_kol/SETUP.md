# 环境搭建指南

## 1. 安装指定版本微信

WeChatFerry 需要特定版本的微信 PC 客户端。

**当前推荐版本**：微信 3.9.12.17 或 WCF 最新支持的版本

> 具体兼容版本请查看 WCF 仓库：https://github.com/lich0821/WeChatFerry

**步骤**：
1. 卸载当前微信（如版本不匹配）
2. 下载指定版本安装包
3. 安装时关闭自动更新
4. 登录微信

## 2. 安装 Python 依赖

```bash
pip install wcferry requests pyyaml
```

## 3. 验证 WCF 连接

```bash
cd D:\CladueProject\Media\dermina\wechat_add_kol
python -c "from wcferry import Wcf; wcf = Wcf(); print(wcf.get_self_wxid()); wcf.cleanup()"
```

如果输出你的微信 ID，说明连接成功。

## 4. 配置

编辑 `config.yaml`，填入飞书凭证和添加策略参数。

## 5. 注意事项

- 微信必须保持登录状态
- 不要同时运行多个 WCF 实例
- 添加好友有日限额（建议 ≤20/天）
- 首次使用建议用小号测试
