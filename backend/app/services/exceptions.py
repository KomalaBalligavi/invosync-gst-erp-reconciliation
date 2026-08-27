"""Custom service exceptions for InvoSync."""


class GeminiServiceError(Exception):
    """Raised when Google Gemini API is unconfigured, unavailable, or encounters an execution error.
    
    InvoSync operates in a Gemini-First AI-Agentic architecture with zero fallback.
    """
    def __init__(self, message: str = "Google Gemini API is required for InvoSync AI-agentic operations. Please configure GEMINI_API_KEY in your environment."):
        super().__init__(message)
        self.message = message
