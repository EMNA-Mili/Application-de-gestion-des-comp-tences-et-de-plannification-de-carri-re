from flask import Flask, request, jsonify
import json
import pandas as pd
import requests
from skill_keyword_match import skill_keyword_match
import os
from bs4 import BeautifulSoup
import urllib.parse
app = Flask(__name__)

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


if __name__ == "__main__":
    app.run(debug=True)
