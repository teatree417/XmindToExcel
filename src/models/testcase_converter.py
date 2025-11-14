"""
测试用例Excel转换器
将XMind思维导图转换为测试用例Excel格式
"""

import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from typing import List, Dict, Any
import io

class TestCaseConverter:
    """测试用例Excel转换器"""
    
    def __init__(self):
        self.workbook = None
        self.sheet = None
        
    def create_testcase_excel(self, flat_topics: List[Dict[str, Any]], output_file: str = None) -> str:
        """从扁平topic数据创建测试用例Excel文件"""
        # 创建工作簿和工作表
        self.workbook = openpyxl.Workbook()
        self.sheet = self.workbook.active
        self.sheet.title = "测试用例"
        
        # 设置表头
        headers = [
            '关联功能清单项',
            '用例名称', 
            '用例类型',
            '功能模块',
            '功能点',
            '用例优先级',
            '前置条件',
            '步骤',
            '结果预期',
            '异常情况（网络、重复提交、大数据量）',
            '异常预期处理结果',
            '执行结果',
            '测试系统',
            '测试团队',
            '关联项目'
        ]
        
        # 写入表头
        for col, header in enumerate(headers, 1):
            cell = self.sheet.cell(row=1, column=col, value=header)
            # 设置表头样式
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
            cell.alignment = Alignment(horizontal="center", vertical="center")
        
        # 组织测试用例数据
        test_cases = self._organize_test_cases(flat_topics)
        
        # 写入测试用例数据
        current_row = 2
        for test_case in test_cases:
            # 关联功能清单项（默认空）
            self.sheet.cell(row=current_row, column=1, value="")
            
            # 用例名称（层级1title + 层级3title）
            self.sheet.cell(row=current_row, column=2, value=test_case.get('case_name', ''))
            
            # 用例类型（默认为功能测试）
            self.sheet.cell(row=current_row, column=3, value="功能测试")
            
            # 功能模块（层级2title）
            self.sheet.cell(row=current_row, column=4, value=test_case.get('module', ''))
            
            # 功能点（层级3title）
            self.sheet.cell(row=current_row, column=5, value=test_case.get('function_point', ''))
            
            # 用例优先级（默认为高）
            self.sheet.cell(row=current_row, column=6, value="高")
            
            # 前置条件（层级6title，可能没有）
            self.sheet.cell(row=current_row, column=7, value=test_case.get('precondition', ''))
            
            # 步骤（层级4title）
            self.sheet.cell(row=current_row, column=8, value=test_case.get('step', ''))
            
            # 结果预期（层级5title）
            self.sheet.cell(row=current_row, column=9, value=test_case.get('expected_result', ''))
            
            # 异常情况（默认空）
            self.sheet.cell(row=current_row, column=10, value="")
            
            # 异常预期处理结果（默认空）
            self.sheet.cell(row=current_row, column=11, value="")
            
            # 执行结果（默认空）
            self.sheet.cell(row=current_row, column=12, value="")
            
            # 测试系统（默认空）
            self.sheet.cell(row=current_row, column=13, value=test_case.get('level1_title', ''))
            
            # 测试团队（默认为厂家）
            self.sheet.cell(row=current_row, column=14, value="厂家")
            
            # 关联项目（默认空）
            self.sheet.cell(row=current_row, column=15, value="")
            
            current_row += 1
        
        # 设置列宽和样式
        self._adjust_column_widths()
        
        # 如果提供了输出文件路径，则保存到文件
        if output_file:
            self.workbook.save(output_file)
            return output_file
        
        # 否则返回内存中的工作簿对象
        return self.workbook
    
    def _organize_test_cases(self, flat_topics: List[Dict[str, Any]]) -> List[Dict[str, str]]:
        """组织测试用例数据"""
        test_cases = []
        
        # 获取项目名称（层级0）
        project_name = ""
        for topic in flat_topics:
            if topic['level'] == 0:
                project_name = topic['title']
                break
        
        # 查找功能点（层级3）
        level3_topics = [t for t in flat_topics if t['level'] == 3]
        
        for topic in level3_topics:
            # 解析完整路径
            path_parts = topic['full_path'].split(' -> ')
            
            # 提取层级1的title
            level1_title = ""
            if len(path_parts) > 1:
                level1_title = path_parts[1]
            
            # 提取功能模块（层级2）
            functional_module = ""
            if len(path_parts) > 2:
                functional_module = path_parts[2]
            
            # 提取功能点（层级3）
            functional_point = topic['title']
            
            # 查找步骤（层级4）- 通过full_path匹配
            steps = ""
            level4_topics = [t for t in flat_topics if t['level'] == 4 and t['full_path'].startswith(topic['full_path'] + ' -> ')]
            if level4_topics:
                steps = level4_topics[0]['title']
            
            # 查找预期结果（层级5）- 通过full_path匹配
            expected_result = ""
            level5_topics = [t for t in flat_topics if t['level'] == 5 and t['full_path'].startswith(topic['full_path'] + ' -> ')]
            if level5_topics:
                expected_result = level5_topics[0]['title']
            
            # 查找前置条件（层级6）- 通过full_path匹配
            preconditions = ""
            level6_topics = [t for t in flat_topics if t['level'] == 6 and t['full_path'].startswith(topic['full_path'] + ' -> ')]
            if level6_topics:
                preconditions = level6_topics[0]['title']
            
            # 构建用例名称：层级1的title - 层级3的title
            case_name = f"{level1_title} - {functional_point}"
            
            test_case = {
                'case_name': case_name,
                'module': functional_module,
                'function_point': functional_point,
                'step': steps,
                'expected_result': expected_result,
                'precondition': preconditions,
                'level1_title': level1_title
            }
            
            test_cases.append(test_case)
        
        return test_cases
    
    def _adjust_column_widths(self):
        """自动调整列宽"""
        column_widths = {
            'A': 20,  # 关联功能清单项
            'B': 40,  # 用例名称
            'C': 15,  # 用例类型
            'D': 25,  # 功能模块
            'E': 25,  # 功能点
            'F': 15,  # 用例优先级
            'G': 30,  # 前置条件
            'H': 40,  # 步骤
            'I': 40,  # 结果预期
            'J': 30,  # 异常情况
            'K': 30,  # 异常预期处理结果
            'L': 15,  # 执行结果
            'M': 15,  # 测试系统
            'N': 15,  # 测试团队
            'O': 20   # 关联项目
        }
        
        for col, width in column_widths.items():
            self.sheet.column_dimensions[col].width = width
        
        # 设置文本自动换行
        for row in self.sheet.iter_rows():
            for cell in row:
                cell.alignment = Alignment(wrap_text=True, vertical="top")
    
    def create_testcase_excel_in_memory(self, flat_topics: List[Dict[str, Any]]) -> io.BytesIO:
        """在内存中创建测试用例Excel文件并返回BytesIO对象"""
        workbook = self.create_testcase_excel(flat_topics)
        
        # 将工作簿保存到内存中
        output = io.BytesIO()
        workbook.save(output)
        output.seek(0)  # 重置指针到开头
        
        return output
    
    def convert_xmind_to_testcase_excel(self, xmind_file_path: str, output_excel_path: str = None):
        """将XMind文件转换为测试用例Excel文件"""
        from .xmind_parser import XMindParser
        
        # 解析XMind文件
        parser = XMindParser(xmind_file_path)
        flat_topics = parser.get_all_topics_as_flat_list()
        
        # 获取项目名称（层级0）作为Excel文件名称
        project_name = ""
        for topic in flat_topics:
            if topic['level'] == 0:
                project_name = topic['title']
                break
        
        # 如果提供了输出文件路径，但未指定文件名，则使用项目名称作为文件名
        if output_excel_path and not output_excel_path.endswith('.xlsx'):
            # 如果output_excel_path是目录，则在该目录下创建以项目名称命名的Excel文件
            import os
            if os.path.isdir(output_excel_path):
                output_excel_path = os.path.join(output_excel_path, f"{project_name}_测试用例.xlsx")
            else:
                output_excel_path = f"{project_name}_测试用例.xlsx"
        elif not output_excel_path:
            # 如果没有提供输出路径，则使用项目名称作为默认文件名
            output_excel_path = f"{project_name}_测试用例.xlsx"
        
        # 创建测试用例Excel文件
        if output_excel_path:
            return self.create_testcase_excel(flat_topics, output_excel_path)
        else:
            return self.create_testcase_excel_in_memory(flat_topics)