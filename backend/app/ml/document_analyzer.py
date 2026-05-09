"""ML services for document analysis and summarization."""
import logging
from typing import Dict, List, Optional, Tuple
import nltk
from nltk.tokenize import sent_tokenize
from transformers import pipeline
import PyPDF2
from docx import Document as DocxDocument
import json

logger = logging.getLogger(__name__)

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')

try:
    nltk.data.find('corpora/averaged_perceptron_tagger')
except LookupError:
    nltk.download('averaged_perceptron_tagger')


class DocumentAnalyzer:
    """Analyzes documents using NLP and ML models."""

    def __init__(self, model_name: str = "facebook/bart-large-cnn"):
        """Initialize the analyzer with transformers models."""
        self.summarizer = pipeline(
            "summarization",
            model=model_name,
            device=0 if self._cuda_available() else -1
        )
        self.sentiment_analyzer = pipeline(
            "sentiment-analysis",
            model="distilbert-base-uncased-finetuned-sst-2-english",
            device=0 if self._cuda_available() else -1
        )
        self.ner = pipeline(
            "ner",
            model="dbmdz/bert-base-multilingual-cased-ner",
            aggregation_strategy="simple",
            device=0 if self._cuda_available() else -1
        )

    @staticmethod
    def _cuda_available() -> bool:
        """Check if CUDA is available."""
        try:
            import torch
            return torch.cuda.is_available()
        except:
            return False

    def extract_text_from_pdf(self, file_path: str) -> str:
        """Extract text from PDF file."""
        try:
            text = ""
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
            return text.strip()
        except Exception as e:
            logger.error(f"Error extracting text from PDF: {e}")
            raise

    def extract_text_from_docx(self, file_path: str) -> str:
        """Extract text from DOCX file."""
        try:
            doc = DocxDocument(file_path)
            text = "\n".join([para.text for para in doc.paragraphs])
            return text.strip()
        except Exception as e:
            logger.error(f"Error extracting text from DOCX: {e}")
            raise

    def extract_text_from_txt(self, file_path: str) -> str:
        """Extract text from TXT file."""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                return file.read().strip()
        except Exception as e:
            logger.error(f"Error extracting text from TXT: {e}")
            raise

    def extract_text(self, file_path: str, file_type: str) -> str:
        """Extract text based on file type."""
        if file_type == "pdf":
            return self.extract_text_from_pdf(file_path)
        elif file_type == "docx":
            return self.extract_text_from_docx(file_path)
        elif file_type == "txt":
            return self.extract_text_from_txt(file_path)
        else:
            raise ValueError(f"Unsupported file type: {file_type}")

    def summarize(
        self,
        text: str,
        max_length: int = 150,
        min_length: int = 50
    ) -> str:
        """Generate summary of text."""
        try:
            # Split text into chunks if too long
            sentences = sent_tokenize(text)
            if len(sentences) < 3:
                return text

            # BART model works better with longer texts
            if len(text.split()) < 50:
                return text

            summary = self.summarizer(
                text,
                max_length=max_length,
                min_length=min_length,
                do_sample=False
            )
            return summary[0]['summary_text']
        except Exception as e:
            logger.error(f"Error in summarization: {e}")
            return text

    def extract_key_points(self, text: str, num_points: int = 5) -> List[str]:
        """Extract key points from text using sentence scoring."""
        try:
            sentences = sent_tokenize(text)
            if len(sentences) <= num_points:
                return sentences

            # Simple scoring based on sentence position and length
            scores = {}
            for i, sentence in enumerate(sentences):
                # Prefer first and middle sentences
                position_score = 1 / (i + 1)
                length_score = len(sentence.split()) / 50
                scores[sentence] = position_score + length_score

            # Sort and return top sentences in order
            top_sentences = sorted(
                scores.items(),
                key=lambda x: x[1],
                reverse=True
            )[:num_points]

            # Return in original order
            return [sent for sent in sentences if sent in [s[0] for s in top_sentences]]
        except Exception as e:
            logger.error(f"Error extracting key points: {e}")
            return []

    def analyze_sentiment(self, text: str) -> Dict[str, any]:
        """Analyze sentiment of text."""
        try:
            # Split into chunks if text is too long
            max_chunk_length = 512
            words = text.split()
            chunks = []
            current_chunk = []

            for word in words:
                current_chunk.append(word)
                if len(current_chunk) >= max_chunk_length:
                    chunks.append(" ".join(current_chunk))
                    current_chunk = []

            if current_chunk:
                chunks.append(" ".join(current_chunk))

            # Analyze each chunk
            sentiments = [self.sentiment_analyzer(chunk)[0] for chunk in chunks]

            # Aggregate sentiments
            positive = sum(1 for s in sentiments if s['label'] == 'POSITIVE')
            negative = sum(1 for s in sentiments if s['label'] == 'NEGATIVE')

            overall_sentiment = 'POSITIVE' if positive > negative else (
                'NEGATIVE' if negative > positive else 'NEUTRAL'
            )

            avg_score = sum(s['score'] for s in sentiments) / len(sentiments)

            return {
                "sentiment": overall_sentiment,
                "confidence": avg_score,
                "positive_count": positive,
                "negative_count": negative,
                "neutral_count": len(sentiments) - positive - negative
            }
        except Exception as e:
            logger.error(f"Error in sentiment analysis: {e}")
            return {"sentiment": "UNKNOWN", "confidence": 0}

    def extract_entities(self, text: str) -> List[Dict[str, str]]:
        """Extract named entities from text."""
        try:
            # Split into chunks
            sentences = sent_tokenize(text)
            entities = []

            for sentence in sentences[:10]:  # Limit to first 10 sentences for performance
                if len(sentence.split()) > 512:
                    continue
                try:
                    sentence_entities = self.ner(sentence)
                    entities.extend(sentence_entities)
                except:
                    continue

            # Remove duplicates
            unique_entities = []
            seen = set()
            for entity in entities:
                key = (entity['word'].lower(), entity['entity'])
                if key not in seen:
                    seen.add(key)
                    unique_entities.append(entity)

            return unique_entities
        except Exception as e:
            logger.error(f"Error in entity extraction: {e}")
            return []

    def analyze_document(
        self,
        text: str,
        file_path: Optional[str] = None,
        file_type: Optional[str] = None
    ) -> Dict[str, any]:
        """Complete document analysis."""
        try:
            # Extract text if file path provided
            if file_path and file_type:
                text = self.extract_text(file_path, file_type)

            result = {
                "success": True,
                "text_length": len(text.split()),
                "summary": self.summarize(text),
                "key_points": self.extract_key_points(text),
                "sentiment": self.analyze_sentiment(text),
                "entities": self.extract_entities(text)
            }

            return result
        except Exception as e:
            logger.error(f"Error in document analysis: {e}")
            return {
                "success": False,
                "error": str(e)
            }


# Global analyzer instance
_analyzer_instance = None


def get_analyzer():
    """Get or create document analyzer instance."""
    global _analyzer_instance
    if _analyzer_instance is None:
        _analyzer_instance = DocumentAnalyzer()
    return _analyzer_instance
