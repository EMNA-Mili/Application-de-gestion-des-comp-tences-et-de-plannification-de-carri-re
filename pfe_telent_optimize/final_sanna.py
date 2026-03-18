from flask import Flask, request, jsonify
import json
import pandas as pd
import requests
from skill_keyword_match import skill_keyword_match
import os
from bs4 import BeautifulSoup
import urllib.parse
import pickle 
import re
from nltk.corpus import stopwords
from collections import Counter
import os
import PyPDF2
import re
from nltk.corpus import stopwords
from collections import Counter
from flask_cors import CORS


app = Flask(__name__)
CORS(app, origins=['http://localhost:3000'], supports_credentials=True)


def clean_and_extract_skills(job_descriptions_text):
    descriptions = job_descriptions_text.split("\n\n")
    job_skills_set = set()
    for description in descriptions:
        words = re.sub("[^a-zA-Z+3]", " ", description).lower().split()
        stops = set(stopwords.words("english"))
        filtered_words = [w for w in words if w not in stops]
        #job_skills = [word for word in filtered_words if word in skills_dict]
        job_skills_set.update( filtered_words  )
    return ", ".join(job_skills_set)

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
     """
    Collects job descriptions from Wuzzuf website across multiple pages and
    concatenates all the skills and descriptions found into a single string.
    Returns:
    - str: A single string containing all skill descriptions from the job postings.
    """
    # DataFrame to store job data
     wuzzuf = pd.DataFrame(columns=["job_title", "company_name", "country", "city", "job_type",
                                   "work_location", "experience_level", "yrs_exp", "industry_and_skills"])
     descriptions = []  # List to store job descriptions for each posting
     for i in range(100000):
        # Fetch page content
        response = requests.get(f'https://wuzzuf.net/search/jobs/?a=hpb%7Cspbg&q={i}')
        if response.status_code != 200:
            break  # Stop if page fails to load
        soup = BeautifulSoup(response.content, 'html.parser')
        jobs = soup.find_all("div", class_='css-pkv5jc')
        # Break the loop if no jobs are found on the page
        if len(jobs) == 0:
            break
        # Extract job details
        for job in jobs:
            try:
                job_title = job.find("h2", class_='css-m604qf').text
                company_name = job.find("div", class_="css-d7j1kk").text.split(" - ")[0]
                location_text = job.find("span", class_="css-5wys0k").text.split(", ")
                if len(location_text) > 1 and location_text[1].strip() in [
                    "Cairo", "Giza", "Sharqia", "Alexandria", "Damietta", "Dakahlia", "Fayoum",
                    "Gharbia", "Ismailia", "KafrElSheikh", "Luxor", "Matruh", "Minya", "Monufya",
                    "NewValley", "NorthSinai", "PortSaid", "Qalubia", "Qena", "RedSea", "Sohag",
                    "SouthSinai", "Suez"]:
                    country, city = "Egypt", location_text[1].strip()
                else:
                    country, city = location_text[1].strip() if len(location_text) > 1 else "Unknown", location_text[0].strip()
                job_type = job.find("span", class_="css-1ve4b75 eoyjyou0").text
                work_location = job.find("span", class_="css-o1vzmt eoyjyou0").text if job.find("span", class_="css-o1vzmt eoyjyou0") else "Not Specified"
                # Extract experience level and skills description
                exp_info = job.find("div", class_="css-1lh32fc").next_sibling
                if exp_info:
                    exp_info_text = exp_info.text
                    experience_level = exp_info_text.split(" · ")[0]
                    if "Yrs" in exp_info_text:
                        yrs_exp = exp_info_text.split(" · ")[1].split(" Yrs ")[0]
                        industry_and_skills = ", ".join(exp_info_text.split(" · ")[2:])
                    else:
                        yrs_exp, industry_and_skills = "Not Specified", ", ".join(exp_info_text.split(" · ")[1:])
                    # Append job description text for each skill
                    descriptions.append(industry_and_skills)
                    # Add job details to the DataFrame
                    wuzzuf.loc[len(wuzzuf)] = [job_title, company_name, country, city, job_type, work_location, experience_level, yrs_exp, industry_and_skills]
            except Exception as e:
                # Skip any jobs with errors in parsing
                print(f"Error parsing job: {e}")
                continue
    # Concatenate all skill descriptions into a single string
     all_descriptions = " ".join(descriptions)
     return all_descriptions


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


MODEL_PATH = 'models/model.pkl'
encode_PATH = 'models/scaler.pkl'
# Charger le modèle et le scaler au démarrage
with open(MODEL_PATH, 'rb') as model_file:
    model = pickle.load(model_file)

with open(encode_PATH, 'rb') as scaler_file:
    encoder_PATH = pickle.load(scaler_file)
@app.route('/predict', methods=['POST'])
def predict():
    # Récupérer les données JSON envoyées
    input_data = request.json
    if not input_data:
        return jsonify({'error': 'Aucune donnée envoyée pour la prédiction'}), 400
    
    try:
        # Transformer les données en DataFrame
        data_df = pd.DataFrame([input_data])
        colonnes_categorieles = data_df.select_dtypes(include='object').columns
        for col in colonnes_categorieles:
            if col in encoder_PATH:
                data_df[col] = data_df[col].transform(data_df[col])
       # Appliquer le scaler sur les données
        
        # Effectuer la prédiction
        prediction = model.predict(data_df)
        
        # Interpréter la prédiction
        if prediction[0] == 0:
            result = "NotPrometed"
        else:
            result = "IsPromoted"
        
        # Renvoie le résultat en JSON
        return jsonify({'prediction': result}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# Charger les données de description des emplois au démarrage
jobs_info_path = "data/job.json"
with open(jobs_info_path, 'r') as f:
    jobs_info = json.load(f)


def google_search(query):
    query = urllib.parse.quote_plus(query)
    url = f"https://www.google.com/search?q={query}"
    headers = {"User-Agent": "Mozilla/5.0"}
    response = requests.get(url, headers=headers)
    soup = BeautifulSoup(response.text, "html.parser")

    search_results = []
    for result in soup.find_all('div', class_='BNeawe vvjwJb AP7Wnd'):
        title = result.get_text()
        link = result.find_parent('a')['href']
        search_results.append({"title": title, "link": link})
    
    return search_results

# Mise en forme des données pour une recherche insensible à la casse
jobs_info = {job_title.lower(): [skill.lower() for skill in skills] for job_title, skills in jobs_info.items()}

# Créer le dossier uploads s'il n'existe pas
uploads_dir = 'uploads'
if not os.path.exists(uploads_dir):
    os.makedirs(uploads_dir)

@app.route('/analyze', methods=['POST'])
def analyze_cv():
    # Vérifier la présence du fichier CV dans la requête
    if 'cv' not in request.files:
        return jsonify({'error': 'Aucun fichier CV envoyé'}), 400
    
    # Obtenir le fichier CV et le lire
    cv_file = request.files['cv']
    job_title_input = request.form.get('job_title', '').lower()
    
    if not job_title_input:
        return jsonify({'error': 'Le titre de poste est requis'}), 400

    # Vérifier si le job existe dans les données chargées
    if job_title_input not in jobs_info:
        return jsonify({'error': f"Aucun emploi trouvé pour le titre : {job_title_input}"}), 404

    # Enregistrer le CV dans le dossier uploads
    cv_path = os.path.join(uploads_dir, cv_file.filename)
    cv_file.save(cv_path)

    # Obtenir les compétences associées au job sélectionné
    job_skills = jobs_info[job_title_input]
    
    # Extraire les compétences du CV en passant le chemin du fichier
    skill_match = skill_keyword_match(None)
    resume_skills = skill_match.extract_resume_keywords(cv_path)  # Passer le chemin ici
    resume_skills_list = [skill.lower() for skill in resume_skills.index]
    
    # Comparaison des compétences entre le CV et le poste
    matching_skills = set(resume_skills_list).intersection(set(job_skills))
    missing_skills = set(job_skills) - set(resume_skills_list)
    similarity_score = (len(matching_skills) / len(job_skills)) * 100
    
    # Sauvegarder les compétences manquantes dans un fichier JSON sous forme de dictionnaire
    missing_data = {
        'missing_skills': list(missing_skills)
    }
    with open('missing.json', 'w') as missing_file:
        json.dump(missing_data, missing_file)

    # Préparation de la réponse JSON
    response = {
        'resume_skills': resume_skills_list,
        'matching_skills': list(matching_skills),
        'missing_skills': list(missing_skills),
        'similarity_score': f"{similarity_score:.2f}%",
        'recommended_jobs': []
    }
    print(response)
    
    # Si le score de similarité est inférieur à 50%, recommander d'autres emplois
    if similarity_score < 50:
        # Charger les descriptions de postes additionnelles
        jobs_info_df = pd.read_csv("data/job_description.csv")
        jobs_info_df = jobs_info_df.applymap(lambda s: s.lower() if isinstance(s, str) else s)
        
        skill_match = skill_keyword_match(jobs_info_df)
        skill_match.extract_jobs_keywords()
        top_job_matches = skill_match.cal_similarity(resume_skills_list)
        
        # Ajouter les emplois recommandés dans la réponse
        response['recommended_jobs'] = top_job_matches.tolist() if isinstance(top_job_matches, pd.Series) else top_job_matches
    
    return jsonify(response)

@app.route('/search_missing_skills', methods=['GET'])
def search_missing_skills():
    with open("missing.json", 'r') as f:
        missing_skills_data = json.load(f)
    
    # Initialize search results dictionary
    search_results = {}
    
    # Iterate over the list of missing skills
    for skill in missing_skills_data["missing_skills"]:
        skill="formation "+ skill
        results = google_search(skill)
        search_results[skill] = results
    
    return jsonify(search_results)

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
if __name__ == "__main__":
    app.run(debug=True)







