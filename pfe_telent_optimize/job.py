from flask import Flask, jsonify, request
import requests
from bs4 import BeautifulSoup
import os
import re
from nltk.corpus import stopwords
import PyPDF2

app = Flask(__name__)

# Configuration des compétences spécifiques
program_languages = ['bash', 'r', 'python', 'java', "C#", 'c++', 'ruby', 'perl', 'matlab', 'javascript', 'scala', 'php']
analysis_software = ['excel', 'tableau', 'sas', 'spss', 'd3', 'saas', 'pandas', 'numpy', 'scipy', 'sps', 'spotfire', 'scikit', 'splunk', 'power', 'h2o']
ml_framework = ['pytorch', 'tensorflow', 'caffe', 'caffe2', 'cntk', 'mxnet', 'paddle', 'keras', 'bigdl']
bigdata_tool = ['hadoop', 'mapreduce', 'spark', 'pig', 'hive', 'shark', 'oozie', 'zookeeper', 'flume', 'mahout', 'etl']
ml_platform = ['aws', 'azure', 'google', 'ibm']
methodology = ['agile', 'devops', 'scrum']
databases = ['sql', 'nosql', 'hbase', 'cassandra', 'mongodb', 'mysql', 'mssql', 'postgresql', 'oracle', 'rdbms', 'bigquery']
education = ['master', 'phd', 'undergraduate', 'bachelor', 'mba']
overall_dict = set(program_languages + analysis_software + ml_framework + bigdata_tool + databases + ml_platform + methodology + education)

# Fonction pour extraire des mots-clés
def keywords_extract(text):
    text = re.sub("[^a-zA-Z+3]", " ", text).lower().split()
    stops = set(stopwords.words("english"))
    text = [w for w in text if w not in stops]
    keywords = [word for word in text if word in overall_dict]
    return keywords

# Fonction pour extraire les compétences d'un CV PDF
def extract_skills_from_cv(cv_path):
    resume_keywords = []
    with open(cv_path, 'rb') as file:
        pdf_reader = PyPDF2.PdfReader(file)
        for page in pdf_reader.pages:
            text = page.extract_text().lower()
            resume_keywords.extend(keywords_extract(text))
    return set(resume_keywords)

# Route pour collecter les offres d'emploi et comparer avec les compétences des CV
@app.route('/collect_and_compare', methods=['POST'])
def collect_and_compare():
    data = request.get_json()
    job_title = data.get('job_title')
    location = data.get('location')

    # 1. Scraping des offres d'emploi LinkedIn
    start = 0
    job_url = f"https://www.linkedin.com/jobs-guest/jobs/api/seeMoreJobPostings/search?keywords={job_title}&location={location}&start={start}"
    response = requests.get(job_url)
    list_soup = BeautifulSoup(response.text, "html.parser")
    page_jobs = list_soup.find_all("li")

    job_posts = []
    for job in page_jobs:
        base_card_div = job.find("div", {"class": "base-card"})
        if base_card_div:
            job_id = base_card_div.get("data-entity-urn").split(":")[3]
            job_detail_url = f"https://www.linkedin.com/jobs-guest/jobs/api/jobPosting/{job_id}"
            job_response = requests.get(job_detail_url)
            job_soup = BeautifulSoup(job_response.text, "html.parser")

            # Collecter les informations d'emploi
            job_title = job_soup.find("h2", {"class": "topcard__title"}).text.strip() if job_soup.find("h2", {"class": "topcard__title"}) else "N/A"
            company_name = job_soup.find("a", {"class": "topcard__org-name-link"}).text.strip() if job_soup.find("a", {"class": "topcard__org-name-link"}) else "N/A"
            job_desc = job_soup.find("div", {"class": "description__text--rich"}).text.strip() if job_soup.find("div", {"class": "description__text--rich"}) else ""

            # Extraction des compétences de l'offre d'emploi
            job_keywords = keywords_extract(job_desc)
            job_posts.append({
                'job_title': job_title,
                'company_name': company_name,
                'job_keywords': job_keywords,
                'job_desc': job_desc
            })

    # 2. Extraction et comparaison des compétences des CV
    cv_directory = 'uploads'
    matching_jobs = []

    for cv_file in os.listdir(cv_directory):
        cv_path = os.path.join(cv_directory, cv_file)
        cv_skills = extract_skills_from_cv(cv_path)

        for job in job_posts:
            job_keywords_set = set(job['job_keywords'])
            matching_skills = cv_skills.intersection(job_keywords_set)

            # Si des compétences correspondent, on ajoute le job dans les résultats
            if matching_skills:
                matching_jobs.append({
                    'cv_file': cv_file,
                    'job_title': job['job_title'],
                    'company_name': job['company_name'],
                    'matching_skills': list(matching_skills),
                    'job_description': job['job_desc']
                })

    return jsonify(matching_jobs)

if __name__ == '__main__':
    app.run(debug=True)
