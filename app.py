import os
import shutil
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

def get_latest_files(source_path):
    projects = {}

    for file in os.listdir(source_path):
        full_path = os.path.join(source_path, file)

        if not os.path.isfile(full_path):
            continue

        if '-' not in file:
            continue

        project_name = file.split('-')[0]
        modified_time = os.path.getmtime(full_path)

        if project_name not in projects:
            projects[project_name] = (full_path, modified_time)
        else:
            if modified_time > projects[project_name][1]:
                projects[project_name] = (full_path, modified_time)

    return projects


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/process', methods=['POST'])
def process():
    source = request.form.get('source')
    destination = request.form.get('destination')

    if not os.path.isdir(source):
        return jsonify({'error': 'Invalid source path'})

    if not os.path.isdir(destination):
        return jsonify({'error': 'Invalid destination path'})

    latest_files = get_latest_files(source)
    moved_files = []

    for project, (file_path, _) in latest_files.items():
        dest_path = os.path.join(destination, os.path.basename(file_path))
        shutil.move(file_path, dest_path)
        moved_files.append(os.path.basename(file_path))

    return jsonify({
        'status': 'success',
        'total_projects': len(latest_files),
        'files_moved': moved_files
    })


if __name__ == '__main__':
    app.run(debug=True)