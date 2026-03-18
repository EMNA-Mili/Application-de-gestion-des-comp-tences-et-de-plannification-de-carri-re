import requests
from bs4 import BeautifulSoup
import re
from nltk.corpus import stopwords
from collections import Counter
import os
import PyPDF2

# Liste des compétences (dictionnaire global de compétences)
program_languages = ["python", "java", "c++", "javascript", "ruby"]
analysis_software = ["excel", "tableau", "powerbi"]
ml_framework = ["tensorflow", "keras", "pytorch"]
bigdata_tool = ["hadoop", "spark"]
databases = ["mysql", "postgresql", "mongodb"]
ml_platform = ["aws sagemaker", "azure ml", "google ai"]
methodology = ["agile", "scrum", "waterfall"]

skills_dict = program_languages + analysis_software + ml_framework + bigdata_tool + databases + ml_platform + methodology

# Fonction pour scraper les descriptions de postes LinkedIn
def scrape_linkedin_job_descriptions():
    job_titles = [
        "Python Developer", "Data Scientist", "Machine Learning Engineer", "AI Researcher", 
        "Software Engineer", "Data Analyst", "Project Manager", "Business Analyst", 
        "Full Stack Developer", "DevOps Engineer", "Cloud Engineer", "Product Manager", 
        "Cybersecurity Specialist", "Mobile Developer", "Front End Developer", "Back End Developer"
    ]
    
    locations = [
        "Toronto", "New York", "San Francisco", "Chicago", "Los Angeles"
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


# Exemple d'utilisation
directory_path = "uploads"  # Spécifiez le chemin du dossier
all_skills_text = get_all_skills_text(directory_path)

# Récupération des descriptions de postes LinkedIn
job_descriptions_text = scrape_linkedin_job_descriptions()
job_skills_text = clean_and_extract_skills(job_descriptions_text)

# Comparaison des compétences entre les CV et les descriptions de postes
result = compare_cv_and_job_skills(all_skills_text, job_skills_text)

# Affichage des résultats
print("Compétences communes entre CV et descriptions de postes :", result["common_skills"])
print("Pourcentage de correspondance :", result["match_percentage"], "%")
print("Niveau de correspondance adéquat :", "Oui" if result["has_matching_level"] else "Non")
