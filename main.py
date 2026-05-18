from modules.brainstorm import Brainstormer
from modules.outliner import Outliner
from modules.writer import Writer
from modules.illustrator import Illustrator
from utils import get_logger

logger = get_logger("Main")

def main():
    logger.info("Starting Chinese Web Novel Generator...")
    
    # Interactive CLI Flow
    print("==========================================")
    print("欢迎使用 Gemini 中文网络小说生成器")
    print("==========================================")

    # 1. Ideation
    topic = input("请输入小说主题 (直接回车默认为 '系统流'): ") or "系统流"
    brainstormer = Brainstormer()
    ideas_json = brainstormer.generate_ideas(topic)
    
    print("\n--- 生成的创意 ---")
    print(ideas_json)
    
    selected_idea = input("\n请复制您选中的创意描述 (或输入 'auto' 使用第一个): ")
    if selected_idea.lower() == 'auto':
        selected_idea = ideas_json  

    # 2. Outline
    outliner = Outliner()
    print("\n正在构思全书大纲 (这可能需要一些时间，请耐心等待)...")
    global_outline = outliner.generate_global_outline(selected_idea)
    print("\n--- 全局大纲 ---")
    print(global_outline)
    
    save_text(global_outline, "global_outline.md")
    print("大纲已保存至 global_outline.md")

    # 3. Write Chapter 1
    writer = Writer()
    print("\n正在生成第1章细纲...")
    ch1_outline = outliner.generate_chapter_outline(global_outline, 1, context_summary="故事开始。")
    print("\n--- 第1章细纲 ---")
    print(ch1_outline)
    
    print("\n正在撰写第1章正文 (深度思考中)...")
    ch1_content = writer.write_chapter(ch1_outline, context_summary="故事开始。", chapter_num=1)
    
    print("\n--- 第1章正文 ---")
    print(ch1_content[:500] + "...\n(预览截断)")
    
    save_text(ch1_content, "chapter_1.txt")
    print("第1章已保存至 chapter_1.txt")
    
    # 4. Illustration
    illustrator = Illustrator()
    do_image = input("\n需要生成封面吗? (y/n): ")
    if do_image.lower() == 'y':
        print("正在生成封面...")
        title = input("请输入小说标题: ")
        desc = input("请输入画面描述: ")
        illustrator.generate_cover(title, desc)
        print("封面生成请求已发送。")

    print("\n完成！创作流程结束。")

if __name__ == "__main__":
    main()
