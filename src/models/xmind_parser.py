import xmindparser
from typing import Dict, List, Any

class XMindParser:
    """XMind文件解析器 - 将所有topic装入嵌套列表结构"""
    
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
    
    def _build_nested_topic_list(self, topic: Dict[str, Any], current_level: int) -> Dict[str, Any]:
        """递归构建嵌套的topic列表结构"""
        if not topic:
            return {}
        
        # 获取当前topic的标题
        title = self._extract_title(topic)
        
        # 构建当前topic的信息
        topic_info = {
            'title': title,
            'level': current_level,
            'children': []
        }
        
        # 递归处理子topic
        subtopics = topic.get('topics', [])
        if not isinstance(subtopics, list):
            subtopics = [subtopics] if subtopics else []
        
        for subtopic in subtopics:
            child_topic = self._build_nested_topic_list(subtopic, current_level + 1)
            if child_topic:
                topic_info['children'].append(child_topic)
        
        return topic_info
    
    def get_all_topics_as_nested_list(self) -> List[Dict[str, Any]]:
        """获取所有topic的嵌套列表结构"""
        if not self.mindmap_data:
            self.parse_xmind()
        
        nested_topic_list = []
        
        # 遍历所有sheet
        for sheet in self.mindmap_data:
            # 获取根topic
            root_topic = sheet.get('topic', {})
            
            # 构建嵌套列表结构
            sheet_topics = self._build_nested_topic_list(root_topic, 0)
            if sheet_topics:
                nested_topic_list.append({
                    'sheet_title': sheet.get('title', 'Untitled'),
                    'topics': sheet_topics
                })
        
        return nested_topic_list
    
    def get_all_topics_as_flat_list(self) -> List[Dict[str, Any]]:
        """获取所有topic的扁平列表结构（包含层级和路径信息）"""
        if not self.mindmap_data:
            self.parse_xmind()
        
        flat_topic_list = []
        
        def _flatten_topic(topic: Dict[str, Any], current_level: int, current_path: List[str]):
            """递归扁平化topic结构"""
            if not topic:
                return
            
            # 获取当前topic的标题
            title = self._extract_title(topic)
            if title:
                current_path = current_path + [title]
                
                flat_topic_list.append({
                    'title': title,
                    'level': current_level,
                    'path': current_path.copy(),
                    'full_path': ' -> '.join(current_path)
                })
            
            # 递归处理子topic
            subtopics = topic.get('topics', [])
            if not isinstance(subtopics, list):
                subtopics = [subtopics] if subtopics else []
            
            for subtopic in subtopics:
                _flatten_topic(subtopic, current_level + 1, current_path)
        
        # 遍历所有sheet
        for sheet in self.mindmap_data:
            # 获取根topic
            root_topic = sheet.get('topic', {})
            
            # 扁平化处理
            _flatten_topic(root_topic, 0, [])
        
        return flat_topic_list
    
    