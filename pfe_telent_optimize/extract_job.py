import json
import pandas as pd
from skill_keyword_match import skill_keyword_match
def main():
    # ---------------------------------------------------
    # ---- Charger les données des emplois depuis le fichier JSON ----
    # ---------------------------------------------------
    jobs_info_path = "job.json"  # Remplacez par le chemin correct
    with open(jobs_info_path, 'r') as f:
        jobs_info = json.load(f)  # Charger les données JSONda
    # ---- Demander à l'utilisateur de spécifier un job ----
    # ---------------------------------------------------
    job_title_input = input("Entrez le nom du poste que vous recherchez : ").title()

    # ---------------------------------------------------
    # -- Vérifier si le job existe dans le fichier JSON ----
    # ---------------------------------------------------
    if job_title_input not in jobs_info:
        print(f"Aucun emploi trouvé pour le titre : {job_title_input}")
        return

    # Obtenir les compétences associées au job sélectionné
    job_skills = jobs_info[job_title_input]
    print(f"Compétences requises pour le poste '{job_title_input}': {job_skills}")
    
    # ---------------------------------------------------
    # -------- Extraction des mots-clés et analyse --------
    # ---------------------------------------------------
    skill_match = skill_keyword_match(None)  # On ne passe pas d'offres d'emploi ici
    resume_skills = skill_match.extract_resume_keywords("data/CV-Bilel_Naffeti.pdf")
    resume_skills_list = list(resume_skills.index)  # Les compétences du CV
    
    print("Compétences extraites du CV :\n", resume_skills_list)
    
    # ---------------------------------------------------
    # -- Comparaison des compétences CV et compétences du job ----
    # ---------------------------------------------------
    matching_skills = set(resume_skills_list).intersection(set(job_skills))
    missing_skills = set(job_skills) - set(resume_skills_list)

    # Calculer la similarité en pourcentage
    similarity_score = (len(matching_skills) / len(job_skills)) * 100
    
    print(f"\nCompétences correspondantes : {matching_skills}")
    print(f"Compétences manquantes par rapport à l'emploi : {missing_skills}")
    print(f"Similitude entre le CV et le poste '{job_title_input}': {similarity_score:.2f}%")
    
    # ---------------------------------------------------
    # -- Sauvegarder les résultats dans un fichier CSV ----
    # ---------------------------------------------------
    result_data = {
        'Matching Skills': list(matching_skills),
        'Missing Skills': list(missing_skills),
        'Similarity Score': [f"{similarity_score:.2f}%"]
    }
    result_df = pd.DataFrame(dict([(k, pd.Series(v)) for k, v in result_data.items()]))
    result_df.to_csv('result_job.csv', index=False)
    print('Fichier des compétences recommandées sauvegardé')

if __name__ == "__main__":
    main()
