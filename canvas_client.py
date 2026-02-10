import os
import requests
from canvasapi import Canvas
from datetime import datetime, timedelta

class CanvasClient:
    def __init__(self, api_url, api_token, course_id):
        self.canvas = Canvas(api_url, api_token)
        self.course = self.canvas.get_course(course_id)

    def get_modules(self):
        return self.course.get_modules()

    def get_files_from_module(self, module):
        files = []
        for item in module.get_module_items():
            if item.type == 'File':
                # The item itself might not have the url, need to get the file object
                # item.content_id is the file ID
                try:
                    file_obj = self.course.get_file(item.content_id)
                    files.append(file_obj)
                except Exception as e:
                    print(f"Error fetching file {item.title}: {e}")
        return files

    def retrieve_weekly_pdfs(self, week_number=None):
        """
        Retrieves PDFs for a specific week.
        If week_number is None, tries to guess based on current date or latest module.
        """
        modules = self.get_modules()
        target_files = []
        
        # Simple logic: Look for "Week X" in module name
        # If week_number is not provided, maybe we find the module that is currently active?
        # Or just the latest one?
        # The user said "every Tuesday ... for the new week".
        # So we probably want the module that matches the current week's number or name.
        
        # Let's try to match "Week {n}"
        search_term = f"Week {week_number}" if week_number else "Week" # Fallback needs improvement
        
        for module in modules:
            if week_number and search_term.lower() in module.name.lower():
                 print(f"Found module: {module.name}")
                 target_files.extend(self.get_files_from_module(module))
            elif not week_number:
                 # Logic to determine "current" week if not specified? 
                 # For now, let's just print available modules if debugging
                 pass

        return [f for f in target_files if f.display_name.lower().endswith('.pdf')]

    def download_file(self, file_obj, download_dir):
        if not os.path.exists(download_dir):
            os.makedirs(download_dir)
        
        path = os.path.join(download_dir, file_obj.display_name)
        file_obj.download(path)
        return path
