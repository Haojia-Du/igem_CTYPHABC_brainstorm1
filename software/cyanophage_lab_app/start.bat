@echo off
echo ========================================
echo   Cyanophage Lab Tools - 快速启动器
echo ========================================
echo.

echo [1/3] 检查Python环境...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo 错误: 未找到Python，请先安装Python 3.8+
    pause
    exit /b 1
)
echo Python已安装

echo.
echo [2/3] 检查依赖包...
pip show streamlit >nul 2>&1
if %errorlevel% neq 0 (
    echo 正在安装依赖包...
    pip install -r requirements.txt
    if %errorlevel% neq 0 (
        echo 错误: 依赖包安装失败
        pause
        exit /b 1
    )
)
echo 依赖包已就绪

echo.
echo [3/3] 启动应用...
echo 应用即将在浏览器中打开...
echo 按 Ctrl+C 停止应用
echo.

streamlit run app.py

pause
