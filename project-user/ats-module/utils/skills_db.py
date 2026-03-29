# Predefined skills database for matching
SKILLS_DB = [
    "Python", "JavaScript", "React", "Node.js", "Express", "MongoDB", "SQL", "PostgreSQL",
    "Java", "C++", "C#", "Go", "Rust", "Swift", "Kotlin", "TypeScript",
    "Docker", "Kubernetes", "AWS", "Azure", "GCP", "CI/CD", "Git", "GitHub",
    "Machine Learning", "Deep Learning", "NLP", "TensorFlow", "PyTorch", "Scikit-Learn",
    "Data Science", "Data Analysis", "Pandas", "NumPy", "Matplotlib", "Seaborn",
    "FastAPI", "Flask", "Django", "GraphQL", "REST API", "Microservices",
    "HTML", "CSS", "Tailwind CSS", "Bootstrap", "Redux", "Sass", "Webpack",
    "Unit Testing", "Jest", "Pytest", "Selenium", "Cypress",
    "Agile", "Scrum", "Jira", "Trello", "Slack", "Communication", "Leadership",
    "Problem Solving", "Teamwork", "Management", "Negotiation", "Critical Thinking"
]

def get_skills():
    return [skill.lower() for skill in SKILLS_DB]
