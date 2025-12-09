import requests
import re
import json
import pandas as pd
from bs4 import BeautifulSoup


# https://app.theirstack.com/search/companies/new?query=N4IgjgrgpgTgniAXKADgQwOZSQBgDQgA2AlgLbEAuSATAKwED2MAJrAPoBGCiA2qKwGcAxkgoxoBAGbEohZkhBCGAO2mtlQ7AF88-KMNHioUmXIUArBhwEgdeg4jESQ02fMQhlEUm0vXbALoEHIQQMGxKpOjKcGzMaBRohs7EGqGsbBQMiYRsMPoQhBQ2jkYEkdGxFFBCABbKDIQMGLECoRhsTEg8RFAAbrAgATogaBBZbAJQaDB1yVBaQA

# lever company slugs pulled from https://theirstack.com/en/technology/lever
companies = ["spotify","welocalize","gopuff","plexus","xero","farfetch","shieldai","matchgroup",
            "google", "apple","ubicity","citymapper","moovit","transitapp","uberfreight","convoy",
            "flexport","project44","fourkites","shippo","shipbob","easyship","deliverr","instacart","gopuff","ubereats","grubhub","doordash","postmates","caviar","chownow","toasttab",
            "lightspeedhq","clover","squareup","revelsystems","touchbistro","zenreach","zingle","spoton","sevenrooms","opentable","resy","mindbody","classpass","zenoti","vagaro",
            "glossgenius","styleSeat","theknot","zola","honeybook","dubsado","freshbooks","waveapps","xero","quickbooks","intuit","bench","pilot","parafin","ramp","divvy","expensify",
            "brex","airbase","ixos","billdotcom","coupa","ariba","ziphq","ziprecruiter","indeedflex","glassdoortech","monster","dice","hired","wellfound","angelList","turing",
            "andela","gigster","crossover","gun","levelsio","remoteok","wework","industrious","regus","pacificworkplaces","liquidspace"]

skills = [
    # Languages
    "Python", "Java", "JavaScript", "TypeScript", "C++", "C#", "Go", "Rust", "Ruby", "PHP", "Swift",
    "Kotlin", "Scala",

    # Web / Frontend
    "HTML", "CSS", "Sass", "SCSS", "React", "Next.js", "Redux", "Vue", "Nuxt", "Angular",
    "Svelte", "Tailwind",

    # Backend / Frameworks
    "Node.js", "Express", "NestJS", "Django", "Flask", "FastAPI", "Spring", "Spring Boot", "Rails",
    "Laravel", "ASP.NET", ".NET", "GraphQL", "gRPC", "REST",

    # Cloud / DevOps
    "AWS", "GCP", "Azure", "Docker", "Kubernetes", "Terraform", "Ansible", "CI/CD",
    "GitHub Actions", "GitLab CI", "Jenkins",

    # Databases / Streaming
    "SQL", "PostgreSQL", "MySQL", "SQLite", "MongoDB", "Redis", "DynamoDB", "Cassandra",
    "Elasticsearch", "Snowflake", "Redshift", "BigQuery", "Kafka", "Airflow", "Spark", "Hadoop",

    # Data / ML / AI
    "Pandas", "NumPy", "scikit-learn", "TensorFlow", "PyTorch", "Keras",

    # Testing / QA
    "Pytest", "JUnit", "Selenium", "Playwright", "Cypress", "Jest", "Mocha",

    # Mobile
    "Android", "iOS", "SwiftUI", "Objective-C", "React Native", "Flutter",

    # Observability / Security
    "Prometheus", "Grafana", "Datadog", "New Relic", "Splunk", "Sentry", "ELK Stack",
    "OAuth", "OIDC", "SAML", "TLS", "OWASP",

    # Tools / OS
    "Linux", "Unix", "Bash", "Shell", "Git"]

DEGREE_PATTERNS = {
    "Bachelor":  r"\b(bachelor'?s|ba|b\.?a\.?|bs|b\.?s\.?|bsc)\b",
    "Master":    r"\b(master'?s|ms|m\.?s\.?|msc|meng|m\.?eng\.?)\b",
    "MBA":       r"\b(mba)\b",
    "PhD":       r"\b(ph\.?d\.?|phd|dphil)\b",
}

def clean(html):
    if not html:
        return ""
    soup = BeautifulSoup(html, "html.parser")
    return " ".join(soup.get_text(" ", strip=True).split())

# both extract functions use regex to find skills and or degrees
def extract_skills(text):
    return [s for s in skills
            # (?<!\w): negative lookbehind | (?!\w): negative lookahead | re.I
            if re.search(rf"(?<!\w){re.escape(s)}(?!\w)", text, re.I)]

def extract_degrees(text: str) -> str:
    found = []
    for label, pat in DEGREE_PATTERNS.items():
        if re.search(pat, text, flags=re.IGNORECASE):
            found.append(label)
    return ", ".join(found)

rows = []

for company in companies:
    url = f"https://api.lever.co/v0/postings/{company}?mode=json"
    r = requests.get(url)
    if not r.ok:
        continue

    for job in r.json():
        title = job.get("text", "")
        loc = (job.get("categories") or {}).get("location", "")
        desc = (job.get("descriptionPlain") or "") or clean(job.get("description", ""))

        skills_found = extract_skills(desc)
        degrees_found = extract_degrees(desc)


        skills_str = ", ".join(skills_found)
        skills_json = json.dumps({s: 1 for s in skills_found}) if skills_found else ""  # empty if none

        rows.append({
            "company": company,
            "title": title,
            "location": loc,
            "skills": skills_str,
            "degree": degrees_found,
            "url": job.get("hostedUrl", ""),
            "skills_json": skills_json
        })

# pandas lib to convert list to csv
pd.DataFrame(rows).to_csv("lever_jobs.csv", index=False)
