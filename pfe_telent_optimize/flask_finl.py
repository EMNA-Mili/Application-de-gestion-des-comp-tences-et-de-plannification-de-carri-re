from flask import Flask, request, jsonify
import json
import http.client
import pandas as pd
import requests
from skill_keyword_match import skill_keyword_match
import os
from bs4 import BeautifulSoup
import urllib.parse
import pickle 
from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
import re
from nltk.corpus import stopwords
from collections import Counter
import os
import PyPDF2
import re
from nltk.corpus import stopwords
from collections import Counter
from flask import send_file
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import cm
from io import BytesIO
import datetime
import uuid

from flask_cors import CORS




base_dir = os.path.abspath(os.path.dirname(__file__))
app = Flask(__name__, static_folder=os.path.join(base_dir, 'static'))
CORS(app, origins=['http://localhost:4200'], supports_credentials=True)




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
import requests
from bs4 import BeautifulSoup
import pandas as pd



def scrape_wuzzuf_job_descriptions():
    """
    Scrape job descriptions from the Wuzzuf website across multiple pages.
    Returns:
        str: A concatenated string of all skill descriptions from the job postings.
    """
    wuzzuf = pd.DataFrame(columns=[
        "job_title", "company_name", "country", "city",
        "job_type", "work_location", "experience_level",
        "yrs_exp", "industry_and_skills"
    ])

    descriptions = []  # List to store job descriptions (skills)

    for i in range(100000):
        try:
            # Fetch page content
            url = f'https://wuzzuf.net/search/jobs/?a=hpb%7Cspbg&q={i}'
            response = requests.get(url, timeout=20)

            # Stop loop if the page failed to load
            if response.status_code != 200:
                print(f"Stopped at page {i}, status code: {response.status_code}")
                break

            soup = BeautifulSoup(response.content, 'html.parser')
            jobs = soup.find_all("div", class_='css-pkv5jc')

            # Stop if no jobs found on the page
            if not jobs:
                print(f"No jobs found on page {i}. Ending scrape.")
                break

            # Process each job on the page
            for job in jobs:
                try:
                    job_title = job.find("h2", class_='css-m604qf').text.strip()
                    company_name = job.find("div", class_="css-d7j1kk").text.split(" - ")[0].strip()

                    # Location extraction
                    location_text = job.find("span", class_="css-5wys0k").text.split(", ")
                    if len(location_text) > 1 and location_text[1].strip() in [
                        "Cairo", "Giza", "Sharqia", "Alexandria", "Damietta", "Dakahlia", "Fayoum",
                        "Gharbia", "Ismailia", "KafrElSheikh", "Luxor", "Matruh", "Minya", "Monufya",
                        "NewValley", "NorthSinai", "PortSaid", "Qalubia", "Qena", "RedSea", "Sohag",
                        "SouthSinai", "Suez"
                    ]:
                        country, city = "Egypt", location_text[1].strip()
                    else:
                        country = location_text[1].strip() if len(location_text) > 1 else "Unknown"
                        city = location_text[0].strip()

                    job_type = job.find("span", class_="css-1ve4b75 eoyjyou0").text.strip()
                    work_location_tag = job.find("span", class_="css-o1vzmt eoyjyou0")
                    work_location = work_location_tag.text.strip() if work_location_tag else "Not Specified"

                    # Experience level and skills
                    exp_info = job.find("div", class_="css-1lh32fc").next_sibling
                    experience_level = "Not Specified"
                    yrs_exp = "Not Specified"
                    industry_and_skills = ""

                    if exp_info:
                        exp_info_text = exp_info.text
                        parts = exp_info_text.split(" · ")
                        experience_level = parts[0]
                        if "Yrs" in exp_info_text and len(parts) > 1:
                            yrs_exp = parts[1].split(" Yrs ")[0]
                            industry_and_skills = ", ".join(parts[2:]) if len(parts) > 2 else ""
                        elif len(parts) > 1:
                            industry_and_skills = ", ".join(parts[1:])

                    descriptions.append(industry_and_skills)

                    wuzzuf.loc[len(wuzzuf)] = [
                        job_title, company_name, country, city, job_type,
                        work_location, experience_level, yrs_exp, industry_and_skills
                    ]

                except Exception as job_error:
                    print(f"Error parsing job on page {i}: {job_error}")
                    continue

        except requests.exceptions.RequestException as e:
            print(f"Scraping error on page {i}: {e}")
            break

    # Combine all skill descriptions into one string
    all_descriptions = " ".join(descriptions)
    return all_descriptions




def extract_skills_text(resume_pdf):
    resume_reader = PyPDF2.PdfReader(resume_pdf)
    
    resume_keywords = set()
    stops = set(stopwords.words("english"))

    for page in resume_reader.pages:
        text = page.extract_text().lower()
        words = re.sub("[^a-zA-Z+3]", " ", text).split()
        filtered_words = [w for w in words if w not in stops]
        resume_keywords.update(filtered_words)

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
    # Nettoyage et conversion en ensembles
    cv_skills_set = {skill.strip().lower() for skill in cv_skills_text.split(",") if skill.strip()}
    job_skills_set = {skill.strip().lower() for skill in job_skills_text.split(",") if skill.strip()}

    common_skills = cv_skills_set.intersection(job_skills_set)
    missing_skills = job_skills_set - cv_skills_set

    match_percentage = (len(common_skills) / len(job_skills_set)) * 100 if job_skills_set else 0

    return {
        "common_skills": list(common_skills),
        "missing_skills": list(missing_skills),
        "match_percentage": match_percentage,
        "has_matching_level": match_percentage >= 30
    }

def clean_description(text, max_len=300):
    if not isinstance(text, str):
        return ""
    text = text.replace('\n', ' ').replace('\r', ' ').strip()
    text = ' '.join(text.split())
    if len(text) > max_len:
        text = text[:max_len].rsplit(' ', 1)[0] + "..."
    return text


# Chemins des fichiers
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, 'model_final.pkl')
ENCODER_PATH = os.path.join(BASE_DIR, 'encoder_final.pkl')



# Charger le modèle et l'encodeur
with open(MODEL_PATH, 'rb') as model_file:
    model = pickle.load(model_file)

with open(ENCODER_PATH, 'rb') as encoder_file:
    encoder = pickle.load(encoder_file)  # Dictionnaire {colonne: LabelEncoder}

# Liste des colonnes utilisées pour entraîner le modèle
COLUMNS = [
    "department", "region", "education", "gender", "recruitment_channel",
    "no_of_trainings", "age", "previous_year_rating", "length_of_service",
    "awards_won", "avg_training_score"
]

@app.route('/predict', methods=['POST'])
def predict():
    # Récupérer les données JSON envoyées
    input_data = request.json
    if not input_data:
        return jsonify({'error': 'Aucune donnée envoyée pour la prédiction'}), 400

    try:
        # Transformer les données en DataFrame
        data_df = pd.DataFrame([input_data])

        # Vérifier que toutes les colonnes sont présentes
        missing_cols = set(COLUMNS) - set(data_df.columns)
        if missing_cols:
            return jsonify({'error': f'Colonnes manquantes: {missing_cols}'}), 400

        # Vérifier si `encoder` est bien un dictionnaire
        if not isinstance(encoder, dict):
            return jsonify({'error': 'Le fichier encoder_final.pkl ne contient pas un dictionnaire'}), 500

        # Encoder les variables catégoriques
        colonnes_categorieles = ["department", "region", "education", "gender", "recruitment_channel"]
        for col in colonnes_categorieles:
            if col in encoder:
                valeurs_inconnues = set(data_df[col]) - set(encoder[col].classes_)
                if valeurs_inconnues:
                    return jsonify({'error': f'Valeurs inconnues pour {col}: {valeurs_inconnues}'}), 400
                
                # Appliquer l'encodage
                data_df[col] = encoder[col].transform(data_df[col])

        # Réordonner les colonnes pour correspondre au modèle
        data_df = data_df[COLUMNS]

        # Effectuer la prédiction
        prediction = model.predict(data_df)

        # Interpréter la prédiction
        result = "IsPromoted" if prediction[0] == 1 else "NotPromoted"

        # Renvoie le résultat en JSON
        return jsonify({'prediction': result}), 200

    except Exception as e:
        return jsonify({'error': f'Erreur de traitement: {str(e)}'}), 500


# Charger les données de description des emplois au démarrage
jobs_info_path = "data/job.json"
base_dir = os.path.dirname(__file__)  # dossier où se trouve flask_finl.py
jobs_info_path = os.path.join(base_dir, "data", "job.json")

# Dossiers
UPLOAD_FOLDER = 'uploads'
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# Lecture du fichier
with open(jobs_info_path, "r", encoding="utf-8") as f:
    jobs_info = json.load(f)
    jobs_info = {k.lower(): [s.lower() for s in v] for k, v in jobs_info.items()}


API_KEY = "f0e6a8ed49ad7ea4cc3b480cb5cf013799dd1b27"  

def google_search(query):
    conn = http.client.HTTPSConnection("google.serper.dev")
    payload = json.dumps({"q": query})
    headers = {
        "X-API-KEY": API_KEY,
        "Content-Type": "application/json"
    }
    try:
        conn.request("POST", "/search", body=payload, headers=headers)
        res = conn.getresponse()
        if res.status == 200:
            data = json.loads(res.read().decode("utf-8"))
            return data.get("organic", [])  # Retourne les résultats naturels
    except Exception as e:
        print(f"Erreur lors de la requête Google : {e}")
    finally:
        conn.close()
    return []

# Mise en forme des données pour une recherche insensible à la casse
jobs_info = {job_title.lower(): [skill.lower() for skill in skills] for job_title, skills in jobs_info.items()}

# Créer le dossier uploads s'il n'existe pas
uploads_dir = 'uploads'
if not os.path.exists(uploads_dir):
    os.makedirs(uploads_dir)

@app.route("/analyze", methods=["POST"])
def analyze():
    if 'cv' not in request.files or 'job_title' not in request.form:
        return jsonify({"error": "CV et job_title requis"}), 400

    file = request.files['cv']
    job_title = request.form['job_title'].strip().lower()
    job_skills = jobs_info.get(job_title)
    if not job_skills:
        return jsonify({"error": "job_title non reconnu"}), 404

    file_id = uuid.uuid4().hex
    path = os.path.join(UPLOAD_FOLDER, f"{file_id}.pdf")
    file.save(path)

    skill_match = skill_keyword_match(None)
    resume_skills = skill_match.extract_resume_keywords(path)
    resume_list = [s.lower() for s in resume_skills.index]

    matching = set(resume_list) & set(job_skills)
    missing = set(job_skills) - set(resume_list)
    score = (len(matching) / len(job_skills)) * 100

    result = {
        "id": file_id,
        "resume_skills": resume_list,
        "matching_skills": list(matching),
        "missing_skills": list(missing),
        "similarity_score": round(score, 2)
    }

    with open(os.path.join(UPLOAD_FOLDER, f"{file_id}.json"), "w") as f:
        json.dump(result, f)

    return jsonify(result)
@app.route("/recommend-job", methods=["GET"])
def recommend_job():
    file_id = request.args.get("id")
    json_path = os.path.join(UPLOAD_FOLDER, f"{file_id}.json")
    if not os.path.exists(json_path):
        return jsonify({"error": "ID invalide"}), 404

    with open(json_path) as f:
        data = json.load(f)

    if data["similarity_score"] >= 30:
        return jsonify({"message": "Score suffisant, pas de recommandation de job"})

    try:
        base_dir = os.path.dirname(__file__)
        csv_path = os.path.join(base_dir, "data", "job_description.csv")
        jobs_df = pd.read_csv(csv_path).applymap(lambda x: x.lower() if isinstance(x, str) else x)
        skill_match = skill_keyword_match(jobs_df)
        skill_match.extract_jobs_keywords()
        top_jobs = skill_match.cal_similarity(data['resume_skills'])
        recommandations = []
        for job in top_jobs:
             recommandations.append({
                  "title": job.get("title", ""),
                  "similarity": job.get("similarity", 0),
                  "desc": job.get("desc", "")[:250] + "..."
             })

        return jsonify({"recommended_jobs": recommandations})
    except Exception as e:
        return jsonify({"error": f"Erreur recommandation job: {str(e)}"}), 500

@app.route("/missing_skills", methods=["GET"])
def missing_skills():
    file_id = request.args.get("id")
    json_path = os.path.join(UPLOAD_FOLDER, f"{file_id}.json")
    if not os.path.exists(json_path):
        return jsonify({"error": "ID invalide"}), 404

    with open(json_path) as f:
        data = json.load(f)

    if data["similarity_score"] < 30:
        return jsonify({"message": "Score faible, pas de formation recommandée"})

    recommended = []
    for skill in data["missing_skills"]:
        results = google_search(f"Formation {skill}")[:3]
        if results:
            recommended.append({
                "competence": skill,
                "formations": [{"titre": r["title"], "lien": r["link"]} for r in results]
            })

    return jsonify({
        "competences_manquantes": data["missing_skills"],
        "formations_recommandees": recommended
    })



def generate_report(common_skills, missing_skills, match_percentage):
    report = "🔍 Rapport d’Analyse de Compétences\n"
    report += "----------------------------------------\n\n"

    # Introduction
    report += f"Ce rapport présente une analyse comparative entre les compétences extraites des CV et celles requises par l'offre d'emploi ciblée.\n\n"

    # Compétences en commun
    if common_skills:
        report += f"✅ Compétences identifiées en commun ({len(common_skills)}):\n"
        for skill in sorted(common_skills):
            report += f"   - {skill}\n"
    else:
        report += "❌ Aucune compétence commune trouvée.\n"
    
    report += "\n"

    # Compétences manquantes
    if missing_skills:
        report += f"⚠️ Compétences requises mais non trouvées dans le CV ({len(missing_skills)}):\n"
        for skill in sorted(missing_skills):
            report += f"   - {skill}\n"
    else:
        report += "🎉 Toutes les compétences requises sont présentes dans le CV.\n"
    
    report += "\n"

    # Taux de correspondance
    report += f"📊 Taux global de correspondance : {match_percentage:.2f}%\n"

    # Conclusion basée sur le score
    if match_percentage >= 75:
        report += "\n✅ Excellent niveau de correspondance ! Le profil est fortement recommandé pour ce poste."
    elif match_percentage >= 50:
        report += "\n🟡 Niveau de correspondance satisfaisant. Quelques efforts de développement peuvent être envisagés."
    else:
        report += "\n🔴 Niveau de correspondance faible. Il est conseillé de renforcer certaines compétences techniques."

    return report


def draw_wrapped_text(pdf, text, x, y, max_width, line_height=14):
    for line in text.split('\n'):
        while line:
            split_index = len(line)
            while pdf.stringWidth(line[:split_index]) > max_width and split_index > 0:
                split_index -= 1
            pdf.drawString(x, y, line[:split_index])
            y -= line_height
            line = line[split_index:].lstrip()
            if y < 50:
                pdf.showPage()
                y = A4[1] - 50
    return y

def generate_pdf_report(common_skills, missing_skills, match_percentage, company_info):
    buffer = BytesIO()
    p = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4
    y = height - 50

    # Titre
    p.setFont("Helvetica-Bold", 16)
    p.drawString(50, y, "Rapport de Compétences")
    y -= 20
    p.setFont("Helvetica", 10)
    p.drawString(50, y, f"Date de génération : {datetime.datetime.today().strftime('%d/%m/%Y')}")
    y -= 30

    # Informations entreprise
    p.setFont("Helvetica", 12)
    for label, value in company_info.items():
        p.drawString(50, y, f"{label.capitalize()} : {value}")
        y -= 20

    # Texte rédigé
    p.setFont("Helvetica", 12)
    y -= 20

    intro = (
        f"Ce rapport présente une analyse comparative entre les compétences extraites des CV des candidats et celles attendues "
        f"par les offres d’emploi ciblées. Le taux global de correspondance s’élève à {match_percentage:.2f}%, "
        f"ce qui donne une vision générale de l’alignement des profils avec les besoins actuels du marché.\n\n"
    )

    common = (
        "Les compétences communes identifiées sont : "
        + ", ".join(sorted(common_skills)) + ".\n\n"
        if common_skills else
        "Aucune compétence commune n’a été identifiée entre les CV analysés et les offres d’emploi.\n\n"
    )

    missing = (
        "Les compétences requises mais absentes des CV sont : "
        + ", ".join(sorted(missing_skills)) + ".\n\n"
        if missing_skills else
        "Toutes les compétences requises par les offres sont présentes dans les CV analysés.\n\n"
    )

    if match_percentage >= 75:
        conclusion = "Conclusion : Le niveau de correspondance est excellent. Le profil est fortement recommandé pour les postes ciblés."
    elif match_percentage >= 50:
        conclusion = "Conclusion : Le niveau de correspondance est satisfaisant. Il est conseillé de renforcer certaines compétences spécifiques."
    else:
        conclusion = "Conclusion : Le niveau de correspondance est insuffisant. Un effort de montée en compétences est nécessaire."

    full_text = intro + common + missing + conclusion
    y = draw_wrapped_text(p, full_text, 50, y, width - 100)

    p.showPage()
    p.save()
    buffer.seek(0)
    return buffer

import uuid
from flask import url_for
@app.route('/generate-report', methods=['GET'])
def generate_report_api():
    try:
        # Étape 1 : extraire les compétences des CVs dans 'uploads/'
        directory_path = "uploads"
        all_skills_text = get_all_skills_text(directory_path)

        if not all_skills_text:
            return jsonify({"error": "Aucune compétence détectée dans les CVs"}), 400

        # Étape 2 : scraping des offres
        job_descriptions_text = scrape_wuzzuf_job_descriptions()
        if not job_descriptions_text:
            return jsonify({"error": "Aucune offre d'emploi trouvée"}), 400

        # Étape 3 : extraction des compétences depuis les offres
        job_skills_text = clean_and_extract_skills(job_descriptions_text)
        if not job_skills_text:
            return jsonify({"error": "Impossible d'extraire les compétences des offres"}), 400

        # Étape 4 : comparaison CV vs offres
        result = compare_cv_and_job_skills(all_skills_text, job_skills_text)

        # Vérification des résultats
        expected_keys = ['common_skills', 'missing_skills', 'match_percentage', 'has_matching_level']
        for key in expected_keys:
            if key not in result:
                return jsonify({"error": f"Résultat invalide : clé manquante '{key}'"}), 500

        # Étape 5 : génération du PDF
        pdf_buffer = generate_pdf_report(
            common_skills=result['common_skills'],
            missing_skills=result['missing_skills'],
            match_percentage=result['match_percentage'],
            company_info={
                "name": "Nom Entreprise",
                "sector": "Secteur Entreprise",
                "employees": "XX"
            }
        )

        # Étape 6 : sauvegarde et envoi
        os.makedirs("static/reports", exist_ok=True)
        file_name = f"rapport_{uuid.uuid4().hex}.pdf"
        file_path = os.path.join("static", "reports", file_name)
        with open(file_path, "wb") as f:
            f.write(pdf_buffer.read())

        return send_file(
            file_path,
            mimetype='application/pdf',
            as_attachment=True,
            download_name='rapport.pdf'
        )

    except Exception as e:
        print("Erreur serveur :", str(e))
        return jsonify({"error": f"Erreur de génération: {str(e)}"}), 500






if __name__ == "__main__":
    app.run(debug=True, port=4000)