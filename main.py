import os
import pytest

if __name__ == '__main__':
    pytest.main()  # 自动读取 ini 并运行
    os.system('allure generate ./temps -o ./report --clean')  # 生成报告