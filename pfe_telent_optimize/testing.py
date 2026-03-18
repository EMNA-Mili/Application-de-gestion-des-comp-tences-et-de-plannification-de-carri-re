import time
import pandas as pd
import requests
from bs4 import BeautifulSoup

def scrape_linkedin_job_descriptions():
    wuzzuf = pd.DataFrame(columns=["job_title", "company_name", "country", "city", "job_type",
                                   "work_location", "experience_level", "yrs_exp", "industry_and_skills"])
    descriptions = []

    for i in range(1, 20):  # Limité à 20 pages max
        print(f"Scraping page {i}...")
        url = f'https://wuzzuf.net/search/jobs/?a=hpb%7Cspbg&q={i}'
        response = requests.get(url)

        if response.status_code != 200:
            print("Request failed, stopping.")
            break

        soup = BeautifulSoup(response.content, 'html.parser')
        jobs = soup.find_all("div", class_='css-pkv5jc')
        if not jobs:
            print("No jobs found on this page.")
            break

        for job in jobs:
            try:
                job_title = job.find("h2", class_='css-m604qf').text.strip()
                company_name = job.find("div", class_="css-d7j1kk").text.split(" - ")[0].strip()
                location_text = job.find("span", class_="css-5wys0k").text.split(", ")

                if len(location_text) > 1:
                    city = location_text[1].strip()
                    country = "Egypt" if city in [
                        "Cairo", "Giza", "Sharqia", "Alexandria", "Damietta", "Dakahlia", "Fayoum",
                        "Gharbia", "Ismailia", "KafrElSheikh", "Luxor", "Matruh", "Minya", "Monufya",
                        "NewValley", "NorthSinai", "PortSaid", "Qalubia", "Qena", "RedSea", "Sohag",
                        "SouthSinai", "Suez"
                    ] else "Unknown"
                else:
                    city, country = "Unknown", "Unknown"

                job_type = job.find("span", class_="css-1ve4b75").text.strip()
                work_location_tag = job.find("span", class_="css-o1vzmt")
                work_location = work_location_tag.text.strip() if work_location_tag else "Not Specified"

                exp_div = job.find("div", class_="css-1lh32fc")
                exp_info = exp_div.find_next_sibling("div") if exp_div else None

                experience_level = yrs_exp = industry_and_skills = "Not Specified"

                if exp_info:
                    exp_text = exp_info.text
                    exp_parts = exp_text.split(" · ")
                    experience_level = exp_parts[0] if len(exp_parts) > 0 else "Not Specified"
                    if len(exp_parts) > 1 and "Yrs" in exp_parts[1]:
                        yrs_exp = exp_parts[1].split(" Yrs")[0]
                        industry_and_skills = ", ".join(exp_parts[2:]) if len(exp_parts) > 2 else ""
                    else:
                        industry_and_skills = ", ".join(exp_parts[1:])

                descriptions.append(industry_and_skills)
                wuzzuf.loc[len(wuzzuf)] = [job_title, company_name, country, city, job_type,
                                           work_location, experience_level, yrs_exp, industry_and_skills]
            except Exception as e:
                print(f"Error parsing job: {e}")
                continue

        time.sleep(1)  # Pause entre les pages pour éviter les blocages

    all_descriptions = " ".join(descriptions)
    wuzzuf.to_csv("wuzzuf_jobs.csv", index=False)
    print("✅ Scraping terminé et données sauvegardées dans wuzzuf_jobs.csv")
    return all_descriptions
if __name__ == "__main__":
    all_skills_text = scrape_linkedin_job_descriptions()
    print(all_skills_text[:1000])  # Pour afficher un aperçu
