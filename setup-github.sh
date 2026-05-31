#!/bin/bash

# GitHub 仓库初始化脚本
# 使用方法: ./setup-github.sh 你的GitHub用户名

if [ -z "$1" ]; then
    echo "错误: 请提供 GitHub 用户名"
    echo "使用方法: ./setup-github.sh your-username"
    exit 1
fi

USERNAME=$1
REPO_NAME="go-ai-battle"

echo "正在配置 GitHub 仓库..."
echo "用户名: $USERNAME"
echo "仓库名: $REPO_NAME"
echo ""

# 替换 README 中的占位符
echo "1. 更新 README.md 中的用户名..."
sed -i "s/你的用户名/$USERNAME/g" README.md
sed -i "s/your-username/$USERNAME/g" README.md

echo "2. 初始化 Git 仓库..."
git init

echo "3. 添加所有文件..."
git add .

echo "4. 创建初始提交..."
git commit -m "Initial commit: Go AI Battle with modern Apple-style UI

Features:
- 19x19 Go board with complete rules
- Built-in 5-level AI + optional KataGo support
- Modern frosted glass UI design
- Smooth animations and transitions
- Chinese interface"

echo ""
echo "✅ Git 仓库初始化完成！"
echo ""
echo "下一步操作："
echo ""
echo "方式 1 - 使用 GitHub CLI (推荐):"
echo "  gh auth login"
echo "  gh repo create $REPO_NAME --public --source=. --remote=origin --push"
echo ""
echo "方式 2 - 手动创建仓库:"
echo "  1. 访问 https://github.com/new"
echo "  2. 仓库名: $REPO_NAME"
echo "  3. 选择 Public"
echo "  4. 不要初始化 README"
echo "  5. 创建后运行:"
echo "     git remote add origin https://github.com/$USERNAME/$REPO_NAME.git"
echo "     git branch -M main"
echo "     git push -u origin main"
echo ""
