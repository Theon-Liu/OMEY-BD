# LiangSanShi - 电商 AI 工作流项目

## 项目简介

电商商家的 AI 工作流搭建项目，基于 n8n + ComfyUI 实现自动化图片处理和虚拟试衣功能。

## 项目技术栈

- **工作流引擎**: n8n（Docker 部署）
- **AI 图像处理**: ComfyUI
- **主要功能**: 虚拟试衣、商品图片生成

## 项目文件说明

| 文件 | 说明 |
|------|------|
| `虚拟试衣图片生成.json` | n8n 虚拟试衣工作流 |
| `虚拟试衣测试_简化版.json` | 简化版测试工作流 |
| `n8n_comfyui_workflow_example.json` | ComfyUI 工作流示例 |
| `工作内容汇总.json` | 工作内容记录 |

## 开发规范

- n8n 工作流修改前先导出备份
- ComfyUI 工作流调试时使用测试图片
- 新功能先在简化版工作流中验证

## 常用操作

```bash
# 查看 n8n 日志
docker logs --tail 100 n8n

# 导出工作流
docker exec n8n n8n export:workflow --all --output=/tmp/workflows.json

# 重启 n8n
docker restart n8n
```
