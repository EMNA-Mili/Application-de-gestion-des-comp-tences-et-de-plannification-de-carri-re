import json
import pandas as pd
from skill_keyword_match import skill_keyword_match

def main():
    jobs_info_path = "data/job.json"
    with open(jobs_info_path, 'r') as f:
        jobs_info = json.load(f)
    
    jobs_info = {job_title.lower(): [skill.lower() for skill in skills] for job_title, skills in jobs_info.items()}
    
    job_title_input = input("Entrez le nom du poste que vous recherchez : ").lower()

    if job_title_input not in jobs_info:
        print(f"Aucun emploi trouvé pour le titre : {job_title_input}")
        return

    job_skills = jobs_info[job_title_input]
    print(f"Compétences requises pour le poste '{job_title_input}': {job_skills}")
    
    skill_match = skill_keyword_match(None)
    resume_skills = skill_match.extract_resume_keywords("data/CV-Bilel_Naffeti.pdf")
    resume_skills_list = [skill for skill in resume_skills.index]
    
    print("Compétences extraites du CV :\n", resume_skills_list)
    
    matching_skills = set(resume_skills_list).intersection(set(job_skills))
    missing_skills = set(job_skills) - set(resume_skills_list)

    similarity_score = (len(matching_skills) / len(job_skills)) * 100
    
    print(f"\nCompétences correspondantes : {matching_skills}")
    print(f"Compétences manquantes par rapport à l'emploi : {missing_skills}")
    print(f"Similitude entre le CV et le poste '{job_title_input}': {similarity_score:.2f}%")
    
    if similarity_score < 50:
        print("La similarité est inférieure à 50%. Recommandation d'autres emplois en cours...")
        
        jobs_info_path = "data/job_description.csv"
        jobs_info = pd.read_csv(jobs_info_path)
        
        jobs_info = jobs_info.applymap(lambda s: s.lower() if isinstance(s, str) else s)

        skill_match = skill_keyword_match(jobs_info)
        skill_match.extract_jobs_keywords()
        
        top_job_matches = skill_match.cal_similarity(resume_skills_list)
        print("Top jobs recommandés :")
        print(top_job_matches)
if __name__ == "__main__": 
    main()