import os
import shutil
from flask import Flask, jsonify, request
from flask_cors import CORS

app = Flask(__name__)





# 🔹 File category mapping based on MIME type or extension
CATEGORIES = {
    'Documents': ['.pdf', '.doc', '.docx', '.txt', '.xls', '.xlsx', '.ppt', '.pptx'],
    'Images': ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.svg', '.webp'],
    'Videos': ['.mp4', '.avi', '.mov', '.mkv', '.flv', '.wmv'],
    'Audio': ['.mp3', '.wav', '.aac', '.flac', '.ogg', '.m4a'],
    'Archives': ['.zip', '.rar', '.7z', '.tar', '.gz'],
}



CORS(app)  # Allow frontend (localhost:3000) to access backend (localhost:5000)


# ✅ Function to organize files
def organize_files(folder_path):
    print(f"Organizing files in: {folder_path}")
    files = [f for f in os.listdir(folder_path) if os.path.isfile(os.path.join(folder_path, f))]

    if not files:
        return {"message": "No files found in this directory."}

    for file in files:
        file_extension = os.path.splitext(file)[1][1:]  # Get extension
        if not file_extension:
            file_extension = "NO_EXTENSION"

        folder_name = file_extension.upper() + "_Files"
        folder_dir = os.path.join(folder_path, folder_name)

        if not os.path.exists(folder_dir):
            os.makedirs(folder_dir)

        shutil.move(os.path.join(folder_path, file), os.path.join(folder_dir, file))

    print("✅ File organization complete.")
    return {"message": f"Files organized successfully in {folder_path}"}


# ✅ Route to organize files
@app.route('/organize', methods=['POST'])
def organize_route():
    data = request.get_json()
    folder_path = data.get("folder_path")

    if not folder_path or not os.path.exists(folder_path):
        return jsonify({"error": "Invalid folder path!"}), 400

    result = organize_files(folder_path)
    return jsonify(result)



#new added feauters


def get_category(ext):
    for cat, exts in CATEGORIES.items():
        if ext.lower() in exts:
            return cat
    return 'Other'


@app.route('/scan', methods=['POST'])
def scan_folder():
    data = request.get_json()
    folder_path = data.get('folder_path')
    if not folder_path or not os.path.exists(folder_path):
        return jsonify({'error': 'Invalid or missing folder path'}), 400

    analysis = analyze_folder(folder_path)
    return jsonify(analysis)




def analyze_folder(path):
    total_size = 0
    total_files = 0
    category_data = {cat: {'count': 0, 'size': 0} for cat in list(CATEGORIES.keys()) + ['Other']}

    for root, _, files in os.walk(path):
        for file in files:
            total_files += 1
            file_path = os.path.join(root, file)
            ext = os.path.splitext(file)[1]
            size = os.path.getsize(file_path)
            total_size += size
            category = get_category(ext)
            category_data[category]['count'] += 1
            category_data[category]['size'] += size

    return {
        'total_files': total_files,
        'total_size_mb': round(total_size / (1024 * 1024), 2),
        'categories': [
            {
                'name': cat,
                'count': data['count'],
                'size_mb': round(data['size'] / (1024 * 1024), 2)
            } for cat, data in category_data.items()
        ]
    }



if __name__ == "__main__":
    app.run(debug=True, port=5000)
