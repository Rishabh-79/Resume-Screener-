import random
import json

titles = [
    "Software Engineer", "Senior Software Engineer", "Backend Developer", "Frontend Developer",
    "Full Stack Developer", "Web Developer", "Mobile App Developer", "iOS Developer",
    "Android Developer", "Data Analyst", "Senior Data Analyst", "Data Scientist",
    "Machine Learning Engineer", "AI Engineer", "ML Engineer", "Deep Learning Engineer",
    "Research Scientist", "Business Analyst", "Product Analyst",
    "DevOps Engineer", "Site Reliability Engineer", "Cloud Engineer",
    "Infrastructure Engineer", "Platform Engineer",
    "QA Engineer", "Automation Engineer", "Test Engineer",
    "Cybersecurity Analyst", "Security Engineer", "Information Security Analyst",
    "Network Engineer", "Systems Engineer",
    "Database Administrator", "Data Engineer", "Big Data Engineer",
    "ETL Developer", "Analytics Engineer",
    "Product Manager", "Technical Product Manager",
    "Project Manager", "Program Manager",
    "UI/UX Designer", "UX Researcher", "Product Designer",
    "Game Developer", "AR/VR Developer",
    "Embedded Systems Engineer", "Firmware Engineer",
    "Robotics Engineer", "Computer Vision Engineer",
    "NLP Engineer", "Prompt Engineer"
]

orgs = [
    "Google", "Amazon", "Microsoft", "Apple", "Meta", "Netflix", "Tesla", "OpenAI",
    "Nvidia", "Intel", "IBM", "Oracle", "Salesforce", "Adobe", "Uber", "Airbnb",
    "Stripe", "PayPal", "Square", "Shopify", "Atlassian", "Slack", "Zoom",
    "Spotify", "Snap", "Pinterest", "Reddit", "TikTok", "ByteDance",
    "Accenture", "Deloitte", "PwC", "EY", "KPMG", "McKinsey", "BCG", "Bain",
    "Goldman Sachs", "Morgan Stanley", "JPMorgan Chase", "Bank of America",
    "Visa", "Mastercard", "American Express",
    "Cisco", "VMware", "SAP", "Siemens", "Bosch",
    "Samsung", "LG", "Sony", "Panasonic",
    "Tata Consultancy Services", "Infosys", "Wipro", "HCL", "Tech Mahindra",
    "Capgemini", "Cognizant", "DXC Technology",
    "Flipkart", "Swiggy", "Zomato", "Ola", "Uber India",
    "Byju’s", "Unacademy", "Coursera", "Udemy"
]

skills = [
    "Python", "Java", "C", "C++", "C#", "Go", "Rust", "Scala", "Kotlin", "Swift",
    "JavaScript", "TypeScript", "PHP", "Ruby", "R", "MATLAB",
    "HTML", "CSS", "SASS", "Tailwind CSS", "Bootstrap",
    "React", "Angular", "Vue", "Next.js", "Nuxt.js", "Svelte",
    "Node.js", "Express", "FastAPI", "Flask", "Django", "Spring Boot",
    "SQL", "PostgreSQL", "MySQL", "SQLite", "Oracle DB", "SQL Server",
    "MongoDB", "Redis", "Cassandra", "DynamoDB", "Elasticsearch",
    "Pandas", "NumPy", "SciPy", "Scikit-learn", "TensorFlow", "PyTorch", "Keras",
    "OpenCV", "NLTK", "spaCy", "Hugging Face Transformers",
    "Docker", "Kubernetes", "Helm", "Terraform", "Ansible",
    "AWS", "Azure", "Google Cloud", "Firebase",
    "Git", "GitHub", "GitLab", "Bitbucket",
    "CI/CD", "Jenkins", "GitHub Actions", "CircleCI",
    "Linux", "Bash", "PowerShell",
    "REST APIs", "GraphQL", "gRPC",
    "Kafka", "RabbitMQ", "Airflow", "Spark", "Hadoop",
    "Tableau", "Power BI", "Looker", "Metabase",
    "Figma", "Adobe XD", "Photoshop"
]

degrees = [
    "B.Tech", "B.E.", "B.Sc", "B.Sc (IT)", "B.Sc (CS)", "BCA",
    "M.Tech", "M.E.", "M.Sc", "M.Sc (IT)", "M.Sc (CS)", "MCA",
    "MBA", "PGDM",
    "PhD", "Doctorate",
    "Associate Degree", "Diploma",
    "BBA", "B.Com", "M.Com",
    "BA", "MA"
]

fields = [
    "Computer Science", "Information Technology", "Data Science", "Artificial Intelligence",
    "Machine Learning", "Deep Learning", "Robotics", "Computer Engineering",
    "Software Engineering", "Electrical Engineering", "Electronics and Communication",
    "Mechanical Engineering", "Civil Engineering",
    "Cybersecurity", "Information Security", "Cloud Computing",
    "Big Data Analytics", "Business Analytics", "Statistics", "Mathematics",
    "Physics", "Computational Science",
    "Human Computer Interaction", "Game Development", "AR/VR",
    "Bioinformatics", "Computational Biology",
    "Finance", "Economics", "Management", "Marketing",
    "Operations Research", "Supply Chain Management"
]

def generate_example():
    TITLE = random.choice(titles)
    ORG1 = random.choice(orgs)
    SKILL1 = random.choice(skills)
    SKILL2 = random.choice(skills)
    DEGREE = random.choice(degrees)
    FIELD = random.choice(fields)
    ORG2 = random.choice(orgs)

    text = (
        f"Worked as a {TITLE} at {ORG1} using {SKILL1} and {SKILL2}. "
        f"Completed my {DEGREE} in {FIELD} from {ORG2}."
    )

    entities = []

    def add_ent(value, label, start_pos=0):
        start = text.find(value, start_pos)
        end = start + len(value)
        entities.append([start, end, label])
        return end

    pos = 0
    pos = add_ent(TITLE, "TITLE", pos)
    pos = add_ent(ORG1, "ORG", pos)
    pos = add_ent(SKILL1, "SKILL", pos)
    pos = add_ent(SKILL2, "SKILL", pos)
    pos = add_ent(DEGREE, "DEGREE", pos)
    pos = add_ent(FIELD, "FIELD", pos)
    pos = add_ent(ORG2, "ORG", pos)

    return {"text": text, "entities": entities}

def generate_dataset(n):
    return [generate_example() for d in range(n)]

data = generate_dataset(100000)

with open("resume_ner_train.json", "w", encoding="utf-8") as f:
    json.dump(data, f, indent=2, ensure_ascii=False)

print("Saved resume_ner_train.json with", len(data), "examples")