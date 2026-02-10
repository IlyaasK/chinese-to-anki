from canvas_client import CanvasClient
import json

def test_connection():
    try:
        with open('config.json', 'r') as f:
            config = json.load(f)
        
        client = CanvasClient(config['CANVAS_URL'], config['CANVAS_TOKEN'], config['COURSE_ID'])
        print(f"Successfully connected to course: {client.course.name}")
        
        print("Listing first 5 modules:")
        modules = client.get_modules()
        for i, module in enumerate(modules):
            if i >= 5: break
            print(f"- {module.name}")
            
    except Exception as e:
        print(f"Connection failed: {e}")

if __name__ == "__main__":
    test_connection()
