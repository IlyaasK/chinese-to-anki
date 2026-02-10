import requests
import os
from bs4 import BeautifulSoup
import re
import logging

class CanvasScraper:
    def __init__(self, base_url, session_cookie, course_id):
        self.base_url = base_url
        self.course_id = course_id
        self.session_cookie = session_cookie
        self.session = requests.Session()
        
        # Set cookies: typically 'canvas_session' or '_csrf_token' + others might be needed
        # The user provides 'canvas_session', let's set it.
        # Often we need '_csrf_token' too, but sometimes session cookie is enough for GET requests.
        self.session.cookies.set('canvas_session', session_cookie)
        
        # Mimic a browser
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/90.0.4430.212 Safari/537.36'
        })

    def get_modules_page(self):
        url = f"{self.base_url}/courses/{self.course_id}/modules"
        response = self.session.get(url)
        if response.status_code != 200:
            logging.error(f"Failed to fetch modules page. Status: {response.status_code}")
            return None
        return response.text

    def find_weekly_pdf(self, week_number=None):
        html = self.get_modules_page()
        if not html:
            return []
        
        soup = BeautifulSoup(html, 'lxml')
        
        # Logic to find the module. 
        # Modules are usually in div with class 'item-group-condensed' or similar
        # We look for header containing "Week X"
        modules = soup.find_all('div', class_='item-group-module')
        
        target_pdfs = []
        
        # If week_number is None, try to guess or find the latest?
        # Let's search for "Week {week_number}" if provided
        search_term = f"Week {week_number}" if week_number else "Week"
        
        for module in modules:
            header = module.find('header')
            if not header: continue
            
            module_name = header.get_text().strip()
            
            # Very simple matching
            if week_number and search_term not in module_name:
                continue
                
            logging.info(f"Checking module: {module_name}")
            
            # Find items in this module
            items = module.find_all('li', class_='context_module_item')
            for item in items:
                # We want files. Usually have class 'attachment_linked' or explicit file icon
                # Or just check links ending in .pdf
                links = item.find_all('a')
                for link in links:
                    href = link.get('href', '')
                    title = link.get('title', '')
                    text = link.get_text().strip()
                    
                    # Heuristic: "Dialogue and vocabulary" in text/title AND pdf
                    # The download link usually has /download or fails to open in browser without view
                    # Canvas file links looks like: /courses/1833048/files/123456/download?wrap=1
                    # Or /courses/1833048/files/123456...
                    
                    if "Dialogue" in text and ("vocabulary" in text or "vocab" in text):
                        # This matches the user's file pattern
                        # We need the direct download link.
                        # Usually scraping the file page URL -> then finding download link
                        if "/files/" in href:
                             file_id = href.split('/files/')[1].split('/')[0].split('?')[0]
                             download_url = f"{self.base_url}/courses/{self.course_id}/files/{file_id}/download?download_frd=1"
                             target_pdfs.append({"name": text + ".pdf", "url": download_url})
                             
        return target_pdfs

    def download_file(self, url, filename, download_dir):
        if not os.path.exists(download_dir):
            os.makedirs(download_dir)
            
        path = os.path.join(download_dir, filename)
        logging.info(f"Downloading {url} to {path}...")
        
        try:
            r = self.session.get(url, stream=True)
            if r.status_code == 200:
                with open(path, 'wb') as f:
                    for chunk in r.iter_content(chunk_size=8192):
                        f.write(chunk)
                return path
            else:
                logging.error(f"Download failed with status {r.status_code}")
                return None
        except Exception as e:
            logging.error(f"Download error: {e}")
            return None
