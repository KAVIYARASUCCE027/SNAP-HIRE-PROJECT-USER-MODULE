import spacy
import re
import os
import json
from dotenv import load_dotenv
from analyzer.semantic_matcher import SemanticMatcher
from analyzer.ai_scorer import AIScorer
from parser.resume_parser import ResumeParser
from analyzer.skill_extractor import SkillExtractor
from analyzer.requirement_matcher import RequirementMatcher

load_dotenv()

class ATSScorer:
    def __init__(self):
        """Initialize High-Accuracy Hybrid ATS Engine."""
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            import subprocess
            subprocess.run(["python", "-m", "spacy", "download", "en_core_web_sm"])
            self.nlp = spacy.load("en_core_web_sm")
            
        self.semantic_matcher = SemanticMatcher()
        self.ai_scorer = AIScorer()
        self.skill_extractor = SkillExtractor()
        self.requirement_matcher = RequirementMatcher()

    # Removed expand_skill_ontology and extract_resume_skills as they are replaced by SkillExtractor and RequirementMatcher

    def get_skill_score(self, resume_text, jd_text, job_role=None):
        """A. Skill Matching Engine (30%) - Corrected to avoid hallucination"""
        # 1. Extract ONLY what is in the resume
        extracted_skills = self.skill_extractor.extract(resume_text)
        
        # 2. Match against JD or Role
        matched_skills, missing_skills, match_ratio = self.requirement_matcher.match(
            extracted_skills, 
            job_description=jd_text, 
            job_role=job_role
        )
        
        # Scale match_ratio (0-100) to 30.0 weight
        score = (match_ratio / 100.0) * 30.0
        
        return score, matched_skills, missing_skills, extracted_skills

    def get_keyword_score(self, resume_text, jd_text, jd_skills_set):
        """C. Keyword Density & Importance (15%) - Frequency/Density"""
        jd_doc = self.nlp(jd_text)
        
        # Build frequency map of JD keywords (nouns/propns/adjs)
        jd_keywords = {}
        for token in jd_doc:
            lemma = token.lemma_.lower()
            if token.pos_ in ['NOUN', 'PROPN', 'ADJ'] and not token.is_stop and token.is_alpha and len(lemma) > 2:
                if lemma not in jd_skills_set:
                    jd_keywords[lemma] = jd_keywords.get(lemma, 0) + 1
                    
        if not jd_keywords:
            return 15.0

        # Create resume frequency map
        resume_doc = self.nlp(resume_text)
        resume_keywords = {}
        for token in resume_doc:
            lemma = token.lemma_.lower()
            if lemma in jd_keywords:
                resume_keywords[lemma] = resume_keywords.get(lemma, 0) + 1
                
        matched_count = 0
        total_importance = sum(jd_keywords.values()) # Weight heavily demanded JD tokens higher
        
        for kw, freq in jd_keywords.items():
            if kw in resume_keywords:
                matched_count += freq # Full credit if they mention it even once, or cap based on ratio

        score = (matched_count / total_importance) * 15.0
        return min(15.0, score)

    def get_experience_years(self, text):
        """D. Experience Extraction Engine (10%) w/ Weighted Deductions"""
        total_experience = 0.0
        text_lower = text.lower()
        
        # Regex for '2.5 years', '3 yrs', '6 months'
        year_pattern = r'(\d+(?:\.\d+)?)\+?\s*(?:years?|yrs?)'
        month_pattern = r'(\d+)\+?\s*(?:months?|mos?)'
        
        years = re.findall(year_pattern, text_lower)
        months = re.findall(month_pattern, text_lower)
        
        # Safely max check standard explicitly claimed professional time
        if years:
            total_experience = max([float(y) for y in years])
        elif months:
            total_experience = max([float(m)/12.0 for m in months])
            
        # Contextual Weightings
        if "internship" in text_lower or "intern" in text_lower:
            total_experience += 0.5
        if re.search(r'\b(project|projects|freelance)\b', text_lower):
            total_experience += 0.2
            
        return round(total_experience, 1)

    def get_experience_score(self, resume_text, jd_text):
        """Calculate ratio against JD requirements (Max 10%)"""
        req_exp = self.get_experience_years(jd_text)
        cand_exp = self.get_experience_years(resume_text)
        
        if req_exp == 0:
            return 10.0, cand_exp # Entry level assumed
        
        if cand_exp >= req_exp:
            return 10.0, cand_exp
            
        if cand_exp > 0:
            return (cand_exp / req_exp) * 10.0, cand_exp
            
        return 0.0, cand_exp

    def get_quality_score(self, resume_text, sections):
        """E. Resume Quality Analyzer (10%)"""
        score = 0.0
        missing_sections = 0
        
        # Core Structure (Max 5.0)
        for sec in ["education", "experience", "projects", "skills"]:
            if sections.get(sec, False):
                score += 1.25
            else:
                missing_sections += 1
                
        # Action Verbs (Max 2.5)
        action_verbs = ['developed', 'built', 'implemented', 'created', 'managed', 'led', 
                       'designed', 'optimized', 'increased', 'reduced', 'integrated']
        verb_count = sum(1 for verb in action_verbs if re.search(r'\b'+verb+r'\b', resume_text.lower()))
        score += min(2.5, (verb_count / 5) * 2.5)
        
        # Measurable Data (Max 2.5)
        measurables = re.findall(r'(\d+%|\$\d+|\d+\+)', resume_text)
        score += min(2.5, (len(measurables) / 3) * 2.5)
        
        # Penalty for missing sections
        score -= (missing_sections * 0.5)
        
        return max(0.0, score)

    def analyze(self, text, job_description=None, job_role=None):
        """Hybrid High-Accuracy Production Formulation."""
        cleaned_text = text.lower().strip()
        cleaned_text = re.sub(r'\s+', ' ', cleaned_text)
        
        if not cleaned_text:
            return {
                "final_score": 0,
                "score_breakdown": {
                    "skills": 0, "semantic": 0, "keywords": 0, "experience": 0, "quality": 0, "ai": 0
                },
                "matched_skills": [],
                "missing_skills": [],
                "extracted_skills": [],
                "experience_years": 0,
                "sections": {"education": False, "experience": False, "projects": False, "skills": False},
                "feedback": ["Could not extract text from file or resume is empty."]
            }

        # Handle default JD/Role if missing
        if not job_description and not job_role:
            job_role = "Full Stack Developer" # Default role for general analysis

        # A. Skill Match (30%)
        skill_score, matched_skills, missing_skills, extracted_skills = self.get_skill_score(cleaned_text, job_description, job_role)
        
        # B. Semantic Similarity (25%)
        # If no JD is provided, we use the role as JD for semantic matching
        effective_jd = job_description if job_description else f"Looking for a {job_role} with expertise in relevant technologies."
        semantic_sim = self.semantic_matcher.calculate_similarity(cleaned_text, effective_jd) 
        semantic_score = (semantic_sim / 100.0) * 25.0
        
        # C. Keyword Density (15%)
        jd_skills_combined = set(matched_skills + missing_skills)
        keyword_score = self.get_keyword_score(text, effective_jd, jd_skills_combined)
        
        # D. Experience Relevance (10%)
        experience_score, cand_exp = self.get_experience_score(cleaned_text, effective_jd)
        
        # E. Resume Quality (10%)
        sections = ResumeParser.get_sections(text)
        if not sections or not isinstance(sections, dict):
            sections = {"education": False, "experience": False, "projects": False, "skills": False}
            
        quality_score = self.get_quality_score(cleaned_text, sections)

        # F. AI Evaluation Layer (10%)
        ai_analysis = self.ai_scorer.analyze(cleaned_text, effective_jd)
        ai_semantic = ai_analysis.get("semantic_score", 50)
        ai_exp = ai_analysis.get("experience_relevance", 50)
        ai_ratio = ((ai_semantic + ai_exp) / 2) / 100.0
        ai_score = ai_ratio * 10.0

        # FINAL SCORE FORMULA
        final_score = round(skill_score + semantic_score + keyword_score + experience_score + quality_score + ai_score)
        
        breakdown = {
            "skills": round(float(skill_score), 1),
            "semantic": round(float(semantic_score), 1),
            "keywords": round(float(keyword_score), 1),
            "experience": round(float(experience_score), 1),
            "quality": round(float(quality_score), 1),
            "ai": round(float(ai_score), 1)
        }

        feedback = ai_analysis.get("improvement_suggestions", [])

        return {
            "final_score": final_score,
            "score_breakdown": breakdown,
            "matched_skills": matched_skills,
            "missing_skills": missing_skills,
            "extracted_skills": extracted_skills,
            "experience_years": cand_exp,
            "sections": sections,
            "feedback": feedback
        }
