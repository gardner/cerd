import re
import os
import shutil
from bs4 import BeautifulSoup
from curl_cffi.requests import Session
from urllib.parse import urljoin

# Initialize global session
session = Session(impersonate="chrome")

def extract_civil_society_links(html_content):
    """
    Extracts links to 'Info from Civil Society Organizations' documents.
    Returns a list of dictionaries: [{'url': url, 'country': country_name}]
    """
    links = []
    soup = BeautifulSoup(html_content, 'lxml')

    # Find the reports table (dgReports)
    # We need to iterate through rows to find Country headers and then the Info row
    # The ID is usually ctl00_ContentPlaceHolder1_dgReports_ctl00
    # But let's be more general and look for the table that contains "Info from Civil Society Organizations"
    # or just iterate all master tables.

    tables = soup.find_all('table', class_='rgMasterTable')

    for grid in tables:
        rows = grid.find_all('tr')

        current_country = "Unknown"

        for i, row in enumerate(rows):
            # Check for Country Header
            country_header = row.find('h2', class_='country')
            if country_header:
                text = country_header.get_text(strip=True)
                img = country_header.find('img')
                if img and img.get('alt'):
                    current_country = img.get('alt').strip()
                else:
                    # Fallback
                    current_country = text.split('Monday')[0].split('Tuesday')[0].strip()

            # Check if row contains "Info from Civil Society Organizations"
            if "Info from Civil Society Organizations" in row.get_text():
                # Ensure this is the leaf row (does not contain a nested table)
                # If it contains a table, it's a container row, so we skip it
                if row.find('table'):
                    continue

                # The documents are in the next sibling row
                next_row = row.find_next_sibling('tr')
                if next_row:
                    anchors = next_row.find_all('a', href=True)
                    for a in anchors:
                        if 'treatybodyexternal/download.aspx' in a['href'].lower():
                            links.append({
                                'url': a['href'],
                                'country': current_country
                            })

    return links

def get_document_info(html_content):
    """
    Extracts document URL, type, and suggested filename from the detail page content.
    Priority:
    1. PDF
    2. DOCX
    3. DOC
    4. HTML
    5. Other

    Language Priority:
    1. English
    2. Any other language

    Returns a dictionary: {'url': string, 'type': string, 'suggested_filename': string}
    """
    soup = BeautifulSoup(html_content, 'lxml')
    candidates = []

    # Find the documents table
    tables = soup.find_all('table', class_='rgMasterTable')

    for table in tables:
        # Check headers to confirm it's the right table
        headers = [th.get_text(strip=True).lower() for th in table.find_all('th')]
        if 'language' not in headers:
            continue

        rows = table.find_all('tr')
        for row in rows:
            cells = row.find_all('td')
            if not cells:
                continue

            language = cells[0].get_text(strip=True).lower()

            links = row.find_all('a', href=True)
            for link in links:
                href = link['href']
                title = link.get('title', '').lower()
                text = link.get_text(strip=True)

                # Skip empty or hash links
                if not href or href == '#' or 'javascript' in href:
                    continue

                doc_type = 'other'
                lower_href = href.lower()

                if 'pdf' in title or lower_href.endswith('.pdf'):
                    doc_type = 'pdf'
                elif 'docx' in title or lower_href.endswith('.docx'):
                    doc_type = 'docx'
                elif 'doc' in title or lower_href.endswith('.doc'):
                    doc_type = 'doc'
                elif 'html' in title or lower_href.endswith('.html') or lower_href.endswith('.htm'):
                    doc_type = 'html'

                # Suggested filename from text or title
                suggested_filename = text if text else title
                if not suggested_filename:
                    suggested_filename = "document"

                candidates.append({
                    'url': href,
                    'type': doc_type,
                    'language': language,
                    'suggested_filename': suggested_filename
                })

    # Sort/Filter candidates
    def score(c):
        s = 0
        # Language preference
        if 'english' in c['language']:
            s += 100

        # Type preference
        if c['type'] == 'pdf':
            s += 50
        elif c['type'] == 'docx':
            s += 40
        elif c['type'] == 'doc':
            s += 30
        elif c['type'] == 'html':
            s += 20
        elif c['type'] == 'other':
            s += 10

        return s

    if not candidates:
        return {}

    best_candidate = max(candidates, key=score)
    return {
        'url': best_candidate['url'],
        'type': best_candidate['type'],
        'suggested_filename': best_candidate['suggested_filename']
    }

def sanitize_filename(filename):
    """
    Sanitize the filename to be safe for the filesystem.
    """
    # Remove invalid characters
    filename = re.sub(r'[<>:"/\\|?*]', '', filename)
    # Replace spaces with underscores
    filename = filename.replace(' ', '_')
    # Limit length
    return filename[:200]

def download_file(url, directory, suggested_filename, doc_type):
    """
    Downloads a file from the URL to the directory.
    Determines filename from Content-Disposition header or uses suggested_filename.
    """
    if not os.path.exists(directory):
        os.makedirs(directory)

    try:
        response = session.get(url)
        response.raise_for_status()

        filename = None

        # Try to get filename from Content-Disposition
        content_disposition = response.headers.get('Content-Disposition')
        if content_disposition:
            # Look for filename="name" or filename*=utf-8''name
            matches = re.findall(r'filename\*=UTF-8\'\'(.+)|filename="([^"]+)"|filename=([^;]+)', content_disposition)
            if matches:
                # matches is a list of tuples, we take the first non-empty group from the first match
                for match in matches:
                    for group in match:
                        if group:
                            filename = group
                            break
                    if filename:
                        break

        if not filename:
            # Fallback to suggested filename
            filename = suggested_filename
            if not filename.lower().endswith(f".{doc_type}") and doc_type != 'other':
                filename = f"{filename}.{doc_type}"

        # Sanitize filename
        from urllib.parse import unquote
        filename = unquote(filename)
        filename = sanitize_filename(filename)

        # Ensure extension is present if missing (and we know the type)
        if doc_type != 'other' and not any(filename.lower().endswith(ext) for ext in ['.pdf', '.docx', '.doc', '.html', '.htm']):
             filename = f"{filename}.{doc_type}"

        destination = os.path.join(directory, filename)

        # Handle duplicates
        base, ext = os.path.splitext(destination)
        counter = 1
        while os.path.exists(destination):
            destination = f"{base}_{counter}{ext}"
            counter += 1

        print(f"Downloading {doc_type} to {destination}...")

        with open(destination, 'wb') as out_file:
            out_file.write(response.content)

        return destination

    except Exception as e:
        print(f"Error downloading {url}: {e}")
        return None


def main():
    seed_url = 'https://tbinternet.ohchr.org/_layouts/15/treatybodyexternal/SessionDetails1.aspx?SessionID=2793&Lang=en'
    base_url = 'https://tbinternet.ohchr.org'

    print(f"Fetching seed URL: {seed_url}")
    response = session.get(seed_url)
    response.raise_for_status()

    links = extract_civil_society_links(response.text)
    print(f"Found {len(links)} links.")

    for i, item in enumerate(links):
        relative_link = item['url']
        country = item['country']

        full_link = urljoin(base_url, relative_link)
        print(f"Processing {i+1}/{len(links)}: {country} - {full_link}")

        try:
            doc_page = session.get(full_link)
            doc_page.raise_for_status()

            info = get_document_info(doc_page.text)
            if info:
                doc_url = urljoin(base_url, info['url'])
                doc_type = info['type']
                suggested_filename = info['suggested_filename']

                # Normalize country name for directory
                country_dir_name = country.lower().replace(' ', '_')
                country_dir = os.path.join("data", country_dir_name)

                download_file(doc_url, country_dir, suggested_filename, doc_type)
            else:
                print("No suitable document found.")

        except Exception as e:
            print(f"Error processing {full_link}: {e}")

if __name__ == "__main__":
    main()
