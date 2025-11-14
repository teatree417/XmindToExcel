#!/usr/bin/env python3
"""
XMind转Excel转换器
将XMind格式的测试用例转换为Excel格式
"""

import os
import sys
import argparse
from models.xmind_parser import XMindParser
from models.excel_converter import ExcelConverter

def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='XMind转Excel转换器')
    parser.add_argument('xmind_file', help='输入的XMind文件路径')
    parser.add_argument('-o', '--output', help='输出的Excel文件路径', default=None)
    parser.add_argument('--debug', action='store_true', help='启用调试模式')
    
    args = parser.parse_args()
    
    # 检查输入文件是否存在
    if not os.path.exists(args.xmind_file):
        print(f"错误: 文件 '{args.xmind_file}' 不存在")
        sys.exit(1)
    
    # 设置输出文件路径
    if args.output is None:
        # 使用输入文件的名称，但扩展名为.xlsx
        base_name = os.path.splitext(os.path.basename(args.xmind_file))[0]
        output_file = os.path.join(os.path.dirname(args.xmind_file), f"{base_name}.xlsx")
    else:
        output_file = args.output
    
    try:
        # 解析XMind文件
        print("正在解析XMind文件...")
        xmind_parser = XMindParser(args.xmind_file)
        
        if args.debug:
            # 调试模式：显示解析的思维导图结构
            mindmap_data = xmind_parser.parse_xmind()
            print("解析的思维导图结构:")
            print(f"文件名: {mindmap_data['filename']}")
            self._print_topic_structure(mindmap_data['root_topic'])
        
        # 获取测试用例
        test_cases = xmind_parser.get_test_cases()
        print(f"找到 {len(test_cases)} 个测试用例")
        
        if len(test_cases) == 0:
            print("警告: 未找到任何测试用例，请检查XMind文件结构")
            print("预期的结构: Root -> 功能模块 -> 功能点 -> 用例名称 -> 步骤/结果/前置条件")
        
        # 转换为Excel
        print("正在生成Excel文件...")
        excel_converter = ExcelConverter()
        excel_file = excel_converter.convert_xmind_to_excel(args.xmind_file, output_file)
        
        print(f"转换完成! Excel文件已保存到: {excel_file}")
        
        # 显示转换的测试用例信息
        print("\n转换的测试用例:")
        for i, test_case in enumerate(test_cases, 1):
            print(f"{i}. {test_case['用例名称']} ({test_case['功能模块']} - {test_case['功能点']})")
        
    except Exception as e:
        print(f"错误: {str(e)}")
        if args.debug:
            import traceback
            traceback.print_exc()
        sys.exit(1)

def _print_topic_structure(topic: dict, level: int = 0):
    """打印topic结构（用于调试）"""
    indent = "  " * level
    print(f"{indent}- {topic['title']} (ID: {topic['id']})")
    
    for child in topic.get('children', []):
        _print_topic_structure(child, level + 1)

if __name__ == "__main__":
    main()