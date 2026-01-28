#!/bin/bash

# 打开环境检查清单 - Mac 版
# 双击此文件即可在浏览器中打开检查清单

# 获取脚本所在目录
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

# 打开 HTML 文件
open "$SCRIPT_DIR/环境检查清单-Mac版.html"

echo "已在浏览器中打开环境检查清单"
echo ""
echo "提示："
echo "- 按 Command + P 可以打印或保存为 PDF"
echo "- 建议打印后逐项检查并打勾"
echo ""
