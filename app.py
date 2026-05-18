import streamlit as st
import json
import os
from modules.brainstorm import Brainstormer
from modules.outliner import Outliner
from modules.writer import Writer
from modules.illustrator import Illustrator
from modules.project_manager import ProjectManager
from modules.context_manager import ContextManager
from utils import save_text, load_text

# Page Config
st.set_page_config(
    page_title="Gemini 小说生成器",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Enhanced CSS
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Noto+Serif+SC:wght@400;700&family=Roboto:wght@300;400;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Roboto', sans-serif;
    }
    
    h1, h2, h3 {
        font-family: 'Noto Serif SC', serif !important;
        color: #2c3e50;
    }
    
    .stButton>button {
        width: 100%;
        border-radius: 8px;
        height: 3em;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    
    .block-container {
        padding-top: 2rem;
        max-width: 1000px;
    }
    
    .hero-box {
        padding: 3rem 2rem;
        border-radius: 15px;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        text-align: center;
        margin-bottom: 2rem;
    }
    
    .project-card {
        padding: 1.5rem;
        border-radius: 10px;
        background-color: #ffffff;
        border: 1px solid #e0e0e0;
        margin-bottom: 1rem;
        transition: box-shadow 0.3s ease;
    }
    
    .project-card:hover {
        box-shadow: 0 4px 12px rgba(0,0,0,0.1);
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'current_project_id' not in st.session_state:
    st.session_state.current_project_id = None
if 'view' not in st.session_state:
    st.session_state.view = 'home'
if 'model_choice' not in st.session_state:
    st.session_state.model_choice = 'Gemini 3 Pro (推荐)'
if 'thinking_level' not in st.session_state:
    st.session_state.thinking_level = '低'  # Default to low for speed
if 'temperature' not in st.session_state:
    st.session_state.temperature = 1.0
if 'default_chapters' not in st.session_state:
    st.session_state.default_chapters = 50

pm = ProjectManager()
brainstormer = Brainstormer()
outliner = Outliner()
writer = Writer()
illustrator = Illustrator()
context_mgr = ContextManager()

# Sidebar Settings
with st.sidebar:
    st.title("⚙️ 设置")
    
    with st.expander("模型配置", expanded=True):
        st.session_state.model_choice = st.selectbox(
            "模型选择", 
            ["Gemini 3 Pro (推荐)", "Gemini 3 Flash (快速)"],
            index=0 if st.session_state.model_choice == "Gemini 3 Pro (推荐)" else 1,
            key="model_select"
        )
        st.session_state.thinking_level = st.select_slider(
            "思考深度", 
            ["低", "高"], 
            value=st.session_state.thinking_level,
            key="thinking_select",
            help="低=快速生成，高=更深思考但较慢"
        )
        st.info(f"当前: {st.session_state.model_choice} | 思考: {st.session_state.thinking_level}")
    
    with st.expander("生成参数"):
        st.session_state.temperature = st.slider(
            "创意度", 
            0.0, 2.0, 
            st.session_state.temperature,
            key="temp_slider",
            help="越高越有创意但可能不稳定"
        )
        st.caption("💡 技巧：推荐 0.8-1.2 获得最佳连贯性")
    
    st.divider()
    
    if st.button("⚙️ 高级设置"):
        st.session_state.view = 'settings'
        st.rerun()
    
    if st.button("📚 我的作品库"):
        st.session_state.view = 'library'
        st.rerun()
    
    if st.button("🎨 封面工坊"):
        st.session_state.view = 'cover_studio'
        st.rerun()
    
    if st.button("🏠 返回首页"):
        st.session_state.view = 'home'
        st.session_state.current_project_id = None
        st.rerun()

# Main Content
if st.session_state.view == 'settings':
    st.title("⚙️ 高级设置")
    
    tab_api, tab_prompts = st.tabs(["🔑 API配置", "📝 提示词管理"])
    
    with tab_api:
        st.subheader("API密钥配置")
        
        st.info("💡 支持多个API密钥轮询调用，每行一个密钥")
        
        # Load current keys
        current_keys = ""
        if os.path.exists("apikey.txt"):
            with open("apikey.txt", 'r') as f:
                current_keys = f.read()
        
        new_keys = st.text_area(
            "Google GenAI API Keys (每行一个)",
            value=current_keys,
            height=150,
            help="从 https://aistudio.google.com/apikey 获取\n支持多个密钥，系统会自动轮询使用"
        )
        
        if st.button("💾 保存API密钥"):
            with open("apikey.txt", 'w') as f:
                f.write(new_keys)
            st.success("✅ API密钥已保存！")
            st.info("⚠️ 请重启应用以使新密钥生效")
        
        # Show API rotation status
        st.divider()
        st.subheader("🔄 API轮询状态")
        
        from config import API_KEYS, get_current_key_info
        
        key_info = get_current_key_info()
        col_s1, col_s2, col_s3 = st.columns(3)
        with col_s1:
            st.metric("已配置密钥数", f"{key_info['total_keys']} 个")
        with col_s2:
            st.metric("下一个使用", f"第 {key_info['next_key_index']} 号")
        with col_s3:
            st.metric("累计调用次数", f"{key_info['total_calls']} 次")
        
        if key_info['total_keys'] > 1:
            st.success(f"✅ 轮询已启用！系统将在 {key_info['total_keys']} 个API密钥之间轮换使用")
        else:
            st.warning("⚠️ 只有1个API密钥，建议添加多个密钥以分散请求压力")
        
        # Show key list (masked)
        with st.expander("查看已配置的密钥"):
            for i, key in enumerate(API_KEYS):
                masked_key = f"{key[:8]}...{key[-4:]}" if len(key) > 12 else "***"
                st.code(f"Key #{i+1}: {masked_key}")
        
        st.divider()
        
        st.subheader("模型配置")
        
        from config import AVAILABLE_MODELS, MODEL_TEXT, MODEL_FAST, MODEL_IMAGE, update_models
        
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("**写作模型（高质量）**")
            selected_text_model = st.selectbox(
                "选择模型",
                AVAILABLE_MODELS["text"],
                index=AVAILABLE_MODELS["text"].index(MODEL_TEXT) if MODEL_TEXT in AVAILABLE_MODELS["text"] else 0,
                key="text_model"
            )
            st.caption(f"当前: {MODEL_TEXT}")
            
        with col2:
            st.markdown("**快速模型（总结）**")
            selected_fast_model = st.selectbox(
                "选择模型",
                AVAILABLE_MODELS["text"],
                index=AVAILABLE_MODELS["text"].index(MODEL_FAST) if MODEL_FAST in AVAILABLE_MODELS["text"] else 1,
                key="fast_model"
            )
            st.caption(f"当前: {MODEL_FAST}")
        
        st.markdown("**图像生成模型**")
        selected_image_model = st.selectbox(
            "选择模型",
            AVAILABLE_MODELS["image"],
            index=AVAILABLE_MODELS["image"].index(MODEL_IMAGE) if MODEL_IMAGE in AVAILABLE_MODELS["image"] else 0,
            key="image_model"
        )
        st.caption(f"当前: {MODEL_IMAGE}")
        
        if st.button("🔄 应用模型配置"):
            update_models(selected_text_model, selected_fast_model, selected_image_model)
            st.success("✅ 模型配置已更新！")
            st.warning("⚠️ 配置仅在当前会话有效，重启后恢复默认")
    
    with tab_prompts:
        st.subheader("提示词管理")
        st.caption("查看和编辑各个生成步骤的提示词模板")
        
        from prompts import get_all_prompts, update_prompt
        
        all_prompts = get_all_prompts()
        
        prompt_names = {
            "brainstorm": "💡 创意构思",
            "global_outline": "📝 全局大纲",
            "chapter_outline": "📄 章节细纲",
            "chapter_content": "✍️ 章节正文",
            "system_instruction": "🎯 系统指令",
            "chapter_summary": "📋 章节总结",
            "arc_compression": "🗜️ 卷章压缩",
            "global_context_update": "🔄 上下文更新"
        }
        
        selected_prompt = st.selectbox(
            "选择要编辑的提示词",
            list(prompt_names.keys()),
            format_func=lambda x: prompt_names[x]
        )
        
        st.markdown(f"### {prompt_names[selected_prompt]}")
        
        current_prompt = all_prompts[selected_prompt]
        
        edited_prompt = st.text_area(
            "提示词内容",
            value=current_prompt,
            height=400,
            help="使用 {变量名} 来标记动态内容"
        )
        
        col_p1, col_p2 = st.columns(2)
        with col_p1:
            if st.button("💾 保存修改", use_container_width=True):
                update_prompt(selected_prompt, edited_prompt)
                
                # Save to file
                import prompts
                with open("prompts.py", 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # Update the specific prompt in file (simplified - in production use proper parsing)
                st.success("✅ 提示词已更新！")
                st.warning("⚠️ 修改仅在当前会话有效，重启后会恢复默认值")
        
        with col_p2:
            if st.button("🔄 恢复默认", use_container_width=True):
                st.info("请重启应用以恢复默认提示词")

elif st.session_state.view == 'home':
    # Hero Section
    st.markdown("""
    <div class='hero-box'>
        <h1 style='color: white; margin-bottom: 0.5rem;'>📚 AI 小说生成器</h1>
        <p style='font-size: 1.1rem; opacity: 0.9;'>一键创作，让灵感成为现实</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Initialize session state for topic input
    if 'topic_input_value' not in st.session_state:
        st.session_state.topic_input_value = ""
    if 'generate_random_topic' not in st.session_state:
        st.session_state.generate_random_topic = False
    
    # Handle pending random topic generation BEFORE widget instantiation
    if st.session_state.generate_random_topic:
        st.session_state.generate_random_topic = False
        import random
        # Predefined list of popular novel themes
        random_topics = [
            "末日求生", "修仙逆袭", "星际冒险", "都市重生", "系统流", 
            "穿越异界", "无敌流", "赘婿逆袭", "网游竞技", "灵气复苏",
            "诸天万界", "从零开始", "神豪系统", "武侠江湖", "科技霸主",
            "召唤流", "鉴宝捡漏", "医道圣手", "娱乐圈", "直播种田",
            "废材逆袭", "龙族血脉", "全职高手", "机甲世界", "克苏鲁",
            "模拟人生", "规则怪谈", "盗墓探险", "悬疑推理", "玄幻仙侠",
            "都市异能", "魔法学院", "末世丧尸", "时空穿梭", "商战风云"
        ]
        generated_topic = random.choice(random_topics)
        st.session_state.topic_input_value = generated_topic
    
    # Main Input Area
    col1, col2 = st.columns([4, 1])
    
    with col1:
        topic_input = st.text_input(
            "输入你的小说主题",
            value=st.session_state.topic_input_value,
            placeholder="例如：末日求生、修仙逆袭、星际冒险...",
            label_visibility="collapsed"
        )
        # Update session state when user types
        st.session_state.topic_input_value = topic_input
    
    with col2:
        if st.button("🎲 随机主题", use_container_width=True):
            st.session_state.generate_random_topic = True
            st.rerun()

    # New Project Details
    col_opt1, col_opt2 = st.columns([1, 1])
    with col_opt1:
        chapter_count = st.number_input(
            "📚 计划创作章节数", 
            min_value=1, 
            max_value=200, 
            value=st.session_state.default_chapters,
            help="大纲将根据此数量进行精准规划。建议：短篇(10-20), 中篇(30-50), 长篇(60-100+)"
        )
    with col_opt2:
        st.caption("💡 提示：")
        st.write(f"预计总字数: **{chapter_count * 3000 // 10000}万 - {chapter_count * 3500 // 10000}万** 字")

    st.divider()
    
    # Start Button
    if st.button("✨ 开始创作", type="primary", use_container_width=True):
        if not topic_input:
            st.error("请先输入主题或使用随机主题")
        else:
            # Create new project with specific chapter count
            project_id, metadata = pm.create_project(topic_input, chapter_count)
            st.session_state.current_project_id = project_id
            st.session_state.view = 'generating'
            st.rerun()

elif st.session_state.view == 'generating':
    project_id = st.session_state.current_project_id
    metadata = pm.get_project(project_id)
    
    # Update runtime settings from sidebar
    from runtime_settings import runtime_settings
    runtime_settings.update_from_session_state(st.session_state)
    
    # Display current settings
    st.info(f"🎯 当前设置: {st.session_state.model_choice} | 思考深度: {st.session_state.thinking_level} | 创意度: {st.session_state.temperature}")
    
    # Warning about interruption
    st.warning("⚠️ 生成进行中...切换到其他页面不会中断任务,但可能无法看到实时进度")
    
    st.title(f"📖 正在创作:{metadata['topic']}")
    
    # Pause control
    if 'pause_requested' not in st.session_state:
        st.session_state.pause_requested = False
    
    col_ctrl1, col_ctrl2 = st.columns([1, 4])
    with col_ctrl1:
        if not st.session_state.pause_requested:
            if st.button("⏸️ 暂停", type="secondary", use_container_width=True):
                st.session_state.pause_requested = True
                st.rerun()
        else:
            st.info("⏸️ 暂停请求已发送，等待当前章节完成...")
    
    status_container = st.status("🚀 创作引擎启动中...", expanded=True)
    progress_bar = st.progress(0)
    
    # Detect missing chapters (including gaps in the middle)
    existing_chapter_nums = set(int(k) for k in metadata.get('chapters', {}).keys())
    all_chapter_nums = set(range(1, metadata['total_chapters'] + 1))
    missing_chapters = sorted(all_chapter_nums - existing_chapter_nums)
    
    # Determine if this is a fresh start or resume
    is_fresh_start = len(existing_chapter_nums) == 0
    
    if missing_chapters:
        if is_fresh_start:
            st.info(f"开始创作全新小说，共 {metadata['total_chapters']} 章")
        else:
            st.info(f"检测到 {len(missing_chapters)} 个待写章节: {', '.join(map(str, missing_chapters[:10]))}" +
                   (f"... 等" if len(missing_chapters) > 10 else ""))
    
    # 1. Generate Idea (skip if resuming)
    if is_fresh_start:
        status_container.write("🧠 **构思创意中...**")
        ideas = brainstormer.generate_ideas(metadata['topic'])
        
        if not ideas:
            st.error("❌ 创意生成失败，请检查网络连接或API配额")
            st.info("💡 可能的原因：API密钥无效、网络问题、配额用尽")
            if st.button("🔄 重试"):
                st.rerun()
            st.stop()
            
        pm.update_project(project_id, {"idea": ideas})
        status_container.write("✅ 创意完成")
        progress_bar.progress(0.1)
    else:
        ideas = metadata.get('idea', '')
        progress_bar.progress(0.1)
    
    # 2. Generate Outline (skip if exists)
    if not metadata.get('outline'):
        status_container.write("📝 **构建大纲中...**")
        max_retries = 3
        outline = None
        
        for attempt in range(max_retries):
            try:
                outline = outliner.generate_global_outline(ideas, total_chapters=metadata['total_chapters'])
                if outline:
                    break
                status_container.warning(f"⚠️ 大纲生成返回空值，重试 {attempt + 1}/{max_retries}...")
            except Exception as e:
                status_container.error(f"❌ 大纲生成失败 (尝试 {attempt + 1}/{max_retries}): {str(e)}")
                if attempt < max_retries - 1:
                    import time
                    time.sleep(2 ** attempt)  # Exponential backoff
        
        if not outline:
            st.error("❌ 大纲生成失败，请稍后重试或减少章节数")
            st.info("💡 建议：检查API密钥、网络连接，或尝试减少章节数")
            if st.button("🔄 重试"):
                st.rerun()
            st.stop()
            
        pm.save_outline(project_id, outline)
        status_container.write("✅ 大纲完成")
        progress_bar.progress(0.2)
    else:
        # Load existing outline
        with open(metadata['outline'], 'r', encoding='utf-8') as f:
            outline = f.read()
        status_container.write("✅ 使用已有大纲")
        progress_bar.progress(0.2)
    
    # 3. Write Chapters with Hierarchical Context
    chapter_summaries = {}
    arc_summaries = {}
    global_context = f"主题：{metadata['topic']}\n核心创意：{ideas[:500]}"
    
    # Load existing summaries from cache
    summaries_cache_path = os.path.join("projects", project_id, "summaries_cache.json")
    if os.path.exists(summaries_cache_path):
        with open(summaries_cache_path, 'r', encoding='utf-8') as f:
            cached_summaries = json.load(f)
            chapter_summaries = {int(k): v for k, v in cached_summaries.items()}
        status_container.write(f"✅ 已加载 {len(chapter_summaries)} 个章节的缓存摘要")
    
    progress_step = 0.7 / max(len(missing_chapters), 1)
    current_progress = 0.2
    
    st.subheader("📜 生成进度")
    chapter_display = st.empty()
    stats_display = st.empty()
    
    # Chapter viewer (collapsible)
    with st.expander("📖 查看已生成章节", expanded=False):
        viewer_metadata = pm.get_project(project_id)
        if viewer_metadata.get('chapters'):
            chapter_nums = sorted([int(k) for k in viewer_metadata['chapters'].keys()])
            selected_ch = st.selectbox(
                "选择章节",
                chapter_nums,
                format_func=lambda x: f"第 {x} 章 ({viewer_metadata['chapters'][str(x)].get('word_count', 0)} 字)"
            )
            
            if selected_ch:
                ch_path = viewer_metadata['chapters'][str(selected_ch)]['path']
                if os.path.exists(ch_path):
                    with open(ch_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                    st.markdown(f"**第 {selected_ch} 章**")
                    st.text_area("章节内容", content, height=300, disabled=True, label_visibility="collapsed")
        else:
            st.info("还没有生成章节")
    
    # Generate missing chapters in order
    completed_count = 0
    for i in missing_chapters:
        # Check pause request
        if st.session_state.pause_requested:
            status_container.update(label="⏸️ 已暂停", state="complete", expanded=False)
            st.info(f"✅ 已在第 {i} 章前暂停。可以稍后继续创作。")
            st.session_state.pause_requested = False
            break
        
        status_container.write(f"✍️ **第 {i} 章撰写中...**")
        
        # Build hierarchical context
        context = context_mgr.build_context(i, chapter_summaries, arc_summaries, global_context)
        
        # If filling a gap (next chapter already exists), add connection hints
        next_chapter_path = os.path.join("projects", project_id, f"chapter_{i+1}.txt")
        if os.path.exists(next_chapter_path):
            with open(next_chapter_path, 'r', encoding='utf-8') as f:
                next_content = f.read()
            next_opening = next_content[:500] if len(next_content) > 500 else next_content
            context += f"\n\n【重要：这是补全章节，需要与下一章衔接】\n【第{i+1}章开头内容】:\n{next_opening}..."
        
        # Generate chapter with retry
        max_retries = 3
        content = None
        
        for attempt in range(max_retries):
            try:
                ch_outline = outliner.generate_chapter_outline(outline, i, context)
                if not ch_outline:
                    status_container.warning(f"⚠️ 第 {i} 章细纲生成失败,重试 {attempt + 1}/{max_retries}...")
                    if attempt < max_retries - 1:
                        import time
                        wait_time = 5 * (attempt + 1)  # 5, 10, 15 seconds
                        status_container.info(f"等待 {wait_time} 秒后重试...")
                        time.sleep(wait_time)
                    continue
                    
                content = writer.write_chapter(ch_outline, context, i)
                if content:
                    break
                    
                status_container.warning(f"⚠️ 第 {i} 章内容生成失败,重试 {attempt + 1}/{max_retries}...")
            except Exception as e:
                status_container.error(f"❌ API调用失败 (尝试 {attempt + 1}/{max_retries}): {str(e)}")
                if attempt < max_retries - 1:
                    import time
                    wait_time = 5 * (attempt + 1)  # 5, 10, 15 seconds
                    status_container.info(f"等待 {wait_time} 秒后重试...")
                    time.sleep(wait_time)
        
        if content:
            pm.save_chapter(project_id, i, content)
            
            # Summarize chapter
            summary = writer.summarize_chapter(content)
            chapter_summaries[i] = summary
            
            # Save summaries cache to disk (for resume without re-generating)
            summaries_cache_path = os.path.join("projects", project_id, "summaries_cache.json")
            with open(summaries_cache_path, 'w', encoding='utf-8') as f:
                json.dump({str(k): v for k, v in chapter_summaries.items()}, f, ensure_ascii=False, indent=2)
            
            # Display progress - reload metadata to get updated word counts
            updated_metadata = pm.get_project(project_id)
            total_words = sum([ch.get('word_count', 0) for ch in updated_metadata.get('chapters', {}).values()])
            completed_count += 1
            chapter_display.success(f"✅ 第 {i} 章完成 ({len(content)} 字)")
            stats_display.info(f"📊 累计字数: {total_words:,} | 进度: {completed_count}/{len(missing_chapters)} (本次) | 总进度: {len(updated_metadata['chapters'])}/{metadata['total_chapters']}")
            
            # Arc compression (every 10 chapters) - only if we have a complete arc
            if i % 10 == 0 and all(j in chapter_summaries for j in range(i-9, i+1)):
                status_container.write(f"🔄 压缩第 {i-9}-{i} 章为卷章总结...")
                arc_num = i // 10
                arc_summary = context_mgr.compress_arc(chapter_summaries, i-9, i)
                arc_summaries[arc_num] = arc_summary
                
                # Update global context
                global_context = context_mgr.update_global_context(global_context, arc_summary, arc_num)
                
                # Clear old chapter summaries to save memory
                for j in range(i-9, i-2):
                    if j in chapter_summaries:
                        del chapter_summaries[j]
        else:
            # Chapter generation failed - stop and let user decide
            chapter_display.error(f"❌ 第 {i} 章生成失败（3次重试均失败）")
            
            # Create placeholder summary from outline to help subsequent chapters if user continues
            if outline:
                # Extract relevant outline section for this chapter
                placeholder_summary = f"【第{i}章待补全】根据大纲，本章应该继续推进剧情发展。"
                chapter_summaries[i] = placeholder_summary
                # Save to cache so subsequent chapters have some context
                summaries_cache_path = os.path.join("projects", project_id, "summaries_cache.json")
                with open(summaries_cache_path, 'w', encoding='utf-8') as f:
                    json.dump({str(k): v for k, v in chapter_summaries.items()}, f, ensure_ascii=False, indent=2)
            
            st.error(f"⚠️ 第 {i} 章生成失败！为保证连贯性，已暂停生成。")
            st.info("💡 可能原因：API配额用尽、网络问题、请求过于频繁")
            
            col_retry, col_skip, col_pause = st.columns(3)
            with col_retry:
                if st.button("🔄 重试本章", use_container_width=True, key=f"retry_{i}"):
                    st.rerun()
            with col_skip:
                if st.button("⏭️ 跳过本章继续", use_container_width=True, key=f"skip_{i}"):
                    st.warning("⚠️ 跳过章节可能影响连贯性，建议稍后使用'补全缺失'功能")
                    # Continue to next chapter - the loop will handle it
                    continue
            with col_pause:
                if st.button("⏸️ 暂停创作", use_container_width=True, key=f"pause_{i}"):
                    st.session_state.pause_requested = True
            
            # Stop here and wait for user action
            st.stop()
        
        current_progress += progress_step
        progress_bar.progress(min(current_progress, 0.9))
    
    
    # Check if all chapters are complete now
    final_metadata = pm.get_project(project_id)
    all_complete = len(final_metadata.get('chapters', {})) >= metadata['total_chapters']
    
    if not st.session_state.pause_requested:
        if all_complete:
            pm.update_project(project_id, {"status": "已完成"})
            progress_bar.progress(1.0)
            status_container.update(label="🎉 创作完成!", state="complete", expanded=False)
            
            st.balloons()
            
            # Final stats
            total_words = sum([ch.get('word_count', 0) for ch in final_metadata['chapters'].values()])
            st.success(f"小说已生成完毕!总计 {total_words:,} 字")
        else:
            # Still have missing chapters
            remaining = metadata['total_chapters'] - len(final_metadata['chapters'])
            progress_bar.progress(0.9)
            status_container.update(label=f"⚠️ 本次完成，还有 {remaining} 章待写", state="complete", expanded=False)
            
            total_words = sum([ch.get('word_count', 0) for ch in final_metadata['chapters'].values()])
            st.info(f"📊 当前进度: {len(final_metadata['chapters'])}/{metadata['total_chapters']} 章 | 累计 {total_words:,} 字")
            st.warning(f"⚠️ 还有 {remaining} 章未完成，可再次点击继续创作")
    else:
        # Paused - keep status as "创作中"
        total_words = sum([ch.get('word_count', 0) for ch in final_metadata['chapters'].values()])
        st.info(f"📊 当前进度: {len(final_metadata['chapters'])}/{metadata['total_chapters']} 章 | 累计 {total_words:,} 字")
        st.success("✅ 已暂停!可以随时返回继续创作。")
    
    # Cover Generation Option
    st.divider()
    st.subheader("🎨 生成封面")
    
    col_c1, col_c2 = st.columns(2)
    with col_c1:
        cover_title = st.text_input("封面标题", value=metadata['topic'])
    with col_c2:
        cover_desc = st.text_area("封面描述", "根据小说主题设计一个吸引人的封面")
    
    if st.button("生成封面", use_container_width=True):
        with st.spinner("正在绘制封面..."):
            illustrator.generate_cover(cover_title, cover_desc)
            st.success("封面生成请求已发送！")
    
    if st.button("📚 查看作品库", type="primary", use_container_width=True):
        st.session_state.view = 'library'
        st.rerun()

elif st.session_state.view == 'library':
    st.title("📚 我的作品库")
    
    projects = pm.list_projects()
    
    if not projects:
        st.info("还没有作品，去首页创作第一本小说吧！")
    else:
        for project in projects:
            with st.container():
                st.markdown(f"""
                <div class='project-card'>
                    <h3>{project['topic']}</h3>
                    <p><strong>状态:</strong> {project['status']} | <strong>章节:</strong> {len(project.get('chapters', {}))} | <strong>创建时间:</strong> {project['created_at'][:10]}</p>
                </div>
                """, unsafe_allow_html=True)
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    if st.button("📖 查看", key=f"view_{project['id']}"):
                        st.session_state.current_project_id = project['id']
                        st.session_state.view = 'detail'
                        st.rerun()
                with col2:
                    if st.button("📥 导出", key=f"export_{project['id']}"):
                        # Export to single file
                        export_content = f"# {project['topic']}\n\n"
                        export_content += f"创建时间: {project['created_at'][:10]}\n"
                        export_content += f"总章节: {len(project.get('chapters', {}))}\n\n"
                        export_content += "---\n\n"
                        
                        # Add all chapters
                        for ch_num in sorted([int(k) for k in project.get('chapters', {}).keys()]):
                            ch_path = project['chapters'][str(ch_num)]['path']
                            if os.path.exists(ch_path):
                                with open(ch_path, 'r', encoding='utf-8') as f:
                                    content = f.read()
                                    export_content += f"## 第 {ch_num} 章\n\n{content}\n\n---\n\n"
                        
                        # Save export
                        export_path = os.path.join("projects", project['id'], f"{project['topic']}_完整版.txt")
                        with open(export_path, 'w', encoding='utf-8') as f:
                            f.write(export_content)
                        
                        st.success(f"✅ 已导出至: {export_path}")
                        
                        # Offer download
                        st.download_button(
                            label="💾 下载",
                            data=export_content,
                            file_name=f"{project['topic']}.txt",
                            mime="text/plain",
                            key=f"download_{project['id']}"
                        )
                with col3:
                    if st.button("🗑️ 删除", key=f"del_{project['id']}"):
                        pm.delete_project(project['id'])
                        st.rerun()

elif st.session_state.view == 'detail':
    project_id = st.session_state.current_project_id
    metadata = pm.get_project(project_id)
    
    if not metadata:
        st.error("项目不存在")
        st.session_state.view = 'library'
        st.rerun()
    
    # Header
    st.title(f"📖 {metadata['topic']}")
    
    col_info1, col_info2, col_info3 = st.columns(3)
    with col_info1:
        st.metric("状态", metadata['status'])
    with col_info2:
        total_words = sum([ch.get('word_count', 0) for ch in metadata.get('chapters', {}).values()])
        st.metric("总字数", f"{total_words:,}")
    with col_info3:
        st.metric("章节数", f"{len(metadata.get('chapters', {}))}/{metadata['total_chapters']}")
    
    st.divider()
    
    # Tabs for different content
    tab_chapters, tab_outline, tab_idea, tab_cover = st.tabs(["📚 章节列表", "📝 大纲", "💡 创意", "🎨 封面"])
    
    with tab_chapters:
        if not metadata.get('chapters'):
            st.info("还没有章节内容")
        else:
            # Chapter selector
            chapter_nums = sorted([int(k) for k in metadata['chapters'].keys()])
            selected_chapter = st.selectbox(
                "选择章节",
                chapter_nums,
                format_func=lambda x: f"第 {x} 章 ({metadata['chapters'][str(x)].get('word_count', 0)} 字)"
            )
            
            # Display chapter content
            if selected_chapter:
                ch_path = metadata['chapters'][str(selected_chapter)]['path']
                if os.path.exists(ch_path):
                    with open(ch_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                    
                    st.markdown(f"### 第 {selected_chapter} 章")
                    st.markdown(f"""
                    <div style="background-color: #f8f9fa; padding: 20px; border-radius: 10px; line-height: 1.8; font-family: 'Noto Serif SC', serif;">
                        {content.replace(chr(10), '<br>')}
                    </div>
                    """, unsafe_allow_html=True)
                    
                    # Edit option
                    with st.expander("✏️ 编辑章节"):
                        edited_content = st.text_area("章节内容", content, height=400, key=f"edit_{selected_chapter}")
                        if st.button("💾 保存修改"):
                            with open(ch_path, 'w', encoding='utf-8') as f:
                                f.write(edited_content)
                            st.success("保存成功！")
                            st.rerun()
    
    with tab_outline:
        if metadata.get('outline'):
            with open(metadata['outline'], 'r', encoding='utf-8') as f:
                outline = f.read()
            st.markdown(outline)
        else:
            st.info("还没有大纲")
    
    with tab_idea:
        if metadata.get('idea'):
            st.markdown(metadata['idea'])
        else:
            st.info("还没有创意记录")
    
    with tab_cover:
        st.subheader("🎨 小说封面")
        
        # Check if cover already exists
        cover_path = os.path.join("projects", project_id, "cover.png")
        
        if os.path.exists(cover_path):
            st.image(cover_path, caption=f"《{metadata['topic']}》封面", width=400)
            st.success("✅ 封面已生成")
            
            # Download button
            with open(cover_path, 'rb') as f:
                cover_data = f.read()
            st.download_button(
                label="💾 下载封面",
                data=cover_data,
                file_name=f"{metadata['topic']}_封面.png",
                mime="image/png"
            )
            
            if st.button("🔄 重新生成封面", key="regen_cover"):
                st.session_state.cover_project_id = project_id
                st.session_state.view = 'generating_cover'
                st.rerun()
        else:
            st.info("📝 还没有封面，点击下方按钮生成")
            
            # Cover description input
            cover_desc = st.text_area(
                "封面描述（可选）",
                value=metadata.get('idea', '')[:200] if metadata.get('idea') else f"一本关于{metadata['topic']}的精彩小说",
                height=100,
                help="描述封面想要的风格和元素，留空则自动根据小说内容生成"
            )
            
            if st.button("🎨 生成封面", type="primary", use_container_width=True, key="gen_cover"):
                st.session_state.cover_project_id = project_id
                st.session_state.cover_description = cover_desc
                st.session_state.view = 'generating_cover'
                st.rerun()
    
    # Detect missing chapters
    existing_chapters = set(int(k) for k in metadata.get('chapters', {}).keys())
    all_chapters = set(range(1, metadata['total_chapters'] + 1))
    missing_chapters = sorted(all_chapters - existing_chapters)
    
    # Show missing chapters warning
    if missing_chapters:
        st.warning(f"⚠️ 检测到 {len(missing_chapters)} 个缺失章节: {', '.join(map(str, missing_chapters[:10]))}" + 
                   (f"... 等共 {len(missing_chapters)} 章" if len(missing_chapters) > 10 else ""))
    
    # Action buttons
    st.divider()
    col_act1, col_act2, col_act3, col_act4 = st.columns(4)
    
    with col_act1:
        if st.button("📥 导出完整版", use_container_width=True):
            # Export logic (same as library)
            export_content = f"# {metadata['topic']}\n\n"
            export_content += f"创建时间: {metadata['created_at'][:10]}\n"
            export_content += f"总字数: {sum([ch.get('word_count', 0) for ch in metadata.get('chapters', {}).values()]):,}\n\n"
            export_content += "---\n\n"
            
            for ch_num in sorted([int(k) for k in metadata.get('chapters', {}).keys()]):
                ch_path = metadata['chapters'][str(ch_num)]['path']
                if os.path.exists(ch_path):
                    with open(ch_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                        export_content += f"## 第 {ch_num} 章\n\n{content}\n\n---\n\n"
            
            st.download_button(
                label="💾 下载完整小说",
                data=export_content,
                file_name=f"{metadata['topic']}_完整版.txt",
                mime="text/plain",
                use_container_width=True
            )
    
    with col_act2:
        if metadata['status'] != '已完成' and st.button("▶️ 继续创作", use_container_width=True):
            st.session_state.view = 'generating'
            st.rerun()
    
    with col_act3:
        # Show "补全缺失" button only if there are missing chapters
        if missing_chapters:
            if st.button(f"🔧 补全缺失 ({len(missing_chapters)}章)", use_container_width=True, type="primary"):
                st.session_state.missing_chapters = missing_chapters
                st.session_state.view = 'filling_gaps'
                st.rerun()
        else:
            st.success("✅ 章节完整")
    
    with col_act4:
        if st.button("🔙 返回作品库", use_container_width=True):
            st.session_state.view = 'library'
            st.rerun()

elif st.session_state.view == 'filling_gaps':
    # Gap filling mode - generate missing chapters
    project_id = st.session_state.current_project_id
    metadata = pm.get_project(project_id)
    missing_chapters = st.session_state.get('missing_chapters', [])
    
    if not missing_chapters:
        st.info("没有缺失章节需要补全")
        st.session_state.view = 'detail'
        st.rerun()
    
    # Update runtime settings from sidebar
    from runtime_settings import runtime_settings
    runtime_settings.update_from_session_state(st.session_state)
    
    st.title(f"🔧 补全缺失章节: {metadata['topic']}")
    st.info(f"🎯 当前设置: {st.session_state.model_choice} | 思考深度: {st.session_state.thinking_level}")
    st.warning(f"📋 需要补全的章节: {', '.join(map(str, missing_chapters))} (共 {len(missing_chapters)} 章)")
    
    # Load outline
    outline = ""
    if metadata.get('outline') and os.path.exists(metadata['outline']):
        with open(metadata['outline'], 'r', encoding='utf-8') as f:
            outline = f.read()
    
    # Load summaries cache
    summaries_cache_path = os.path.join("projects", project_id, "summaries_cache.json")
    chapter_summaries = {}
    if os.path.exists(summaries_cache_path):
        with open(summaries_cache_path, 'r', encoding='utf-8') as f:
            cached = json.load(f)
            chapter_summaries = {int(k): v for k, v in cached.items()}
    
    status_container = st.status("🔧 开始补全缺失章节...", expanded=True)
    progress_bar = st.progress(0)
    chapter_display = st.empty()
    stats_display = st.empty()
    
    ideas = metadata.get('idea', '')
    global_context = f"主题：{metadata['topic']}\n核心创意：{ideas[:500] if ideas else ''}"
    
    total_missing = len(missing_chapters)
    completed = 0
    
    for i in missing_chapters:
        status_container.write(f"✍️ **正在补全第 {i} 章 ({completed + 1}/{total_missing})...**")
        
        # Build context from surrounding chapters - enhanced for gap filling
        context_parts = [global_context]
        context_parts.append(f"\n【重要提示】这是补全缺失的第{i}章，需要承接前文并与后续章节内容衔接。\n")
        
        # Get summaries of nearby chapters (前后各2章)
        for nearby in range(max(1, i - 2), min(metadata['total_chapters'] + 1, i + 3)):
            if nearby != i and nearby in chapter_summaries:
                position = "前" if nearby < i else "后"
                context_parts.append(f"【{position}文第{nearby}章摘要】: {chapter_summaries[nearby]}")
        
        # For gap filling: read the END of previous chapter for smooth transition
        prev_chapter_path = os.path.join("projects", project_id, f"chapter_{i-1}.txt")
        if i > 1 and os.path.exists(prev_chapter_path):
            with open(prev_chapter_path, 'r', encoding='utf-8') as f:
                prev_content = f.read()
            # Get last 500 chars of previous chapter
            prev_ending = prev_content[-500:] if len(prev_content) > 500 else prev_content
            context_parts.append(f"\n【第{i-1}章结尾内容（需要承接）】:\n...{prev_ending}")
        
        # For gap filling: read the BEGINNING of next chapter for connection
        next_chapter_path = os.path.join("projects", project_id, f"chapter_{i+1}.txt")
        if i < metadata['total_chapters'] and os.path.exists(next_chapter_path):
            with open(next_chapter_path, 'r', encoding='utf-8') as f:
                next_content = f.read()
            # Get first 500 chars of next chapter
            next_opening = next_content[:500] if len(next_content) > 500 else next_content
            context_parts.append(f"\n【第{i+1}章开头内容（需要铺垫）】:\n{next_opening}...")
        
        context = "\n\n".join(context_parts)
        
        # Generate chapter with retry
        max_retries = 3
        content = None
        
        for attempt in range(max_retries):
            try:
                ch_outline = outliner.generate_chapter_outline(outline, i, context)
                if not ch_outline:
                    status_container.warning(f"⚠️ 第 {i} 章细纲生成失败,重试 {attempt + 1}/{max_retries}...")
                    continue
                    
                content = writer.write_chapter(ch_outline, context, i)
                if content:
                    break
                    
                status_container.warning(f"⚠️ 第 {i} 章内容生成失败,重试 {attempt + 1}/{max_retries}...")
            except Exception as e:
                status_container.error(f"❌ API调用失败 (尝试 {attempt + 1}/{max_retries}): {str(e)}")
                if attempt < max_retries - 1:
                    import time
                    time.sleep(5 * (attempt + 1))
        
        if content:
            pm.save_chapter(project_id, i, content)
            
            # Summarize and cache
            summary = writer.summarize_chapter(content)
            chapter_summaries[i] = summary
            
            # Save to cache
            with open(summaries_cache_path, 'w', encoding='utf-8') as f:
                json.dump({str(k): v for k, v in chapter_summaries.items()}, f, ensure_ascii=False, indent=2)
            
            completed += 1
            chapter_display.success(f"✅ 第 {i} 章补全完成 ({len(content)} 字)")
            
            # Update stats
            updated_metadata = pm.get_project(project_id)
            total_words = sum([ch.get('word_count', 0) for ch in updated_metadata.get('chapters', {}).values()])
            stats_display.info(f"📊 累计字数: {total_words:,} | 已补全: {completed}/{total_missing}")
        else:
            chapter_display.error(f"⚠️ 第 {i} 章补全失败")
        
        progress_bar.progress(completed / total_missing)
    
    # Complete
    progress_bar.progress(1.0)
    status_container.update(label=f"🎉 补全完成! 成功补全 {completed}/{total_missing} 章", state="complete", expanded=False)
    
    if completed == total_missing:
        st.balloons()
        st.success(f"✅ 所有缺失章节已补全!")
        # Check if all chapters are now complete
        updated_metadata = pm.get_project(project_id)
        if len(updated_metadata.get('chapters', {})) >= metadata['total_chapters']:
            pm.update_project(project_id, {"status": "已完成"})
    else:
        st.warning(f"⚠️ 部分章节补全失败，可以再次尝试补全")
    
    if st.button("📖 返回作品详情", type="primary", use_container_width=True):
        st.session_state.view = 'detail'
        st.rerun()

elif st.session_state.view == 'generating_cover':
    # Cover generation view - independent from novel generation
    project_id = st.session_state.get('cover_project_id')
    
    if not project_id:
        st.error("未找到项目信息")
        st.session_state.view = 'library'
        st.rerun()
    
    metadata = pm.get_project(project_id)
    if not metadata:
        st.error("项目不存在")
        st.session_state.view = 'library'
        st.rerun()
    
    st.title(f"🎨 生成封面: 《{metadata['topic']}》")
    
    # Get cover description
    cover_desc = st.session_state.get('cover_description', f"一本关于{metadata['topic']}的精彩小说")
    
    # Show generation status
    status_container = st.status("🎨 正在生成封面...", expanded=True)
    
    status_container.write("📝 准备封面描述...")
    status_container.write(f"描述: {cover_desc[:100]}...")
    
    status_container.write("🖼️ 调用图片生成 API...")
    status_container.info("💡 提示：封面生成约需 30-60 秒，比例为 3:4")
    
    # Generate cover
    save_dir = os.path.join("projects", project_id)
    cover_path = illustrator.generate_cover(
        title=metadata['topic'],
        description=cover_desc,
        project_id=project_id,
        save_dir=save_dir
    )
    
    if cover_path and os.path.exists(cover_path):
        status_container.update(label="🎉 封面生成成功!", state="complete", expanded=False)
        
        st.balloons()
        
        # Display the generated cover
        st.image(cover_path, caption=f"《{metadata['topic']}》封面 (3:4)", width=400)
        
        st.success("✅ 封面已生成并保存!")
        
        # Download button
        with open(cover_path, 'rb') as f:
            cover_data = f.read()
        st.download_button(
            label="💾 下载封面",
            data=cover_data,
            file_name=f"{metadata['topic']}_封面.png",
            mime="image/png",
            use_container_width=True
        )
        
        # Update project metadata
        pm.update_project(project_id, {"cover": cover_path})
        
    else:
        status_container.update(label="❌ 封面生成失败", state="error", expanded=True)
        st.error("封面生成失败，请重试")
        st.info("💡 可能原因：API 连接问题、配额不足")
        
        if st.button("🔄 重试", use_container_width=True):
            st.rerun()
    
    # Navigation buttons
    col_nav1, col_nav2 = st.columns(2)
    with col_nav1:
        if st.button("📖 返回作品详情", use_container_width=True):
            st.session_state.view = 'detail'
            st.rerun()
    with col_nav2:
        if st.button("📚 返回作品库", use_container_width=True):
            st.session_state.view = 'library'
            st.rerun()

elif st.session_state.view == 'cover_studio':
    # Cover Studio - standalone cover generation interface
    st.title("🎨 封面工坊")
    st.caption("为您的小说作品生成精美封面，支持 3:4 比例的高清封面图")
    
    # List all projects
    projects = pm.list_projects()
    
    if not projects:
        st.info("📝 还没有任何作品，请先创作一本小说")
        if st.button("🏠 返回首页创作", type="primary", use_container_width=True):
            st.session_state.view = 'home'
            st.rerun()
    else:
        # Project selector
        st.subheader("📚 选择作品")
        
        # Create project options with status
        project_options = {p['id']: f"《{p['topic']}》 - {p['status']} ({len(p.get('chapters', {}))}章)" for p in projects}
        
        selected_project_id = st.selectbox(
            "选择要生成封面的小说",
            options=list(project_options.keys()),
            format_func=lambda x: project_options[x],
            key="cover_studio_project"
        )
        
        if selected_project_id:
            selected_project = pm.get_project(selected_project_id)
            
            st.divider()
            
            # Show project info
            col_info1, col_info2 = st.columns(2)
            with col_info1:
                st.markdown(f"### 《{selected_project['topic']}》")
                st.write(f"**状态**: {selected_project['status']}")
                total_words = sum([ch.get('word_count', 0) for ch in selected_project.get('chapters', {}).values()])
                st.write(f"**字数**: {total_words:,} 字")
                st.write(f"**章节**: {len(selected_project.get('chapters', {}))}/{selected_project['total_chapters']} 章")
            
            with col_info2:
                # Check if cover exists
                cover_path = os.path.join("projects", selected_project_id, "cover.png")
                if os.path.exists(cover_path):
                    st.image(cover_path, caption="当前封面", width=200)
                else:
                    st.info("📝 暂无封面")
            
            st.divider()
            
            # Cover description
            st.subheader("✨ 封面设计")
            
            # Get idea for default description
            default_desc = selected_project.get('idea', '')[:300] if selected_project.get('idea') else f"一本精彩的{selected_project['topic']}小说"
            
            cover_description = st.text_area(
                "封面描述",
                value=default_desc,
                height=150,
                help="详细描述封面的风格、元素、氛围等，AI 将根据描述生成封面"
            )
            
            # Style options
            col_style1, col_style2 = st.columns(2)
            with col_style1:
                style_preset = st.selectbox(
                    "风格预设",
                    ["自动", "玄幻仙侠", "都市现代", "科幻未来", "古风武侠", "悬疑暗黑", "热血战斗", "唯美浪漫"],
                    key="cover_style"
                )
            with col_style2:
                st.info(f"📐 封面比例: 3:4\n🖼️ 分辨率: 2K")
            
            # Enhance description with style
            if style_preset != "自动":
                style_hints = {
                    "玄幻仙侠": "仙气飘渺，云海缭绕，剑光闪烁，东方奇幻风格",
                    "都市现代": "现代都市背景，时尚干练，摩天大楼，霓虹灯光",
                    "科幻未来": "未来科技感，星际太空，机械元素，赛博朋克风格",
                    "古风武侠": "古典中国风，侠客剑影，山水意境，水墨画风格",
                    "悬疑暗黑": "暗黑神秘氛围，阴影对比强烈，悬疑惊悚感",
                    "热血战斗": "动感十足，热血沸腾，战斗场面，力量感强",
                    "唯美浪漫": "柔和色调，浪漫氛围，唯美细腻，情感丰富"
                }
                enhanced_desc = f"{cover_description}\n\n风格要求：{style_hints.get(style_preset, '')}"
            else:
                enhanced_desc = cover_description
            
            st.divider()
            
            # Generate button
            if st.button("🎨 生成封面", type="primary", use_container_width=True):
                st.session_state.cover_project_id = selected_project_id
                st.session_state.cover_description = enhanced_desc
                st.session_state.current_project_id = selected_project_id
                st.session_state.view = 'generating_cover'
                st.rerun()
            
            # Quick actions
            col_act1, col_act2 = st.columns(2)
            with col_act1:
                if st.button("📖 查看作品详情", use_container_width=True):
                    st.session_state.current_project_id = selected_project_id
                    st.session_state.view = 'detail'
                    st.rerun()
            with col_act2:
                if os.path.exists(cover_path):
                    with open(cover_path, 'rb') as f:
                        st.download_button(
                            label="💾 下载当前封面",
                            data=f.read(),
                            file_name=f"{selected_project['topic']}_封面.png",
                            mime="image/png",
                            use_container_width=True
                        )

