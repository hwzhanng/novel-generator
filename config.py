import os
import time
from google import genai
from google.genai import types
import random

# Load API Keys (support multiple keys for rotation)
# 优先读取父目录的共享 apikey.txt，然后是本地的
SHARED_API_KEY_FILE = None
LOCAL_API_KEY_FILE = os.path.join(os.path.dirname(__file__), "apikey.txt")

def load_api_keys():
    """Load multiple API keys from apikey.txt (one per line)
    优先读取父目录的共享 apikey.txt，然后是本地的
    """
    keys = []
    
    # 优先从共享文件加载
    if SHARED_API_KEY_FILE and os.path.exists(SHARED_API_KEY_FILE):
        with open(SHARED_API_KEY_FILE, "r", encoding="utf-8") as f:
            for line in f:
                key = line.strip()
                if key and not key.startswith('#'):
                    keys.append(key)
        if keys:
            print(f"[API] 从共享配置加载了 {len(keys)} 个 API Key")
    
    # 如果共享文件没有，从本地加载
    if not keys and os.path.exists(LOCAL_API_KEY_FILE):
        with open(LOCAL_API_KEY_FILE, "r", encoding="utf-8") as f:
            for line in f:
                key = line.strip()
                if key and not key.startswith('#'):
                    keys.append(key)
        if keys:
            print(f"[API] 从本地配置加载了 {len(keys)} 个 API Key")
    
    # Fallback to environment variable
    if not keys:
        env_key = os.environ.get("GOOGLE_API_KEY")
        if env_key:
            keys.append(env_key)
            print("[API] 从环境变量加载了 API Key")
    
    return keys


API_KEYS = load_api_keys()

if not API_KEYS:
    raise ValueError("API Key not found! Please ensure 'apikey.txt' exists or GOOGLE_API_KEY is set.")

# API Key rotation state
_current_key_index = 0
_cached_client = None
_cached_key_index = -1

def get_client():
    """Get a client with API key rotation - reuses client for same key to avoid 'client closed' errors"""
    global _current_key_index, _cached_client, _cached_key_index
    
    key_index = _current_key_index % len(API_KEYS)
    
    # Only create a new client if the key has changed
    if _cached_client is None or _cached_key_index != key_index:
        key = API_KEYS[key_index]
        
        # Log which key is being used (masked for security)
        print(f"[API轮询] 使用API Key #{key_index + 1}/{len(API_KEYS)} (密钥: {key[:8]}...{key[-4:]})")
        
        _cached_client = genai.Client(api_key=key)
        _cached_key_index = key_index
    
    return _cached_client

def rotate_api_key():
    """Manually rotate to the next API key. Call this after a successful request or on rate limit."""
    global _current_key_index, _cached_client
    _current_key_index += 1
    _cached_client = None  # Force client recreation on next get_client() call

def get_current_key_info():
    """Get info about the current API key rotation state"""
    return {
        "total_keys": len(API_KEYS),
        "next_key_index": _current_key_index % len(API_KEYS) + 1,
        "total_calls": _current_key_index
    }

# Note: Do NOT pre-create a client here - each module should call get_client() for rotation

# Model Definitions (使用 Flash 模型，配额更宽松)
MODEL_TEXT = "gemini-3-flash-preview"     # Flash 模型配额更宽松
MODEL_FAST = "gemini-3-flash-preview"     # For fast summarization
MODEL_IMAGE = "gemini-3-pro-image-preview"  # For image generation

# Available models for selection
AVAILABLE_MODELS = {
    "text": [
        "gemini-3-pro-preview",      # Gemini 3 Pro (推荐用于写作)
        "gemini-3-flash-preview",    # Gemini 3 Flash (推荐用于总结)
        "gemini-2.0-flash-thinking-exp-01-21",  # Gemini 2.0 Thinking
        "gemini-2.0-flash-exp",      # Gemini 2.0 Flash
        "gemini-1.5-pro-002",        # Gemini 1.5 Pro
        "gemini-1.5-flash-002"       # Gemini 1.5 Flash
    ],
    "image": [
        "gemini-3-pro-image-preview",  # Gemini 3 Image (推荐)
        "imagen-3.0-generate-001"      # Imagen 3.0
    ]
}

# Thinking Configs
THINKING_HIGH = types.ThinkingConfig(thinking_level="high")
THINKING_LOW = types.ThinkingConfig(thinking_level="low")

# Common Configs
def get_config(thinking=True, thinking_level="high", temperature=1.0, system_instruction=None):
    config_params = {"temperature": temperature}
    
    if thinking and "thinking" in MODEL_TEXT:
        if thinking_level not in ["high", "low"]:
            thinking_level = "high"
        config_params["thinking_config"] = types.ThinkingConfig(thinking_level=thinking_level)
    
    if system_instruction:
        config_params["system_instruction"] = system_instruction
    
    return types.GenerateContentConfig(**config_params)

def update_models(text_model=None, fast_model=None, image_model=None):
    """Update model selections"""
    global MODEL_TEXT, MODEL_FAST, MODEL_IMAGE
    if text_model:
        MODEL_TEXT = text_model
    if fast_model:
        MODEL_FAST = fast_model
    if image_model:
        MODEL_IMAGE = image_model

def api_call_with_retry(model, contents, config=None, max_retries=8, base_delay=3.0):
    """
    Make an API call with automatic retry on errors.
    Handles: 503 overloaded, 429 rate limit, connection errors, timeouts.
    
    Args:
        model: The model to use
        contents: The prompt/contents to send
        config: Optional GenerateContentConfig
        max_retries: Maximum number of retry attempts (default 8)
        base_delay: Base delay in seconds (default 3.0)
    
    Returns:
        The response object on success
        
    Raises:
        The last exception if all retries fail
    """
    import random
    last_exception = None
    
    for attempt in range(max_retries + 1):
        try:
            client = get_client()
            if config:
                response = client.models.generate_content(
                    model=model,
                    contents=contents,
                    config=config
                )
            else:
                response = client.models.generate_content(
                    model=model,
                    contents=contents
                )
            
            # Success! Rotate to next key for next request
            rotate_api_key()
            return response
            
        except Exception as e:
            last_exception = e
            error_str = str(e).lower()
            
            # 识别可重试的错误类型
            is_rate_limit = "429" in str(e) or "rate limit" in error_str or "resource_exhausted" in error_str
            is_server_error = "503" in str(e) or "500" in str(e) or "overloaded" in error_str or "unavailable" in error_str
            is_network_error = (
                "connection" in error_str or 
                "timeout" in error_str or 
                "reset" in error_str or
                "refused" in error_str or
                "network" in error_str or
                "ssl" in error_str or
                "temporarily" in error_str
            )
            
            is_retryable = is_rate_limit or is_server_error or is_network_error
            
            if is_retryable and attempt < max_retries:
                # 根据错误类型调整延迟
                if is_rate_limit:
                    # 429 错误需要更长的等待时间
                    delay = base_delay * (2 ** min(attempt, 4)) + random.uniform(1, 5)
                    error_type = "配额限制"
                elif is_network_error:
                    # 网络错误用较短延迟快速重试
                    delay = base_delay + random.uniform(0.5, 2)
                    error_type = "网络波动"
                else:
                    # 服务器错误
                    delay = base_delay * (1.5 ** attempt) + random.uniform(0.5, 2)
                    error_type = "服务器忙碌"
                
                print(f"[API重试] {error_type}，{delay:.1f}秒后重试 (尝试 {attempt + 1}/{max_retries + 1})")
                time.sleep(delay)
                rotate_api_key()  # Try a different key
            else:
                rotate_api_key()
                raise
    
    # Should not reach here, but just in case
    raise last_exception
