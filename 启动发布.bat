@echo off
echo.
echo ===============================================
echo Response Time Calibration - GitHub发布启动器
echo ===============================================
echo.
echo 这个脚本将帮助你完成GitHub发布过程。
echo.
echo 步骤说明：
echo 1. 检查环境配置
echo 2. 运行GitHub发布助手
echo 3. 完成发布流程
echo.
echo 准备开始吗？按任意键继续...
pause >nul

echo.
echo 正在检查环境...
python --version
echo.

echo 正在进入项目目录...
cd /d "D:\script\Response Time Calibration"

echo 正在运行GitHub发布助手...
python scripts/github_release_assistant.py

echo.
echo ===============================================
echo 发布流程完成！
echo ===============================================
echo.
echo 如果遇到问题，请查看：
echo - docs/发布指南.md
echo - docs/FAQ.md
echo - scripts/github_release_assistant.py
echo.
echo 按任意键退出...
pause >nul