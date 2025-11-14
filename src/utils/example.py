#!/usr/bin/env python3
"""
使用示例
"""

import os
from models.xmind_parser import XMindParser
from models.excel_converter import ExcelConverter

def example():
    """使用示例"""
    # XMind文件路径
    xmind_file = r"uploadfile\xxxx测试用例123.xmind"
    
    # 检查文件是否存在
    if not os.path.exists(xmind_file):
        print(f"XMind文件不存在: {xmind_file}")
        return
    
    try:
        # 解析XMind文件
        print("=== 解析XMind文件 ===")
        parser = XMindParser(xmind_file)
        
        # 获取思维导图结构
        mindmap_data = parser.parse_xmind()
        print(f"文件名: {mindmap_data['filename']}")
        
        # 获取测试用例
        test_cases = parser.get_test_cases()
        print(f"找到 {len(test_cases)} 个测试用例")
        
        # 显示测试用例信息
        for i, test_case in enumerate(test_cases, 1):
            print(f"\n用例 {i}:")
            print(f"  用例名称: {test_case['用例名称']}")
            print(f"  功能模块: {test_case['功能模块']}")
            print(f"  功能点: {test_case['功能点']}")
            print(f"  步骤: {test_case['步骤'][:50]}..." if len(test_case['步骤']) > 50 else f"  步骤: {test_case['步骤']}")
        
        # 转换为Excel
        print("\n=== 转换为Excel ===")
        converter = ExcelConverter()
        
        # 输出文件路径
        output_file = "output_test_cases.xlsx"
        
        # 转换
        excel_file = converter.convert_xmind_to_excel(xmind_file, output_file)
        print(f"Excel文件已生成: {excel_file}")
        
        print("\n转换完成!")
        
    except Exception as e:
        print(f"错误: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    example()