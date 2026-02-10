import json
import requests
import logging

class AnkiConnect:
    def __init__(self, url="http://localhost:8765"):
        self.url = url

    def request(self, action, **params):
        return {'action': action, 'params': params, 'version': 6}

    def invoke(self, action, **params):
        requestJson = json.dumps(self.request(action, **params))
        try:
            response = requests.post(self.url, data=requestJson)
            response_data = json.loads(response.text)
            if len(response_data) != 2:
                logging.error('response has an unexpected number of fields')
                return None
            if 'error' not in response_data:
                logging.error('response is missing required error field')
                return None
            if 'result' not in response_data:
                logging.error('response is missing required result field')
                return None
            if response_data['error'] is not None:
                logging.error(f"AnkiConnect Error: {response_data['error']}")
                return None
            return response_data['result']
        except Exception as e:
            logging.error(f"Failed to connect to AnkiConnect at {self.url}: {e}")
            return None

    def import_package(self, path):
        # The path must be absolute
        return self.invoke('importPackage', path=path)
