"""
Build a knowledge graph of Tamil Nadu government schemes.

Step 1: download every scheme from tn.gov.in        -> schemes.json
Step 2: turn each scheme into facts (triples)       -> graph.json

A triple is one fact:  (Scheme) --RELATION--> (Thing)
e.g. ("Distribution of Gypsum", "FOR_CROP", "Pulses")
"""
import json
import os
import time
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup
from pydantic import BaseModel, Field
from langchain_openai import ChatOpenAI

LIST_URL = "https://www.tn.gov.in/scheme_list.php?dep_id=Mg=="
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml",
    "Accept-Language": "en-US,en;q=0.9",
}
session = requests.Session()          # reuse one connection, like a browser does
session.headers.update(HEADERS)


def fetch(url, tries=5):
    """Get a page. The site sometimes drops the connection, so wait and try again."""
    for attempt in range(1, tries + 1):
        try:
            return session.get(url, timeout=30).text
        except requests.exceptions.RequestException as error:
            if attempt == tries:
                raise
            print(f"    connection dropped, retrying in {attempt * 3}s ({type(error).__name__})")
            time.sleep(attempt * 3)


# ---------- Step 1: download the schemes ----------

def parse_detail(html):
    """Each detail page is a table of rows: | Label: | Value |"""
    soup = BeautifulSoup(html, "html.parser")
    fields = {}
    for row in soup.select("table.ng-table tr"):
        cells = row.find_all("td")
        if len(cells) == 2:
            label = cells[0].get_text(" ", strip=True).rstrip(":").strip()
            fields[label] = " ".join(cells[1].get_text(" ").split())   # tidy spaces and line breaks
    return fields


def download_schemes():
    links = BeautifulSoup(fetch(LIST_URL), "html.parser").select('a[href*="scheme_details.php"]')

    schemes = []
    for i, link in enumerate(links, start=1):
        url = urljoin(LIST_URL, link["href"])
        time.sleep(1)                  # be polite: one page per second
        f = parse_detail(fetch(url))
        schemes.append({
            "name": f.get("Scheme Title/Name") or link.get_text(strip=True),
            "url": url,
            "department": f.get("Concerned Department", ""),
            "sponsored_by": f.get("Sponsered By", ""),   # the website spells it this way
            "funding": f.get("Funding Pattern", ""),
            "beneficiaries": f.get("Beneficiaries", ""),
            "benefit_type": f.get("Types of Benefits", ""),
            "how_to_apply": f.get("How To avail", ""),
            "description": f.get("Description", ""),
        })
        print(f"  {i}/{len(links)}  {schemes[-1]['name']}")
    return schemes


# ---------- Step 2: extract facts with the LLM ----------

class SchemeFacts(BaseModel):
    crops: list[str] = Field(description="Crops named, e.g. Paddy, Maize, Pulses, Groundnut, Oilseeds. Empty if none.")
    items_given: list[str] = Field(description="Short name (1 to 3 words) of what the scheme gives or pays for, e.g. Gypsum, Certified seeds, Generator, Training, Term loan. "
                                               "Never amounts, percentages or sentences.")
    target_groups: list[str] = Field(description="Groups given priority, 1 to 3 words each, e.g. Small/Marginal farmers, SC/ST, Women, Unemployed youth. Empty if none.")
    districts: list[str] = Field(description="Tamil Nadu districts named. Empty if it is anywhere in the state.")
    apply_to: list[str] = Field(description="Office or agency to apply to, short name, e.g. Assistant Agricultural Officer, SIPCOT, TIIC. Empty if not stated.")


def clean(name):
    name = " ".join(str(name).split()).strip(" .")
    return name[:1].upper() + name[1:]


def scheme_to_triples(s, facts):
    n = s["name"]
    triples = [
        (n, "OFFERED_BY", s["department"]),
        (n, "SPONSORED_BY", s["sponsored_by"]),
        (n, "FOR", s["beneficiaries"]),
        (n, "BENEFIT_TYPE", s["benefit_type"]),
    ]
    for relation, values in [("FOR_CROP", facts.crops), ("PROVIDES", facts.items_given),
                             ("PRIORITY_FOR", facts.target_groups), ("IN_DISTRICT", facts.districts),
                             ("APPLY_TO", facts.apply_to)]:
        triples += [(n, relation, v) for v in values]
    return [(a, r, clean(b)) for a, r, b in triples if str(b).strip()]


def main():
    if os.path.exists("schemes.json"):
        print("Using saved schemes.json (delete it to download again)")
        schemes = json.load(open("schemes.json", encoding="utf-8"))
    else:
        print("Downloading schemes from tn.gov.in ...")
        schemes = download_schemes()
        json.dump(schemes, open("schemes.json", "w", encoding="utf-8"), indent=2, ensure_ascii=False)

    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0).with_structured_output(SchemeFacts)
    triples = []
    print("Extracting facts ...")
    for i, s in enumerate(schemes, start=1):
        facts = llm.invoke(
            "Extract facts from this Tamil Nadu government scheme. Use only what is written.\n\n"
            f"Name: {s['name']}\nFunding: {s['funding']}\nBeneficiaries: {s['beneficiaries']}\n"
            f"How to apply: {s['how_to_apply']}\nDescription: {s['description']}"
        )
        triples += scheme_to_triples(s, facts)
        print(f"  {i}/{len(schemes)}  {s['name']}")

    json.dump({"schemes": schemes, "triples": triples},
              open("graph.json", "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    print(f"\nSaved graph.json: {len(schemes)} schemes, {len(triples)} facts")


if __name__ == "__main__":
    main()
