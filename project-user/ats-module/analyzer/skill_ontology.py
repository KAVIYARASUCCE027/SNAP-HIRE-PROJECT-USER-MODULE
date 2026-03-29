# analyzer/skill_ontology.py

"""
A mapping of broad parent categories or commonly sought skills to equivalent/associated technical variants
Useful for fuzzy/indirect matching when a JD asks for "Frontend" or "Database".
"""
SKILL_ONTOLOGY = {
    "frontend": ["react", "angular", "vue", "html", "css", "javascript", "typescript", "ui", "ux", "svelte", "nextjs", "next.js", "frontend"],
    "backend": ["node", "node.js", "express", "django", "flask", "spring", "asp.net", "fastapi", "ruby on rails", "backend", "go", "gin", "echo"],
    "database": ["mysql", "postgresql", "mongodb", "redis", "cassandra", "oracle", "elasticsearch", "sql", "nosql", "database", "neo4j", "dynamodb"],
    "python": ["python", "flask", "fastapi", "django", "pandas", "numpy", "scikit-learn", "poetry", "pytest"],
    "java": ["java", "spring", "spring boot", "hibernate", "maven", "gradle", "junit"],
    "javascript": ["javascript", "js", "typescript", "ts", "es6", "node.js", "react", "vue", "angular"],
    "devops": ["aws", "docker", "kubernetes", "jenkins", "gitlab", "github actions", "terraform", "ansible", "azure", "gcp", "ci/cd", "devops"],
    "machine learning": ["ml", "ai", "machine learning", "deep learning", "nlp", "computer vision", "tensorflow", "pytorch", "scikit-learn", "keras"],
    "data science": ["data analysis", "data science", "big data", "hadoop", "spark", "kafka", "pandas", "numpy", "r", "tableau"],
    "web development": ["html", "css", "javascript", "react", "node", "express", "web", "fullstack", "MERN"],
    "mobile": ["android", "ios", "react native", "flutter", "swift", "kotlin", "mobile", "xcode", "dart"],
    "cloud": ["aws", "azure", "gcp", "cloud", "aws ec2", "aws s3", "lambda", "serverless"],
    "version control": ["git", "github", "gitlab", "bitbucket", "svn"]
}

# A complete flattened set of standard skills just for exact checks
COMMON_SKILLS = set([
    "python", "java", "c++", "c#", "javascript", "typescript", "ruby", "php", "go", "rust", "swift", "kotlin",
    "html", "css", "react", "angular", "vue", "node.js", "express", "django", "flask", "spring", "asp.net",
    "sql", "mysql", "postgresql", "mongodb", "redis", "cassandra", "oracle", "elasticsearch",
    "aws", "azure", "gcp", "docker", "kubernetes", "jenkins", "gitlab", "github", "terraform", "ansible",
    "machine learning", "deep learning", "nlp", "computer vision", "tensorflow", "pytorch", "scikit-learn", 
    "pandas", "numpy", "data analysis", "data science", "big data", "hadoop", "spark", "kafka",
    "agile", "scrum", "kanban", "jira", "confluence", "git", "rest", "graphql", "soap", "microservices",
    "linux", "bash", "shell", "powershell", "windows", "macos", "android", "ios", "react native", "flutter",
    "ui", "ux", "figma", "adobe xd", "photoshop", "illustrator", "seo", "marketing", "sales", "management",
    "leadership", "communication", "problem-solving", "teamwork", "analytical", "project management"
])

# dynamically add nested ontology elements to COMMON_SKILLS
for k, v in SKILL_ONTOLOGY.items():
    COMMON_SKILLS.add(k)
    for sub in v:
        COMMON_SKILLS.add(sub)
