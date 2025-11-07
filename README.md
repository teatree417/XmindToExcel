# XMind转Excel转换器

这是一个将XMind格式的测试用例转换为Excel格式的工具。

## 功能特性

- 解析XMind文件结构
- 提取测试用例信息
- 生成格式化的Excel文件
- 支持自定义字段映射

## 安装依赖

```bash
pip install -r requirements.txt
```

## 使用方法

### 命令行方式

```bash
# 基本用法
python main.py uploadfile/xxxx测试用例123.xmind

# 指定输出文件
python main.py uploadfile/xxxx测试用例123.xmind -o output.xlsx

# 启用调试模式
python main.py uploadfile/xxxx测试用例123.xmind --debug
```

### Python代码方式

```python
from xmind_parser import XMindParser
from excel_converter import ExcelConverter

# 解析XMind文件
parser = XMindParser("uploadfile/xxxx测试用例123.xmind")
test_cases = parser.get_test_cases()

# 转换为Excel
converter = ExcelConverter()
converter.convert_xmind_to_excel("uploadfile/xxxx测试用例123.xmind", "output.xlsx")
```

### 运行示例

```bash
python example.py
```

## XMind文件结构要求

XMind文件需要按照以下结构组织：

- **Root Topic**: Excel文件名
- **第一级Topic**: 功能模块
- **第二级Topic**: 功能点  
- **第三级Topic**: 用例名称
- **第四级Topic**: 步骤
- **第五级Topic**: 前置条件

示例结构：
```
测试xmind转excel测试用例 (Root)
├── 企微工作台 (功能模块)
│   ├── 预售单转正申请 (功能点)
│   │   ├── 已收银状态预售单列表及详情新增"转正申请" (用例名称)
│   │   │   ├── 步骤：1.新增预售单开单并支付... (步骤)
│   │   │   └── 前置条件 (前置条件)
```

## 生成的Excel字段

生成的Excel文件包含以下字段：

1. 关联功能清单项 (功能模块 + 功能点)
2. 用例名称 (功能模块 + 用例名称)
3. 用例类型 (默认: 功能用例)
4. 功能模块
5. 功能点
6. 用例优先级 (默认: 高)
7. 前置条件
8. 步骤
9. 结果预期
10. 异常情况 (默认: 网络、重复提交、大数据量)
11. 异常预期处理结果 (默认: 系统应能正确处理异常情况)
12. 执行结果 (空)
13. 测试系统 (待定)
14. 测试团队 (默认: 厂家)
15. 关联项目 (Root Topic名称)

## 项目结构

```
XmindToExcel/
├── main.py              # 主程序入口
├── xmind_parser.py      # XMind文件解析器
├── excel_converter.py   # Excel转换器
├── example.py           # 使用示例
├── requirements.txt     # 依赖文件
└── README.md           # 说明文档
```

## 注意事项

1. XMind文件必须是有效的.xmind格式
2. 文件结构需要符合上述要求才能正确解析
3. 生成的Excel文件会自动调整列宽和格式
4. 支持中文字符处理

## 故障排除

如果遇到问题，可以：

1. 使用 `--debug` 参数查看详细错误信息
2. 检查XMind文件结构是否符合要求
3. 确保依赖包已正确安装
4. 检查文件路径是否正确