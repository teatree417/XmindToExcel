import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill
from typing import List, Dict, Any
import io

class ExcelConverter:
    """Excel转换器"""
    
    def __init__(self):
        self.workbook = None
        self.sheet = None
        
    def create_excel_from_test_cases(self, test_cases: List[Dict[str, Any]], output_file: str = None) -> str:
        """从测试用例数据创建Excel文件，支持内存处理"""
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
            '异常情况',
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
        
        # 写入测试用例数据
        for row, test_case in enumerate(test_cases, 2):
            # 关联功能清单项（设置为空）
            self.sheet.cell(row=row, column=1, value="")
            
            # 用例名称
            self.sheet.cell(row=row, column=2, value=test_case['用例名称'])
            
            # 用例类型
            self.sheet.cell(row=row, column=3, value=test_case['用例类型'])
            
            # 功能模块
            self.sheet.cell(row=row, column=4, value=test_case['功能模块'])
            
            # 功能点
            self.sheet.cell(row=row, column=5, value=test_case['功能点'])
            
            # 用例优先级
            self.sheet.cell(row=row, column=6, value=test_case['用例优先级'])
            
            # 前置条件
            self.sheet.cell(row=row, column=7, value=test_case['前置条件'])
            
            # 步骤
            self.sheet.cell(row=row, column=8, value=test_case['步骤'])
            
            # 结果预期
            self.sheet.cell(row=row, column=9, value=test_case['结果预期'])
            
            # 异常情况（设置为空）
            self.sheet.cell(row=row, column=10, value="")
            
            # 异常预期处理结果（设置为空）
            self.sheet.cell(row=row, column=11, value="")
            
            # 执行结果
            self.sheet.cell(row=row, column=12, value=test_case['执行结果'])
            
            # 测试系统
            self.sheet.cell(row=row, column=13, value=test_case['测试系统'])
            
            # 测试团队
            self.sheet.cell(row=row, column=14, value=test_case['测试团队'])
            
            # 关联项目（设置为空）
            self.sheet.cell(row=row, column=15, value="")
        
        # 设置列宽
        self._adjust_column_widths()
        
        # 如果提供了输出文件路径，则保存到文件
        if output_file:
            self.workbook.save(output_file)
            return output_file
        
        # 否则返回内存中的工作簿对象
        return self.workbook
        
    def create_excel_in_memory(self, test_cases: List[Dict[str, Any]]) -> io.BytesIO:
        """在内存中创建Excel文件并返回BytesIO对象"""
        workbook = self.create_excel_from_test_cases(test_cases)
        
        # 将工作簿保存到内存中
        output = io.BytesIO()
        workbook.save(output)
        output.seek(0)  # 重置指针到开头
        
        return output
    
    def _adjust_column_widths(self):
        """自动调整列宽"""
        column_widths = {
            'A': 20,  # 关联功能清单项
            'B': 30,  # 用例名称
            'C': 15,  # 用例类型
            'D': 20,  # 功能模块
            'E': 20,  # 功能点
            'F': 15,  # 用例优先级
            'G': 25,  # 前置条件
            'H': 40,  # 步骤
            'I': 40,  # 结果预期
            'J': 20,  # 异常情况
            'K': 25,  # 异常预期处理结果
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
    
    def convert_xmind_to_excel(self, xmind_file_path: str, output_excel_path: str = None):
        """将XMind文件转换为Excel文件，支持内存处理"""
        from xmind_parser import XMindParser
        
        # 解析XMind文件
        parser = XMindParser(xmind_file_path)
        test_cases = parser.get_test_cases()
        
        # 创建Excel文件
        if output_excel_path:
            return self.create_excel_from_test_cases(test_cases, output_excel_path)
        else:
            return self.create_excel_in_memory(test_cases)