# ATS Module Restructure & Bug Fix

## 1. Previous Bug: Skill Hallucination
**Issue**: The system was recommending skills (e.g., Jenkins, Flask, Pandas) even when they weren't in the resume.
**Root Cause**: The system used a single "Skill Expansion" logic for both extracting resume skills and defining job requirements. When it found "Python" in a resume, it would use the ontology to look for "Flask" and "Pandas". If the JD also had these (or the logic merged them), it would incorrectly mark them as "matched" or "recommended" even if they weren't truly extracted from the resume text.

## 2. The Solution: Modular Architecture
We have separated the logic into two independent, specialized modules:

### a) Resume Skill Extraction (`skill_extractor.py`)
- **Strict Matching**: Only extracts skills that are physically present in the resume text.
- **Normalization**: Handles lowercase conversion and noise removal.
- **Variation Handling**: Maps variants (e.g., `React.js`, `ReactJS`, `React`) to a canonical form (`react`).
- **No Hallucinations**: It does not "guess" skills based on related terms.

### b) ATS Recommendation / Matching (`requirement_matcher.py`)
- **Role-Based Mapping**: Contains a structured mapping of roles (e.g., "Full Stack Developer", "Data Scientist") to their standard required skills.
- **Dynamic Matching**: Compares the *actually extracted* skills against the requirements of the specific role or job description.
- **Match Percentage**: Calculates an accurate ATS score based on the overlap between resume skills and job requirements.

## 3. Role-Based ATS Logic
The system now supports an optional `job_role` parameter. For example:
- **Backend Developer**: Looks for `Node.js`, `Express`, `MongoDB`, etc.
- **Data Scientist**: Looks for `Python`, `Pandas`, `NumPy`, `Scikit-Learn`, etc.
- **DevOps Engineer**: Looks for `Docker`, `Kubernetes`, `Jenkins`, `AWS`, etc.

## 4. Enhanced Scoring Formula
The `ATSScorer` now combines multiple factors:
1. **Skill Match (30%)**: Strict overlap between resume and role requirements.
2. **Semantic Similarity (25%)**: Sentence-Transformer based contextual comparison.
3. **Keyword Density (15%)**: Frequency analysis of important tokens.
4. **Experience (10%)**: Extracted years vs. required years.
5. **Quality (10%)**: Resume structure, action verbs, and measurables.
6. **AI Evaluation (10%)**: LLM-based qualitative analysis.

## 5. Usage Example
**POST** `/analyze-resume`
- **file**: [Resume.pdf]
- **job_role**: "Data Scientist" (Optional)
- **job_description**: "Looking for someone with Python and ML experience." (Optional)

**Result**: Only skills actually in the PDF will be returned in `extracted_skills`, and the `missing_skills` will be accurately derived from the "Data Scientist" role requirements.
