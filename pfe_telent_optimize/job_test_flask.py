from flask import Flask, jsonify
import requests
from bs4 import BeautifulSoup
import re
from nltk.corpus import stopwords
from collections import Counter
import os
import PyPDF2

app = Flask(__name__)
# Liste des compétences enrichie (dictionnaire global de compétences)
program_languages = [
    "python", "java", "c++", "javascript", "ruby", "typescript", "go", "swift", "php", "rust",
    "scala", "perl", "lua", "kotlin", "bash", "r", "matlab", "vhdl", "dart", "elixir"
]

analysis_software = [
    "excel", "tableau", "powerbi", "google data studio", "qlik", "looker", "sap businessobjects",
    "microstrategy", "domo", "zoho analytics", "tibco spotfire"
]

ml_framework = [
    "tensorflow", "keras", "pytorch", "scikit-learn", "xgboost", "lightgbm", "theano", "caffe", 
    "mxnet", "fastai", "huggingface", "dl4j", "sonnet", "chainer"
]

bigdata_tool = [
    "hadoop", "spark", "flink", "kafka", "storm", "elasticsearch", "apache flink", "apache beam", 
    "cloudera", "mapreduce", "hive", "pig", "sqoop", "impala", "presto", "kudu", "drill"
]

databases = [
    "mysql", "postgresql", "mongodb", "oracle", "mssql", "sqlite", "redis", "cassandra", 
    "couchdb", "neo4j", "elasticsearch", "bigtable", "firebase", "dynamoDB", "cockroachDB"
]

ml_platform = [
    "aws sagemaker", "azure ml", "google ai", "ibm watson", "databricks", "h2o.ai", "mlflow", 
    "openai", "google cloud ai", "datastax", "kubernetes", "pivotal", "domino data lab"
]

methodology = [
    "agile", "scrum", "waterfall", "kanban", "lean", "devops", "extreme programming", 
    "design thinking", "crystal", "feature-driven development", "test-driven development", "continuous integration"
]

cloud_services = [
    "aws", "azure", "google cloud", "oracle cloud", "ibm cloud", "salesforce", "alibaba cloud", 
    "digital ocean", "linode", "heroku", "vultr"
]

dev_tools = [
    "git", "docker", "kubernetes", "jenkins", "ansible", "chef", "puppet", "vagrant", "terraform", 
    "gradle", "maven", "webpack", "travis", "circleci", "bamboo", "apache tomcat", "nginx", "apache httpd"
]

operating_systems = [
    "linux", "windows", "macos", "ubuntu", "centos", "debian", "fedora", "redhat", "raspbian", "docker"
]

data_analytics_tools = [
    "python", "r", "sas", "spSS", "spss modeler", "stata", "matlab", "power bi", "dplyr", "ggplot2",
    "plotly", "seaborn", "pandas", "numpy", "scipy", "matplotlib", "jupyter", "r studio", "dataiku"
]

cybersecurity_skills = [
    "firewalls", "intrusion detection systems", "penetration testing", "encryption", "network security", 
    "ethical hacking", "wireshark", "malware analysis", "osint", "incident response", "cyber forensics", 
    "kali linux", "metasploit", "nmap", "burp suite", "social engineering"
]

ai_and_deep_learning = [
    "neural networks", "cnn", "rnn", "lstm", "gan", "reinforcement learning", "supervised learning", 
    "unsupervised learning", "transfer learning", "computer vision", "natural language processing", 
    "chatbots", "deep reinforcement learning", "speech recognition", "image recognition", "object detection", 
    "semantic segmentation", "autoencoders", "vae"
]

# Ajout du dictionnaire global enrichi
skills_dict = (
    program_languages + analysis_software + ml_framework + bigdata_tool + databases + ml_platform +
    methodology + cloud_services + dev_tools + operating_systems + data_analytics_tools +
    cybersecurity_skills + ai_and_deep_learning
)

skills_dict = program_languages + analysis_software + ml_framework + bigdata_tool + databases + ml_platform + methodology

# Fonction pour scraper les descriptions de postes LinkedIn
def scrape_linkedin_job_descriptions():
    job_titles = [
        "Python Developer", "Data Scientist", "Machine Learning Engineer", "AI Researcher", 
        "Software Engineer", "Data Analyst", "Project Manager", "Business Analyst"
    ]
    
    locations = [
       "New York", "San Francisco", "Chicago", "Los Angeles"
    ]
    
    start = 0
    all_descriptions = []

    for title in job_titles:
        for location in locations:
            list_url = f"https://www.linkedin.com/jobs-guest/jobs/api/seeMoreJobPostings/search?keywords={title}&location={location}&start={start}"
            response = requests.get(list_url)
            list_data = response.text
            list_soup = BeautifulSoup(list_data, "html.parser")
            page_jobs = list_soup.find_all("li")

            id_list = []
            for job in page_jobs:
                base_card_div = job.find("div", {"class": "base-card"})
                if base_card_div:
                    job_id = base_card_div.get("data-entity-urn").split(":")[3]
                    id_list.append(job_id)

            for job_id in id_list:
                job_url = f"https://www.linkedin.com/jobs-guest/jobs/api/jobPosting/{job_id}"
                job_response = requests.get(job_url)
                job_soup = BeautifulSoup(job_response.text, "html.parser")
                
                job_description = job_soup.find("div", {"class": "description__text description__text--rich"}).text.strip() if job_soup.find("div", {"class": "description__text description__text--rich"}) else None
                if job_description:
                    all_descriptions.append(job_description)

    return "\n\n".join(all_descriptions)


# Fonction pour nettoyer et extraire les compétences des descriptions de postes
def clean_and_extract_skills(job_descriptions_text):
    descriptions = job_descriptions_text.split("\n\n")
    job_skills_set = set()
    
    for description in descriptions:
        words = re.sub("[^a-zA-Z+3]", " ", description).lower().split()
        stops = set(stopwords.words("english"))
        filtered_words = [w for w in words if w not in stops]
        job_skills = [word for word in filtered_words if word in skills_dict]
        job_skills_set.update(job_skills)
    
    return ", ".join(job_skills_set)


# Fonction pour extraire les compétences d'un CV au format PDF
def extract_skills_text(resume_pdf):
    resume_file = open(resume_pdf, 'rb')
    resume_reader = PyPDF2.PdfReader(resume_file)
    
    resume_content = [resume_reader.pages[x].extract_text().lower() for x in range(len(resume_reader.pages))]
    
    resume_keywords = set()
    for page in resume_content:
        words = re.sub("[^a-zA-Z+3]", " ", page).split()
        stops = set(stopwords.words("english"))
        filtered_words = [w for w in words if w not in stops]
        resume_keywords.update([word for word in filtered_words if word in skills_dict])
    
    return resume_keywords


# Fonction pour obtenir toutes les compétences extraites de tous les CV dans un répertoire
def get_all_skills_text(directory_path):
    all_skills = set()
    for filename in os.listdir(directory_path):
        if filename.endswith(".pdf"):
            file_path = os.path.join(directory_path, filename)
            skills = extract_skills_text(file_path)
            all_skills.update(skills)
    
    all_skills_text = ", ".join(all_skills)
    return all_skills_text


# Fonction pour comparer les compétences des CV et celles des descriptions de postes
def compare_cv_and_job_skills(cv_skills_text, job_skills_text):
    cv_skills_set = set(cv_skills_text.split(", "))
    job_skills_set = set(job_skills_text.split(", "))
    
    common_skills = cv_skills_set.intersection(job_skills_set)
    match_percentage = (len(common_skills) / len(job_skills_set)) * 100 if job_skills_set else 0
    
    return {
        "common_skills": ", ".join(common_skills),
        "match_percentage": match_percentage,
        "has_matching_level": match_percentage >= 50  # Ajustez ce seuil selon les besoins
    }


@app.route('/compare_skills', methods=['GET'])
def compare_skills():
    directory_path = "uploads"  # Spécifiez le chemin du dossier contenant les CV
    all_skills_text = get_all_skills_text(directory_path)

    # Récupération des descriptions de postes LinkedIn
    job_descriptions_text = scrape_linkedin_job_descriptions()
    job_skills_text = clean_and_extract_skills(job_descriptions_text)

    # Comparaison des compétences entre les CV et les descriptions de postes
    result = compare_cv_and_job_skills(all_skills_text, job_skills_text)

    return jsonify(result)


if __name__ == '__main__':
    app.run(debug=True)
