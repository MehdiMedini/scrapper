import requests
from bs4 import BeautifulSoup
import csv
import time
from urllib.robotparser import RobotFileParser

BASE_URL = "https://github.com"
URL = "https://github.com/topics/iot"
ROBOTS_URL = BASE_URL + "/robots.txt"


# ---------------------------------
# Check robots.txt
# ---------------------------------
def check_robots():

    rp = RobotFileParser()
    rp.set_url(ROBOTS_URL)
    rp.read()

    if rp.can_fetch("*", URL):
        print("Scraping allowed\n")
        return True
    else:
        print("Scraping NOT allowed")
        return False


# ---------------------------------
# Scrape one page
# ---------------------------------
def scrape_page(page):

    url = f"{URL}?page={page}"

    headers = {"User-Agent": "Mozilla/5.0"}

    r = requests.get(url, headers=headers)

    soup = BeautifulSoup(r.text, "html.parser")

    repos = soup.find_all("article")

    data = []

    for repo in repos:

        # Repository name
        name_tag = repo.find("h3")

        if name_tag:
            name = name_tag.text.strip().replace("\n", "").replace(" ", "")
        else:
            name = "N/A"

        # Repository link
        link_tag = repo.find("a")

        if link_tag:
            link = BASE_URL + link_tag["href"]
        else:
            link = "N/A"

        # Description
        desc_tag = repo.find("p")
        description = desc_tag.text.strip() if desc_tag else "N/A"

        # Programming language
        lang_tag = repo.find("span", itemprop="programmingLanguage")
        language = lang_tag.text.strip() if lang_tag else "N/A"

        data.append([name, description, language, link])

    return data


# ---------------------------------
# Scrape until 1500 rows
# ---------------------------------
def scrape_all():

    all_data = []

    page = 1

    while len(all_data) < 1500:

        print("Scraping page", page)

        page_data = scrape_page(page)

        if not page_data:
            break

        all_data.extend(page_data)

        page += 1

        time.sleep(1)

    return all_data[:1500]


# ---------------------------------
# Save CSV
# ---------------------------------
def save_csv(data):

    with open("iot_repositories.csv", "w", newline="", encoding="utf-8") as f:

        writer = csv.writer(f)

        writer.writerow(["Repository", "Description", "Language", "Link"])

        writer.writerows(data)

    print("\nSaved", len(data), "rows to iot_repositories.csv")


# ---------------------------------
# MAIN
# ---------------------------------
if check_robots():

    repos = scrape_all()

    save_csv(repos)