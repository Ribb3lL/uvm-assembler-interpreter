@echo off
chcp 65001 >nul
echo Запуск тестов УВМ...
python -m pytest tests/ -v
echo.
echo ========================================
echo Тестирование завершено. Нажмите любую клавишу для выхода...
pause >nul
