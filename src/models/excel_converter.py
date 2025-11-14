import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill
from typing import List, Dict, Any
import io

class ExcelConverter:
    """Excel转换器"""
    
    def __init__(self):
        self.workbook = None
        self.sheet = None
        
    def create_excel_from_topics(self, topics: List[Dict[str, Any]], output_file: str = None) -> str:
        """从topic数据创建Excel文件，支持内存处理"""
        # 创建工作簿和工作表
        self.workbook = openpyxl.Workbook()
        self.sheet = self.workbook.active
        self.sheet.title = "XMind Topics"
        
        # 设置表头
        headers = [
            '层级',
            '标题',
            '完整路径',
            '路径层级1',
            '路径层级2', 
            '路径层级3',
            '路径层级4',
            '路径层级5',
            '路径层级6',
            '路径层级7'
        ]
        
        # 写入表头
        for col, header in enumerate(headers, 1):
            cell = self.sheet.cell(row=1, column=col, value=header)
            # 设置表头样式
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
            cell.alignment = Alignment(horizontal="center", vertical="center")
        
        # 写入topic数据
        for row, topic in enumerate(topics, 2):
            # 层级
            self.sheet.cell(row=row, column=1, value=topic['level'])
            
            # 标题
            self.sheet.cell(row=row, column=2, value=topic['title'])
            
            # 完整路径
            self.sheet.cell(row=row, column=3, value=topic['full_path'])
            
            # 路径层级1-7
            path = topic['path']
            for i in range(1, 8):
                if i <= len(path):
                    self.sheet.cell(row=row, column=3+i, value=path[i-1])
                else:
                    self.sheet.cell(row=row, column=3+i, value="")
        
        # 设置列宽
        self._adjust_column_widths()
        
        # 如果提供了输出文件路径，则保存到文件
        if output_file:
            self.workbook.save(output_file)
            return output_file
        
        # 否则返回内存中的工作簿对象
        return self.workbook
        
    def create_excel_in_memory(self, topics: List[Dict[str, Any]]) -> io.BytesIO:
        """在内存中创建Excel文件并返回BytesIO对象"""
        workbook = self.create_excel_from_topics(topics)
        
        # 将工作簿保存到内存中
        output = io.BytesIO()
        workbook.save(output)
        output.seek(0)  # 重置指针到开头
        
        return output
    
    def _adjust_column_widths(self):
        """自动调整列宽"""
        column_widths = {
            'A': 10,  # 层级
            'B': 40,  # 标题
            'C': 80,  # 完整路径
            'D': 25,  # 路径层级1
            'E': 25,  # 路径层级2
            'F': 25,  # 路径层级3
            'G': 25,  # 路径层级4
            'H': 25,  # 路径层级5
            'I': 25,  # 路径层级6
            'J': 25   # 路径层级7
        }
        
        for col, width in column_widths.items():
            self.sheet.column_dimensions[col].width = width
        
        # 设置文本自动换行
        for row in self.sheet.iter_rows():
            for cell in row:
                cell.alignment = Alignment(wrap_text=True, vertical="top")
    
    def convert_xmind_to_excel(self, xmind_file_path: str, output_excel_path: str = None):
        """将XMind文件转换为Excel文件，支持内存处理"""
        from .xmind_parser import XMindParser
        
        # 解析XMind文件
        parser = XMindParser(xmind_file_path)
        flat_topics = parser.get_all_topics_as_flat_list()
        
        # 创建Excel文件
        if output_excel_path:
            return self.create_excel_from_topics(flat_topics, output_excel_path)
        else:
            return self.create_excel_in_memory(flat_topics)