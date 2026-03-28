from transformers import AutoTokenizer, AutoModelForConditionalGeneration
import torch
import logging
from config import MODEL_NAME, MAX_INPUT_LENGTH, MIN_SUMMARY_LENGTH, MAX_SUMMARY_LENGTH, SUMMARY_RATIO

logger = logging.getLogger(__name__)

class SummarizerService:
    def __init__(self):
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        logger.info(f"Initializing Summarizer with model: {MODEL_NAME} on device: {self.device}")
        self.tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
        self.model = AutoModelForConditionalGeneration.from_pretrained(MODEL_NAME)
        self.model.to(self.device)
        self.model.eval()
    
    def _calculate_summary_length(self, input_text: str) -> int:
        """Calculate adaptive summary length based on token count."""
        # Use tokenizer to get actual token count
        inputs = self.tokenizer(input_text, truncation=True, max_length=MAX_INPUT_LENGTH)
        token_count = len(inputs['input_ids'])
        
        # Calculate target tokens as percentage of input tokens
        target_tokens = int(token_count * SUMMARY_RATIO)
        
        # Apply min/max constraints (approximate words to tokens)
        # Note: Usually 1 word is 1.3-1.5 tokens for English
        min_tokens = int(MIN_SUMMARY_LENGTH * 1.3)
        max_tokens = int(MAX_SUMMARY_LENGTH * 1.3)
        
        target_tokens = max(min_tokens, min(target_tokens, max_tokens))
        logger.debug(f"Input tokens: {token_count}, Target tokens: {target_tokens}")
        
        return target_tokens
    
    def summarize(self, text: str) -> str:
        """
        Summarize text using BART model with token-aware adaptive length.
        
        Args:
            text: Input text to summarize
            
        Returns:
            Summarized text
        """
        if not text or not text.strip():
            logger.warning("Empty text provided for summarization.")
            return "No text provided for summarization."
        
        try:
            # Calculate adaptive summary length
            target_tokens = self._calculate_summary_length(text)
            logger.info(f"Summarizing text of length {len(text)} chars (target length: ~{target_tokens} tokens)")
            
            # Tokenize input (T5 requires a "summarize: " prefix)
            inputs = self.tokenizer(
                "summarize: " + text,
                max_length=MAX_INPUT_LENGTH,
                truncation=True,
                padding=True,
                return_tensors="pt"
            ).to(self.device)
            
            # Generate summary (Optimized for CPU speed)
            with torch.no_grad():
                summary_ids = self.model.generate(
                    inputs["input_ids"],
                    max_length=target_tokens + 50,  
                    min_length=min(10, target_tokens // 4),  
                    length_penalty=1.5,
                    num_beams=2,  # Faster on CPU
                    repetition_penalty=3.0,  
                    no_repeat_ngram_size=3,
                    early_stopping=True
                )
            
            # Decode summary
            summary = self.tokenizer.decode(summary_ids[0], skip_special_tokens=True)
            
            # Final cleanup: check for repetitive generation failures
            summary_words = summary.split()
            if len(summary_words) > 5 and len(set(summary_words)) / len(summary_words) < 0.4:
                return "The model produced repetitive output. This usually happens with very noisy input text."
            
            logger.info(f"Summary generated successfully. Length: {len(summary)} characters.")
            return summary
        except Exception as e:
            logger.error(f"Summarization error: {str(e)}")
            return f"Error during summarization: {str(e)}"


# Singleton instance
_summarizer_instance = None

def get_summarizer() -> SummarizerService:
    """Get or create summarizer instance."""
    global _summarizer_instance
    if _summarizer_instance is None:
        _summarizer_instance = SummarizerService()
    return _summarizer_instance

