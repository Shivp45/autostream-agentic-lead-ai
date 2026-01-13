"""
Intent classification for user messages
Classifies into: greeting, product_inquiry, or high_intent
"""
from agent.prompts import INTENT_CLASSIFICATION_PROMPT
from config.settings import settings
from llm.llm_wrapper import LLMWrapper

class IntentClassifier:
    """Classifies user intent"""
    
    def __init__(self, llm_wrapper: LLMWrapper):
        """
        Initialize intent classifier
        
        Args:
            llm_wrapper: LLM wrapper instance
        """
        self.llm = llm_wrapper
    
    def classify(self, user_input: str) -> str:
        """
        Classify user intent
        
        Args:
            user_input: User's message
            
        Returns:
            Intent category: 'greeting', 'product_inquiry', or 'high_intent'
        """
        # First, try keyword-based classification (faster)
        keyword_intent = self._keyword_based_classification(user_input)
        if keyword_intent:
            return keyword_intent
        
        # Fall back to LLM-based classification for ambiguous cases
        return self._llm_based_classification(user_input)
    
    def _keyword_based_classification(self, user_input: str) -> str:
        """
        Fast keyword-based classification
        
        Args:
            user_input: User's message
            
        Returns:
            Intent category or None if ambiguous
        """
        user_input_lower = user_input.lower()
        
        # Check for high-intent keywords first (highest priority)
        high_intent_keywords = settings.INTENT_KEYWORDS["high_intent"]
        for keyword in high_intent_keywords:
            if keyword in user_input_lower:
                return "high_intent"
        
        # Check for product inquiry keywords
        inquiry_keywords = settings.INTENT_KEYWORDS["product_inquiry"]
        for keyword in inquiry_keywords:
            if keyword in user_input_lower:
                return "product_inquiry"
        
        # Check for greeting keywords
        greeting_keywords = settings.INTENT_KEYWORDS["greeting"]
        # Only classify as greeting if it's a short message (< 15 words)
        if len(user_input.split()) < 15:
            for keyword in greeting_keywords:
                if keyword in user_input_lower:
                    return "greeting"
        
        # Return None for ambiguous cases
        return None
    
    def _llm_based_classification(self, user_input: str) -> str:
        """
        LLM-based classification for ambiguous cases
        
        Args:
            user_input: User's message
            
        Returns:
            Intent category
        """
        prompt = INTENT_CLASSIFICATION_PROMPT.format(user_input=user_input)
        
        try:
            response = self.llm.invoke(prompt).strip().lower()
            
            # Validate response
            valid_intents = ["greeting", "product_inquiry", "high_intent"]
            for intent in valid_intents:
                if intent in response:
                    return intent
            
            # Default to product_inquiry if unclear
            return "product_inquiry"
            
        except Exception as e:
            print(f"Error in LLM classification: {e}")
            # Default fallback
            return "product_inquiry"