import sys 

from skill_keyword_match import skill_keyword_match
import pandas as pd 

def main():
    # ---------------------------------------------------
    # ---- Charger les données des emplois sauvegardées ----
    # ---------------------------------------------------
    jobs_info_path = "data/job_description.csv"  # Remplacez avec votre chemin
    jobs_info = pd.read_csv(jobs_info_path)  # Ou pd.read_json() si vous avez un fichier JSON
    
    # ---------------------------------------------------
    # -------- Extraction des mots-clés et analyse --------
    # ---------------------------------------------------
    skill_match = skill_keyword_match(jobs_info)
    skill_match.extract_jobs_keywords()
    
    # Afficher l'analyse exploratoire des données
    skill_match.exploratory_data_analysis()

    # ---------------------------------------------------
    # -- Recommandation d'emploi basée sur les compétences --
    # ---------------------------------------------------
    resume_skills = skill_match.extract_resume_keywords("data/CV-Bilel_Naffeti.pdf")
    print(resume_skills)
    top_job_matches = skill_match.cal_similarity(resume_skills.index)
    
    # Sauvegarder les résultats dans un fichier
    top_job_matches.to_csv('result_job.csv', index=False)
    print('Fichier des emplois recommandés sauvegardé')
    
    
if __name__ == "__main__": 
    main()
