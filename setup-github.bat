@echo off
REM GitHub 仓库初始化脚本 (Windows)
REM 使用方法: setup-github.bat 你的GitHub用户名

if "%1"=="" (
    echo 错误: 请提供 GitHub 用户名
    echo 使用方法: setup-github.bat your-username
    exit /b 1
)

set USERNAME=%1
set REPO_NAME=go-ai-battle

echo 正在配置 GitHub 仓库...
echo 用户名: %USERNAME%
echo 仓库名: %REPO_NAME%
echo.

echo 1. 更新 README.md 中的用户名...
powershell -Command "(Get-Content README.md) -replace '你的用户名', '%USERNAME%' -replace 'your-username', '%USERNAME%' | Set-Content README.md"

echo 2. 初始化 Git 仓库...
git init

echo 3. 添加所有文件...
git add .

echo 4. 创建初始提交...
git commit -m "Initial commit: Go AI Battle with modern Apple-style UI" -m "Features:" -m "- 19x19 Go board with complete rules" -m "- Built-in 5-level AI + optional KataGo support" -m "- Modern frosted glass UI design" -m "- Smooth animations and transitions" -m "- Chinese interface"

echo.
echo ✅ Git 仓库初始化完成！
echo.
echo 下一步操作：
echo.
echo 方式 1 - 使用 GitHub CLI (推荐):
echo   gh auth login
echo   gh repo create %REPO_NAME% --public --source=. --remote=origin --push
echo.
echo 方式 2 - 手动创建仓库:
echo   1. 访问 https://github.com/new
echo   2. 仓库名: %REPO_NAME%
echo   3. 选择 Public
echo   4. 不要初始化 README
echo   5. 创建后运行:
echo      git remote add origin https://github.com/%USERNAME%/%REPO_NAME%.git
echo      git branch -M main
echo      git push -u origin main
echo.

pause
