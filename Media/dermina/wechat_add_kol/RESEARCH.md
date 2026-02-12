# 个人微信自动化技术调研报告

调研时间：2026-02-12
调研目的：评估个人微信自动添加好友 + AI 对话的技术可行性

## 一、核心发现

**整个个人微信自动化开源生态正在被腾讯系统性打击，主流项目均已停更。**

| 项目 | Stars | 技术路线 | 状态 | 停更原因 |
|------|-------|---------|------|---------|
| WeChatFerry | 6355 | Hook PC微信 | ❌ 停更 | "因不可抗因素" |
| Gewechat | 3377 | iPad协议 | ❌ 停更 | "因相关法律原因" |
| ntchat | 219 | Hook PC微信 | ❌ 停更 | 2023年停止 |
| ComWeChatRobot | - | DLL注入 | ❌ 停更 | 早期项目 |

仍在活跃的项目：
| 项目 | Stars | 说明 |
|------|-------|------|
| chatgpt-on-wechat | 41246 | 多渠道AI聊天框架，WCF通道依赖已停更的WCF |
| wangrongding/wechat-bot | 9779 | 基于Wechaty，web协议风险高 |

## 二、技术路线详细分析

### 2.1 WeChatFerry (Hook 路线)

**原理**：通过 DLL 注入微信 PC 进程，hook 内部函数调用。

- **官方仓库**：lich0821/WeChatFerry（已删除代码，仅留 README 声明"因不可抗因素"停更）
- **活跃 Fork**：mice 版（offsets_mice.h）和 MrXiaoM 版（offsets_mrxiaom.h）仍在维护 offset
- **锁定微信版本**：必须使用 3.9.x 版本，不能升级
- **功能覆盖**：收发消息、联系人管理、群管理、数据库读取、朋友圈接收
- **添加好友**：offset 中有 `Contact::VERIFY_NEW`、`VERIFY_OK`、`ADD_FRIEND_HELPER` 等地址，理论上支持
- **Python 客户端**：`wcferry` pip 包，chatgpt-on-wechat 的 WCF 通道直接依赖它

**风险**：
- 腾讯随时可能检测 hook 行为并封号
- 微信强制升级后 offset 失效，需要逆向工程重新适配
- 法律风险：违反《计算机信息网络国际联网安全保护管理办法》等

### 2.2 Gewechat (iPad 协议路线)

**原理**：模拟 iPad 微信客户端协议，通过 Docker 部署服务端。

- **仓库**：Devo919/Gewechat（3377 stars）
- **状态**：2026年初因法律原因彻底停更，README 声明"不再维护及可用"
- **Python 客户端**：gewechat-python（最后更新 2026-01-24），客户端代码仍在但服务端已不可用
- **优势**（已失效）：不依赖 PC 微信、支持多开、稳定性好

### 2.3 Wechaty (多协议框架)

**原理**：统一的聊天机器人 SDK，支持多种底层协议。

- **Web 协议**：免费但风险极高，腾讯已大规模封禁 web 登录
- **Pad 协议**：需付费购买 token（约 200 元/月），相对稳定
- **Puppet 生态**：多个 puppet 提供商，但个人微信方向的 puppet 也在萎缩

### 2.4 chatgpt-on-wechat (AI 聊天框架)

**原理**：多渠道 AI 聊天框架，支持接入各种 LLM。

- **仓库**：zhayujie/chatgpt-on-wechat（41246 stars，2026-02-10 仍活跃）
- **微信通道**：wechat 目录下有 wcf_channel.py（依赖 WCF）、wechaty_channel.py
- **其他通道**：飞书、钉钉、企业微信、公众号、Web
- **核心价值**：AI 对话逻辑完善，但微信接入层依赖已停更的底层工具

## 三、添加好友功能分析

从 WeChatFerry 的 offset 文件分析，添加好友涉及以下地址：

```cpp
namespace Contact {
    constexpr uint64_t VERIFY_NEW        = 0x262D800;  // 发起好友验证
    constexpr uint64_t VERIFY_OK         = 0x1F48850;  // 通过好友验证
    constexpr uint64_t ADD_FRIEND_HELPER = 0x4F7FB18;  // 添加好友辅助
    constexpr uint64_t FVDF              = 0x4F9DE28;  // FriendVerifyDialogFragment
}
```

**实现思路**（如果使用 WCF）：
1. 通过搜索或扫码获取对方 wxid
2. 调用 VERIFY_NEW 发送好友申请
3. 收到申请回复后调用 VERIFY_OK 通过

**实际问题**：
- WCF 主仓库已删除代码，需要从 fork 获取
- 添加好友功能可能未被完整实现或测试
- 高频添加好友是腾讯重点监控的行为

## 四、可行方案评估

| 方案 | 可行性 | 稳定性 | 成本 | 风险 |
|------|--------|--------|------|------|
| WCF + 锁版本微信 | 中 | 低 | 免费 | 封号风险高，需持续维护 offset |
| Wechaty Pad 协议 | 中 | 中 | 200元/月 | 服务商可能跑路 |
| 企业微信 API | 高 | 高 | 企业认证 | 仅限企业微信，非个人微信 |
| RPA 模拟点击 | 中 | 低 | 免费 | 效率极低，仅适合小批量 |
| 放弃自动化 | - | - | - | 改用手动或企业微信官方流程 |

## 五、建议

### 5.1 短期方案（高风险）

如果坚持使用个人微信自动化：
1. 使用 WCF fork 版本（mice 或 MrXiaoM）
2. 锁定微信版本 3.9.x，禁用自动更新
3. 使用小号测试，不要用主号
4. 控制添加频率（每日 5-10 人），避免触发风控
5. 准备好随时切换方案

### 5.2 中期方案（推荐）

转向官方支持的渠道：
1. **企业微信**：通过企业微信 API 实现客户管理和 AI 对话
2. **公众号/服务号**：用户主动关注后进行 AI 交互
3. **微信小程序**：在小程序内实现完整的客户沟通流程

### 5.3 长期视角

腾讯对个人微信自动化的打击力度只会加强，不会放松。从技术选型角度：
- 所有依赖逆向/hook/协议的方案都是"借来的时间"
- 官方 API 是唯一可持续的路径
- 考虑业务本身是否一定要绑定在个人微信上

## 六、相关资源

- WeChatFerry fork (mice): 需私下获取
- WeChatFerry fork (MrXiaoM): 需私下获取
- gewechat-python: https://github.com/hanfangyuan4396/gewechat-python
- chatgpt-on-wechat: https://github.com/zhayujie/chatgpt-on-wechat
- 企业微信开放平台: https://open.work.weixin.qq.com/

---

**结论**：个人微信自动化已进入"末日期"，主流开源工具均因法律压力停更。如需继续，请充分评估封号和法律风险；长期建议迁移到企业微信或公众号等官方渠道。
