class RequirementMatcher:
    def __init__(self):
        # Role-based skill requirements
        self.ROLE_REQUIREMENTS = {
            "Backend Developer": ["node.js", "express", "mongodb", "rest", "docker", "javascript"],
            "Frontend Developer": ["react", "javascript", "html", "css", "tailwind", "typescript", "redux"],
            "Full Stack Developer": ["react", "node.js", "express", "mongodb", "javascript", "html", "css", "git"],
            "Data Scientist": ["python", "pandas", "numpy", "scikit-learn", "tensorflow", "pytorch", "sql"],
            "DevOps Engineer": ["docker", "kubernetes", "jenkins", "aws", "ci/cd", "terraform", "bash"],
            "Python Developer": ["python", "django", "flask", "fastapi", "postgresql", "git"],
            "Java Developer": ["java", "spring", "mysql", "maven", "junit"]
        }

    def match(self, extracted_skills, job_description=None, job_role=None):
        """
        Compare extracted skills with required skills from JD or Role.
        Returns: matched_skills, missing_skills, score
        """
        required_skills = set()
        
        # 1. Determine required skills based on role or JD
        # If job_role is specifically provided, we use the mapping
        if job_role and job_role in self.ROLE_REQUIREMENTS:
            required_skills.update(self.ROLE_REQUIREMENTS[job_role])
        
        # 2. Extract skills from JD if provided (using simple common sense or extractor)
        if job_description:
            from analyzer.skill_extractor import SkillExtractor
            extractor = SkillExtractor()
            jd_skills = extractor.extract(job_description)
            required_skills.update(jd_skills)
            
        # 3. Fallback to generic if still empty
        if not required_skills:
            # If no role or JD, let's look for clues in the JD or use a default
            # But the requirement says recommendation must depend on role
            return [], [], 0

        # Convert everything to set for efficient comparison
        extracted_set = set(extracted_skills)
        required_set = set(required_skills)
        
        matched = sorted(list(extracted_set.intersection(required_set)))
        missing = sorted(list(required_set - extracted_set))
        
        # 4. Calculate Score (0-100)
        if not required_set:
            score = 100
        else:
            score = (len(matched) / len(required_set)) * 100
            
        return matched, missing, round(score, 1)

if __name__ == "__main__":
    from analyzer.skill_extractor import SkillExtractor
    extractor = SkillExtractor()
    matcher = RequirementMatcher()
    
    resume_text = "Highly experienced in React, Node.js, and MongoDB."
    extracted = extractor.extract(resume_text)
    
    matched, missing, score = matcher.match(extracted, job_role="Full Stack Developer")
    print(f"Extracted: {extracted}")
    print(f"Matched: {matched}")
    print(f"Missing: {missing}")
    print(f"Score: {score}")
