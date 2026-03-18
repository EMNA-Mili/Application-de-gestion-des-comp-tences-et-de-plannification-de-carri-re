# -*- coding: utf-8 -*-
"""

Tokenize text, extract keywords, and recommend jobs by matching keywords from resume with jobs
"""

import re
from nltk.corpus import stopwords
from collections import Counter 
import pandas as pd
import PyPDF2
import matplotlib.pyplot as plt
from wordcloud import WordCloud

# The following data science skill sets are modified from 
# https://github.com/yuanyuanshi/Data_Skills/blob/master/data_skills_1.py
program_languages = ['bash', 'r', 'python', 'java',"C#", 'c++', 'ruby', 'perl', 'matlab', 'javascript', 'scala', 'php']
analysis_software = ['excel', 'tableau', 'sas', 'spss', 'd3', 'saas', 'pandas', 'numpy', 'scipy', 'sps', 'spotfire', 'scikit', 'splunk', 'power', 'h2o']
ml_framework = ['pytorch', 'tensorflow', 'caffe', 'caffe2', 'cntk', 'mxnet', 'paddle', 'keras', 'bigdl']
bigdata_tool = ['hadoop', 'mapreduce', 'spark', 'pig', 'hive', 'shark', 'oozie', 'zookeeper', 'flume', 'mahout', 'etl']
ml_platform = ['aws', 'azure', 'google', 'ibm']
methodology = ['agile', 'devops', 'scrum']
databases = ['sql', 'nosql', 'hbase', 'cassandra', 'mongodb', 'mysql', 'mssql', 'postgresql', 'oracle', 'rdbms', 'bigquery']
overall_skills_dict = program_languages + analysis_software + ml_framework + bigdata_tool + databases + ml_platform + methodology
education = ['master', 'phd', 'undergraduate', 'bachelor', 'mba']
overall_dict = overall_skills_dict + education

class skill_keyword_match:
    def __init__(self, jobs_list):
        self.jobs_info_df = pd.DataFrame(jobs_list)
          
    def keywords_extract(self, text): 
        text = re.sub("[^a-zA-Z+3]", " ", text).lower().split()
        stops = set(stopwords.words("english"))
        text = [w for w in text if w not in stops]
        text = list(set(text))
        keywords = [word for word in text if word in overall_dict]
        return keywords
     
    def keywords_count(self, keywords, counter): 
        keyword_count = pd.DataFrame(columns=['Freq'])
        for each_word in keywords: 
            keyword_count.loc[each_word] = {'Freq': counter[each_word]}
        return keyword_count
    
    def exploratory_data_analysis(self):
        doc_freq = Counter() 
        f = [doc_freq.update([word.lower() for word in item]) for item in self.jobs_info_df['keywords']]
        
        overall_skills_df = self.keywords_count(overall_skills_dict, doc_freq)
        overall_skills_df['Freq_perc'] = (overall_skills_df['Freq'])*100/self.jobs_info_df.shape[0]
        overall_skills_df = overall_skills_df.sort_values(by='Freq_perc', ascending=False)  
        plt.figure(figsize=(14,8))
        overall_skills_df.iloc[0:30, overall_skills_df.columns.get_loc('Freq_perc')].plot.bar()
        plt.title('Percentage of Required Data Skills in Data Scientist/Engineer/Analyst Job Posts')
        plt.ylabel('Percentage Required in Jobs (%)')
        plt.xticks(rotation=30)
        plt.show()
        
        all_keywords_str = self.jobs_info_df['keywords'].apply(' '.join).str.cat(sep=' ')        
        wordcloud = WordCloud(background_color="white").generate(all_keywords_str)
        plt.figure()
        plt.imshow(wordcloud, interpolation="bilinear")
        plt.axis("off")
        plt.show()
    
    def get_jaccard_sim(self, x_set, y_set): 
        intersection = x_set.intersection(y_set)
        return float(len(intersection)) / (len(x_set) + len(y_set) - len(intersection))
    
    def cal_similarity(self, resume_keywords):
     num_jobs_return = 5
     similarity = []
     for job_skills in self.jobs_info_df['keywords']:
        similarity.append(self.get_jaccard_sim(set(resume_keywords), set(job_skills)))
     self.jobs_info_df['similarity'] = similarity

    # Sort jobs by similarity and get the top matches
     top_matches = self.jobs_info_df.sort_values(by='similarity', ascending=False).head(num_jobs_return)

    # Convert top matches to a list of dictionaries
     recommended_jobs = top_matches[['title', 'desc', 'similarity']].to_dict(orient='records')
    
     return recommended_jobs
      
    def extract_jobs_keywords(self):
        self.jobs_info_df['keywords'] = [self.keywords_extract(job_desc) for job_desc in self.jobs_info_df['desc']]
        
    def extract_resume_keywords(self, resume_pdf): 
     resume_file = open(resume_pdf, 'rb')
     resume_reader = PyPDF2.PdfReader(resume_file)

    # Extraction de contenu
     resume_content = [resume_reader.pages[x].extract_text().lower() for x in range(len(resume_reader.pages))]
    
    # Extraction des mots-clés en fonction du dictionnaire global
     resume_keywords = [self.keywords_extract(page) for page in resume_content]
    
    # Aplatir la liste de listes
     flat_resume_keywords = [kw for sublist in resume_keywords for kw in sublist]
    
    # Créer un ensemble de mots-clés trouvés dans le CV
     resume_keywords_set = set(flat_resume_keywords)
    
    # Conserver uniquement les compétences qui sont dans overall_dict
     filtered_keywords = resume_keywords_set.intersection(set(overall_dict))

    # Compter la fréquence des compétences filtrées
     resume_freq = Counter([kw for kw in flat_resume_keywords if kw in filtered_keywords])
    
    # Création d'un DataFrame avec les compétences trouvées et leurs fréquences
     resume_skills = self.keywords_count(filtered_keywords, resume_freq)

     return resume_skills
