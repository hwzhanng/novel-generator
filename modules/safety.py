class SafetyChecker:
    @staticmethod
    def check_content(text):
        # Basic keyword check
        banned_keywords = ["违禁词1", "违禁词2"] # Placeholder list
        for word in banned_keywords:
            if word in text:
                return False, f"Contains banned word: {word}"
        
        return True, "Safe"
