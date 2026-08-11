
class DocMindError(Exception):
    """Base class for all DocMind exceptions."""


class InvalidDocumentError(DocMindError):
    """
    Raised when a document cannot be processed.

    Examples:
    - corrupted PDF
    - malformed PDF
    - encrypted PDF
    """


class UnsupportedDocumentError(DocMindError):
    """
    Raised when the uploaded file type is not supported.

    Examples:
    - .docx
    - .png
    - text/plain
    """


class DocumentNotFoundError(DocMindError):
    """
    Raised when a requested document does not exist.
    """

class LLMAuthenticationError(DocMindError):
    """Raised when the LLM provider rejects authentication."""


class LLMRateLimitError(DocMindError):
    """Raised when the LLM provider rate-limits the request."""