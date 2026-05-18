from config import MODEL_FAST, api_call_with_retry
from utils import get_logger

logger = get_logger("ContextManager")

class ContextManager:
    """
    Hierarchical context compression for long novels
    - Recent chapters: Full summaries (last 3-5 chapters)
    - Arc summaries: Compressed summaries per story arc
    - Global context: Overall story direction and key plot points
    """
    
    def __init__(self):
        self.recent_window_size = 2  # Keep last 2 chapters in detail (reduced for speed)
        self.arc_size = 10  # Summarize every 10 chapters into an arc
    
    def build_context(self, chapter_num, chapter_summaries, arc_summaries=None, global_context=""):
        """
        Build hierarchical context for the current chapter
        
        Args:
            chapter_num: Current chapter number
            chapter_summaries: Dict of {chapter_num: summary}
            arc_summaries: Dict of {arc_num: summary}
            global_context: Overall story context
        """
        context_parts = []
        
        # 1. Global Context (always included)
        if global_context:
            context_parts.append(f"【全局背景】\n{global_context}\n")
        
        # 2. Arc Summaries (for completed arcs)
        if arc_summaries:
            arc_text = "\n".join([f"第{arc_num}卷: {summary}" for arc_num, summary in arc_summaries.items()])
            context_parts.append(f"【已完成卷章】\n{arc_text}\n")
        
        # 3. Recent Chapters (detailed)
        recent_start = max(1, chapter_num - self.recent_window_size)
        recent_chapters = []
        for i in range(recent_start, chapter_num):
            if i in chapter_summaries:
                recent_chapters.append(f"第{i}章: {chapter_summaries[i]}")
        
        if recent_chapters:
            context_parts.append(f"【近期剧情】\n" + "\n".join(recent_chapters))
        
        return "\n\n".join(context_parts)
    
    def compress_arc(self, chapter_summaries, arc_start, arc_end):
        """
        Compress multiple chapters into an arc summary
        """
        chapters_text = "\n".join([
            f"第{i}章: {chapter_summaries.get(i, '')}" 
            for i in range(arc_start, arc_end + 1)
            if i in chapter_summaries
        ])
        
        prompt = f"""
        请将以下章节总结压缩为一个简洁的卷章总结（200字以内）。
        
        章节内容：
        {chapters_text}
        
        要求：
        1. 提取核心剧情转折
        2. 保留关键人物关系变化
        3. 突出本卷主要矛盾和解决方案
        """
        
        try:
            response = api_call_with_retry(
                model=MODEL_FAST,
                contents=prompt
            )
            return response.text
        except Exception as e:
            logger.error(f"Error compressing arc: {e}")
            return f"第{arc_start}-{arc_end}章剧情（压缩失败）"
    
    def update_global_context(self, current_global, new_arc_summary, arc_num):
        """
        Update global context with new arc information
        """
        prompt = f"""
        请更新全局故事背景。当前背景如下：
        
        {current_global}
        
        新增卷章信息：
        第{arc_num}卷: {new_arc_summary}
        
        要求：
        1. 保持全局背景简洁（300字以内）
        2. 整合新卷章的关键信息
        3. 保留故事主线和核心矛盾
        """
        
        try:
            response = api_call_with_retry(
                model=MODEL_FAST,
                contents=prompt
            )
            return response.text
        except Exception as e:
            logger.error(f"Error updating global context: {e}")
            return current_global + f"\n第{arc_num}卷: {new_arc_summary}"
