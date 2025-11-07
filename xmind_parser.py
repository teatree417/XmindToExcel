import xmindparser
from typing import Dict, List, Any

class XMindParser:
    """XMind文件解析器 - 基于层级结构的解析"""
    
    def __init__(self, xmind_file_path: str):
        self.xmind_file_path = xmind_file_path
        self.mindmap_data = None
        
    def parse_xmind(self) -> List[Dict[str, Any]]:
        """解析XMind文件"""
        try:
            # 使用xmindparser库解析
            self.mindmap_data = xmindparser.xmind_to_dict(self.xmind_file_path)
            return self.mindmap_data
                
        except Exception as e:
            raise Exception(f"解析XMind文件失败: {e}")
    
    def _extract_title(self, topic: Dict[str, Any]) -> str:
        """从topic中提取标题"""
        if not topic:
            return ""
        
        # xmindparser库中标题可能在'title'字段中
        title = topic.get('title', '')
        if title:
            return self._ensure_string(title)
        
        # 或者可能在'text'字段中
        text = topic.get('text', '')
        if text:
            return self._ensure_string(text)
        
        # 或者可能在'content'字段中
        content = topic.get('content', '')
        if content:
            return self._ensure_string(content)
        
        # 如果以上都没有，尝试从'label'字段获取
        label = topic.get('label', '')
        if label:
            return self._ensure_string(label)
            
        # 如果所有字段都为空，返回空字符串而不是默认值
        return ""
    
    def _ensure_string(self, value: Any) -> str:
        """确保返回字符串类型"""
        if value is None:
            return ""
        return str(value)
    
    def _get_all_topics_by_level(self, topic: Dict[str, Any], current_level: int, target_level: int, result: List[Dict[str, Any]]):
        """递归获取指定层级的所有topic（包含标题和路径信息）"""
        if current_level == target_level:
            title = self._extract_title(topic)
            if title:
                result.append({
                    'title': title,
                    'level': current_level,
                    'path': []  # 稍后填充路径信息
                })
            return
        
        # 递归处理子topic
        subtopics = topic.get('topics', [])
        if not isinstance(subtopics, list):
            subtopics = [subtopics] if subtopics else []
        
        for subtopic in subtopics:
            self._get_all_topics_by_level(subtopic, current_level + 1, target_level, result)
    
    def _build_topic_hierarchy(self, topic: Dict[str, Any], current_level: int, current_path: List[str], hierarchy: List[Dict[str, Any]]):
        """构建完整的topic层级结构"""
        if not topic:
            return
        
        # 获取当前topic的标题
        title = self._extract_title(topic)
        if title:
            current_path = current_path + [title]
            
            hierarchy.append({
                'title': title,
                'level': current_level,
                'path': current_path.copy()
            })
        
        # 递归处理子topic
        subtopics = topic.get('topics', [])
        if not isinstance(subtopics, list):
            subtopics = [subtopics] if subtopics else []
        
        for subtopic in subtopics:
            self._build_topic_hierarchy(subtopic, current_level + 1, current_path, hierarchy)
    
    def get_test_cases(self) -> List[Dict[str, Any]]:
        """从XMind结构中提取测试用例"""
        if not self.mindmap_data:
            self.parse_xmind()
        
        test_cases = []
        
        # 遍历所有sheet
        for sheet in self.mindmap_data:
            # 获取根topic
            root_topic = sheet.get('topic', {})
            
            # 构建完整的层级结构
            hierarchy = []
            self._build_topic_hierarchy(root_topic, 0, [], hierarchy)
            
            # 按层级分组topic - 根据实际XMind文件结构调整层级识别
            level_0_topics = [t for t in hierarchy if t['level'] == 0]  # 根节点（空）
            level_1_topics = [t for t in hierarchy if t['level'] == 1]  # "xxxx测试用例"
            level_2_topics = [t for t in hierarchy if t['level'] == 2]  # 主模块（如"票税协同"）
            level_3_topics = [t for t in hierarchy if t['level'] == 3]  # 子模块（如"上传发票详情"）
            level_4_topics = [t for t in hierarchy if t['level'] == 4]  # 功能模块（如"费用收据红冲流程"）
            level_5_topics = [t for t in hierarchy if t['level'] == 5]  # 功能点（如"1.核对费用应冲金额..."）
            level_6_topics = [t for t in hierarchy if t['level'] == 6]  # 步骤
            level_7_topics = [t for t in hierarchy if t['level'] == 7]  # 结果预期

            
            # 为每个功能模块和功能点组合创建测试用例
            for module_topic in level_3_topics:  # 遍历功能模块（第2层）
                # 功能模块名称应该是其父级（第2层）的标题
                module_name = module_topic['path'][2] if len(module_topic['path']) >= 2 else module_topic['title']
                
                # 找到该模块下的所有功能点
                matching_features = []
                for feature_topic in level_3_topics:
                    if len(feature_topic['path']) >= 3 and feature_topic['path'][1] == module_name:
                        matching_features.append(feature_topic)
                
                # 为每个功能点创建测试用例
                for feature_topic in matching_features:
                    feature_name = feature_topic['title']
                    
                    # 如果功能点标题为空，跳过该功能点
                    if not feature_name:
                        continue
                    
                    # 找到该功能点下的步骤和结果预期
                    steps = ""
                    expected_results = ""
                    
                    # 查找匹配的步骤（第4层）
                    for step_topic in level_4_topics:
                        if len(step_topic['path']) >= 4:
                            steps = step_topic['title']
                            break
                    
                    # 查找匹配的结果预期（第5层）
                    for result_topic in level_5_topics:
                        if len(result_topic['path']) >= 5:
                            expected_results = result_topic['title']
                            break
                    # 查找匹配的前置条件（第6层）
                    print('111')
                    preconditions = ""
                    for precondition_topic in level_6_topics:
                        if len(precondition_topic['path']) >= 6:
                            preconditions = precondition_topic['title']
                            break
                    # 用例名称根据主模块名称和功能点名称组合
                                       
                    case_name = f"{module_name} - {feature_name}"
                    
                    # 构建测试用例
                    test_case = {
                        '用例名称': case_name,
                        '用例类型': '功能用例',
                        '功能模块': module_name,
                        '功能点': feature_name,
                        '用例优先级': '高',
                        '前置条件': preconditions,
                        '步骤': steps,
                        '结果预期': expected_results,
                        '异常情况': '',
                        '异常预期处理结果': '',
                        '执行结果': '',
                        '测试系统': '',
                        '测试团队': '厂家',
                        '关联项目': ''
                    }
                    test_cases.append(test_case)
        
        return test_cases
    
    