from modules.brainstorm import Brainstormer
from modules.outliner import Outliner
from modules.writer import Writer
from modules.illustrator import Illustrator
from utils import save_text

def run_test():
    print("TEST: Starting automated verification...")
    
    # 1. Idea
    print("TEST: Generating Ideas...")
    brainstormer = Brainstormer()
    ideas = brainstormer.generate_ideas(topic="末世求生")
    if not ideas:
        print("TEST FAILED: No ideas generated")
        return
    print("TEST: Idea generated successfully.")
    
    # 2. Outline
    print("TEST: Generating Outline...")
    outliner = Outliner()
    # Mock idea selection by just using the whole text or a dummy string if parsing was strictly required
    selected_idea = ideas 
    global_outline = outliner.generate_global_outline(selected_idea, total_chapters=3) # Short outline for test
    if not global_outline:
        print("TEST FAILED: No outline generated")
        return
    save_text(global_outline, "test_outline.md")
    print("TEST: Outline generated successfully.")

    # 3. Write Chapter
    print("TEST: Writing Chapter 1...")
    writer = Writer()
    ch1_outline = outliner.generate_chapter_outline(global_outline, 1, context_summary="Start")
    if not ch1_outline:
        print("TEST FAILED: Chapter outline failed")
        return
        
    content = writer.write_chapter(ch1_outline, context_summary="Start", chapter_num=1)
    if not content:
        print("TEST FAILED: Writing failed")
        return
    
    save_text(content, "test_chapter1.txt")
    print(f"TEST: Chapter 1 written ({len(content)} chars).")

    print("TEST PASSED: Full flow verified.")

if __name__ == "__main__":
    run_test()
