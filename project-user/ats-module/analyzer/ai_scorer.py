import os
import json
import warnings

warnings.filterwarnings("ignore", category=FutureWarning)

from google import genai
from dotenv import load_dotenv

load_dotenv()

class AIScorer:
    def __init__(self):
        """Initialize the Gemini API client."""
        api_key = os.getenv("GOOGLE_API_KEY")
        if api_key:
            self.client = genai.Client(api_key=api_key)
            self.model_name = 'gemini-1.5-flash'
        else:
            print("Warning: GOOGLE_API_KEY not found in environment.")
            self.client = None

    def analyze(self, resume_text, jd_text):
        """Analyze resume vs JD using Gemini AI for qualitative feedback only."""
        if not self.client or not jd_text:
            print("AI Scorer: AI model or JD missing. Falling back.")
            return self._get_fallback_analysis()

        prompt = f"""
        You are a strict ATS system. Compare the resume with the job description. 

        Job Description:
        {jd_text}

        Resume Content:
        {resume_text}

        Return only JSON with:
        - semantic_score (integer 0-100)
        - experience_relevance (integer 0-100)
        - missing_skills (list of strings)
        - improvement_suggestions (list of strings)

        Be strict. Different resumes MUST produce different outputs.
        """

        try:
            print(f"AI Scorer: Requesting qualitative AI analysis...")
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt
            )
            content = response.text.strip()
            
            # Robust JSON extraction
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0].strip()
            elif "```" in content:
                content = content.split("```")[1].split("```")[0].strip()
            
            analysis = json.loads(content)
            return analysis
        except Exception as e:
            print(f"AI Scorer Error: {e}")
            return self._get_fallback_analysis()

    def _get_fallback_analysis(self):
        """Default response if AI API is unavailable."""
        return {
            "semantic_score": 50,
            "experience_relevance": 50,
            "missing_skills": [],
            "improvement_suggestions": ["Include more quantifiable achievements", "Tailor your professional summary to the job role"]
        }
