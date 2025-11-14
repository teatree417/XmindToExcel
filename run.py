#!/usr/bin/env python3
"""
XMind转Excel Web应用 - 主入口文件
"""

import sys
import os

# 将src目录添加到Python路径中
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.controllers.app import app

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=8000)