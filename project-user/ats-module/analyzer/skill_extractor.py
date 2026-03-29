import re

class SkillExtractor:
    def __init__(self):
        # 1. Comprehensive mapping of canonical skills to their variants
        self.SKILL_VARIANTS = {
            # Languages
            "javascript": ["javascript", "js", "es6", "ecmascript"],
            "typescript": ["typescript", "ts"],
            "python": ["python", "py", "python3"],
            "java": ["java", "j2ee", "core java"],
            "c++": ["c++", "cpp", "c plus plus"],
            "c#": ["c#", "csharp", "c sharp", ".net"],
            "php": ["php", "php7", "php8"],
            "ruby": ["ruby", "ruby on rails", "ror"],
            "go": ["go", "golang"],
            "rust": ["rust", "rustlang"],
            "swift": ["swift"],
            "kotlin": ["kotlin"],
            "scala": ["scala"],
            "dart": ["dart"],
            "sql": ["sql", "mysql", "postgresql", "postgres", "sql server", "t-sql", "pl-sql"],
            "r": ["r", "rlang"],
            "perl": ["perl"],
            "shell": ["shell", "bash", "zsh", "powershell"],
            "html": ["html", "html5"],
            "css": ["css", "css3", "sass", "less", "scss"],
            
            # Frameworks & Libraries
            "react": ["react", "react.js", "reactjs", "react native"],
            "angular": ["angular", "angularjs", "angular.js"],
            "vue": ["vue", "vue.js", "vuejs"],
            "node.js": ["node", "node.js", "nodejs"],
            "express": ["express", "express.js", "expressjs"],
            "django": ["django"],
            "flask": ["flask"],
            "fastapi": ["fastapi"],
            "spring": ["spring", "spring boot"],
            "hibernate": ["hibernate"],
            "asp.net": ["asp.net", "dotnet", "net core"],
            "laravel": ["laravel"],
            "next.js": ["next.js", "nextjs"],
            "nuxt.js": ["nuxt.js", "nuxtjs"],
            "jquery": ["jquery"],
            "bootstrap": ["bootstrap"],
            "tailwind": ["tailwind", "tailwindcss"],
            "redux": ["redux", "redux-thunk", "redux-saga"],
            "flutter": ["flutter"],
            "pytorch": ["pytorch"],
            "tensorflow": ["tensorflow", "tf"],
            "keras": ["keras"],
            "scikit-learn": ["scikit-learn", "sklearn"],
            "pandas": ["pandas"],
            "numpy": ["numpy"],
            "opencv": ["opencv"],
            
            # Databases
            "mongodb": ["mongodb", "mongo"],
            "redis": ["redis"],
            "cassandra": ["cassandra"],
            "elasticsearch": ["elasticsearch"],
            "firebase": ["firebase", "firestore"],
            "dynamodb": ["dynamodb"],
            "oracle": ["oracle"],
            "sqlite": ["sqlite"],
            
            # DevOps & Cloud
            "aws": ["aws", "amazon web services", "ec2", "s3", "lambda", "rds", "lambda"],
            "azure": ["azure"],
            "gcp": ["gcp", "google cloud"],
            "docker": ["docker"],
            "kubernetes": ["kubernetes", "k8s"],
            "jenkins": ["jenkins"],
            "terraform": ["terraform"],
            "ansible": ["ansible"],
            "git": ["git", "github", "gitlab", "bitbucket"],
            "ci/cd": ["ci/cd", "continuous integration", "continuous deployment"],
            "linux": ["linux", "ubuntu", "debian", "centos", "redhat"],
            "nginx": ["nginx"],
            "apache": ["apache", "tomcat"],
            
            # Other Tools & Concepts
            "rest": ["rest", "restful", "rest api"],
            "graphql": ["graphql"],
            "microservices": ["microservices"],
            "agile": ["agile", "scrum", "kanban"],
            "unit testing": ["unit testing", "tests", "pytest", "jest", "mocha", "junit"],
            "jira": ["jira"],
            "confluence": ["confluence"],
            "figma": ["figma"],
            "ui/ux": ["ui/ux", "user interface", "user experience"],
            "machine learning": ["machine learning", "ml", "ai", "artificial intelligence"],
            "data science": ["data science", "nlp", "computer vision", "deep learning"],
            "blockchain": ["blockchain", "solidity", "ethereum"],
            "cybersecurity": ["cybersecurity", "security", "pentesting", "ethical hacking"]
        }

        # Flatten for lookup
        self.ALL_SKILL_TERMS = {}
        for canonical, variants in self.SKILL_VARIANTS.items():
            for variant in variants:
                self.ALL_SKILL_TERMS[variant.lower()] = canonical

    def normalize_text(self, text):
        """Standard cleaning."""
        text = text.lower().strip()
        # Preserve specific symbols in coding text
        text = re.sub(r'[^\w\s\+\#\.\/\-]', ' ', text)
        text = re.sub(r'\s+', ' ', text)
        return text

    def extract(self, text):
        """Extract all identifiable skills from the text."""
        normalized_text = self.normalize_text(text)
        extracted = set()

        # 1. Dictionary-based search for known mapping
        # Sort terms by length (longest first) to avoid matching 'c' in 'c++'
        sorted_terms = sorted(self.ALL_SKILL_TERMS.keys(), key=len, reverse=True)
        
        for term in sorted_terms:
            # Flexible pattern matching
            if term == 'c++' or term == 'c#':
                pattern = r'(?i)\b' + re.escape(term)
            elif '.' in term:
                pattern = re.escape(term)
            else:
                pattern = r'\b' + re.escape(term) + r'\b'
            
            if re.search(pattern, normalized_text):
                canonical = self.ALL_SKILL_TERMS[term]
                extracted.add(canonical)
                # Once matched, we don't necessarily stop, but we might want to avoid re-matching parts of words

        # 2. Heuristic: Look for common tech-style words that might be missed
        # e.g., CamelCase words in specific sections, capitalized words
        # Only do this if we want "everything"
        # We can look for patterns like 'WordJS', 'WordPy', etc.
        potential_extras = re.findall(r'\b[A-Z][a-zA-Z0-9]*(?:JS|Py|Go|Net|TS)\b', text)
        for extra in potential_extras:
            extracted.add(extra.lower())

        return sorted(list(extracted))

if __name__ == "__main__":
    extractor = SkillExtractor()
    test = "DevOps Engineer with experience in AWS, Docker, Kubernetes, and Core Java. Also worked with ReactJS and Redux."
    print(f"Skills: {extractor.extract(test)}")
