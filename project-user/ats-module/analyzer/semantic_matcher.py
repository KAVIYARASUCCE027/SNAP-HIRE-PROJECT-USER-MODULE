import os
import warnings

os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"
os.environ["TRANSFORMERS_VERBOSITY"] = "error"
warnings.filterwarnings("ignore", category=FutureWarning)
warnings.filterwarnings("ignore", category=UserWarning)

from sentence_transformers import SentenceTransformer
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
class SemanticMatcher:
    def __init__(self, model_name="all-MiniLM-L6-v2"):
        """Initialize the sentence-transformer model."""
        try:
            self.model = SentenceTransformer(model_name)
        except Exception as e:
            print(f"Error loading model: {e}")
            self.model = None

    def get_embedding(self, text):
        """Convert text into high-dimensional vector."""
        if self.model:
            return self.model.encode(text)
        return None

    def calculate_similarity(self, resume_text, jd_text):
        """Compute the cosine similarity between resume and JD."""
        if not self.model or not jd_text or not resume_text:
            return 50  # Default middle score if analysis fails
            
        resume_embedding = self.get_embedding(resume_text).reshape(1, -1)
        jd_embedding = self.get_embedding(jd_text).reshape(1, -1)
        
        similarity = cosine_similarity(resume_embedding, jd_embedding)[0][0]
        score = round(float(similarity) * 100)
        
        print(f"Semantic Matcher: Calculated similarity score: {score}")
        return score
