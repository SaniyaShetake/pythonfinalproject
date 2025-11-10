


from flask import Flask, render_template, request, redirect, url_for, flash, session
import csv, json

app = Flask(__name__)
app.secret_key = "supersecretkey"

# ------------------ Helper Functions ------------------
def parse_json_field(value):
    """Safely parse a JSON-like string from CSV. Returns empty list if invalid."""
    if value and value.strip():
        try:
            parsed = json.loads(value.replace("'", '"'))
            return parsed if isinstance(parsed, list) else []
        except json.JSONDecodeError:
            return []
    return []


def load_pets():
    pets = []
    with open('pets.csv', newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            row['primary_photo_cropped'] = parse_json_field(row.get('primary_photo_cropped', '[]'))
            row['breeds'] = parse_json_field(row.get('breeds', '{}'))
            row['attributes'] = parse_json_field(row.get('attributes', '{}'))
            pets.append(row)
    return pets

import os
import os
# def load_available_pets():
#     pets_data = load_pets()
#     pets = []
#     folder = 'static/adoptable'
    
#     for filename in os.listdir(folder):
#         if filename.lower().endswith(('.png', '.jpg', '.jpeg', '.gif')):
#             # Extract the pet_id from filename: 48549549_adoptable_resized.jpg
#             pet_id = filename.split('_')[0]
#             pet_obj = next((p for p in pets_data if p['id'] == pet_id), None)
            
#             if pet_obj:
#                 pets.append({
#                     'id': pet_obj['id'],
#                     'name': pet_obj['name'],
#                     'image': filename
#                 })
#     return pets

def load_available_pets():
    pets_data = load_pets()
    pets = []
    folder = 'static/adoptable'

    for filename in os.listdir(folder):
        if filename.lower().endswith(('.png', '.jpg', '.jpeg', '.gif')):
            pet_id = filename.split('_')[0]  # assuming filename like '48549549_adoptable.jpg'
            pet_obj = next((p for p in pets_data if p['id'] == pet_id), None)
            if pet_obj and pet_obj.get('status') != 'Adopted':
                pets.append({
                    'id': pet_obj['id'],
                    'name': pet_obj['name'],
                    'image': filename  # just the filename
                })
    return pets




def load_adopted_pets():
    pets_data = load_pets()  # Load all pets info
    adopted_folder = 'static/adopted'
    adopted = []

    for filename in os.listdir(adopted_folder):
        if filename.lower().endswith(('.png', '.jpg', '.jpeg', '.gif')):
            pet_id = filename.split('_')[0]  # e.g., 48549549_adopted_resized.jpg -> 48549549
            pet_obj = next((p for p in pets_data if p['id'] == pet_id), None)

            if pet_obj:
                adopted.append({
                    'id': pet_obj['id'],
                    'name': pet_obj['name'],
                    'image': filename
                })
    return adopted


# def load_adopted_pets():
#     pets = []
#     folder = 'adopted'  # folder with adopted pet images
#     for filename in os.listdir(folder):
#         if filename.lower().endswith(('.png', '.jpg', '.jpeg', '.gif')):
#             pets.append({
#                 'name': os.path.splitext(filename)[0],
#                 'image': os.path.join(folder, filename)
#             })
#     return pets

def get_pet(pet_id):
    pets = load_pets()
    for pet in pets:
        if int(pet['id']) == int(pet_id):
            return pet
    return None



def save_request(request_data):
    fieldnames = ['request_id','user_id','pet_id','status','date_submitted']
    requests = load_requests()
    request_data['request_id'] = str(len(requests)+1)
    requests.append(request_data)
    with open('adoption_requests.csv', 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(requests)

def update_request_status(request_id, status):
    requests = load_requests()
    for r in requests:
        if r['request_id'] == str(request_id):
            r['status'] = status
            break
    with open('adoption_requests.csv', 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=requests[0].keys())
        writer.writeheader()
        writer.writerows(requests)

def update_pet_status(pet_id, status):
    pets = load_pets()
    for p in pets:
        if int(p['id']) == int(pet_id):
            p['status'] = status
            break
    with open('pets.csv', 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=pets[0].keys())
        writer.writeheader()
        writer.writerows(pets)

# ------------------ Routes ------------------

@app.route('/')
def home():
    return redirect(url_for('login'))

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        with open('users.json') as f:
            users = json.load(f)
        if username in users and users[username]['password'] == password:
            session['username'] = username
            session['role'] = users[username]['role']
            flash("Login successful!", "success")
            if users[username]['role'] == 'admin':
                return redirect(url_for('admin_requests'))
            else:
                return redirect(url_for('available_pets'))
        else:
            flash("Invalid credentials!", "error")
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash("Logged out!", "success")
    return redirect(url_for('login'))
from flask import render_template

@app.route('/available')
def available_pets():
    pets = load_available_pets()
    print("Loaded pets:", pets)  # Debug: check console
    return render_template('available.html', pets=pets)


from flask import Flask, render_template
import os

ADOPTED_FOLDER = 'static/adopted'
# ------------------ Adopted Pets Route ------------------
from flask import request

from flask import render_template, request, url_for
import csv, ast, os

# @app.route('/adopted')
# def adopted_pets():
#     query = request.args.get('q', '').strip().lower()
#     pets = load_pets()  # your function to load pets.csv

#     # Load adoption requests (user-adopted pets)
#     adoption_requests = []
#     try:
#         with open('adoption_request.csv', newline='', encoding='utf-8') as f:
#             reader = csv.DictReader(f)
#             adoption_requests = list(reader)
#     except FileNotFoundError:
#         pass

#     adopted = []

#     for pet in pets:
#         pet_id = str(pet.get('id', '')).strip()
#         pet_name = pet.get('name', '').strip()

#         # --- CASE 1: Adopted by user ---
#         req = next((r for r in adoption_requests if r.get('pet_id') == pet_id), None)
#         if req:
#             image_filename = f"{pet_id}_adopted_resized.jpg"
#             image_path = os.path.join('static', 'adopted', image_filename)
#             if os.path.exists(image_path):
#                 photo_url = url_for('static', filename=f'adopted/{image_filename}')
#             else:
#                 try:
#                     photo_data = pet.get('primary_photo_cropped', '{}')
#                     photo_dict = ast.literal_eval(photo_data)
#                     photo_url = photo_dict.get('medium', url_for('static', filename='default.png'))
#                 except:
#                     photo_url = url_for('static', filename='default.png')

#             adopted.append({
#                 'id': pet_id,
#                 'name': pet_name,
#                 'photo': photo_url,
#                 'adopted_by': req.get('name', 'You'),
#                 'email': req.get('email', ''),
#                 'phone': req.get('phone', ''),
#                 'address': f"{req.get('place', '')}, {req.get('district', '')}",
#                 'date': req.get('date', '')
#             })
#             continue

#         # --- CASE 2: Adopted by shelter ---
#         if pet.get('status', '').lower() == 'adopted':
#             try:
#                 contact = ast.literal_eval(pet.get('contact', '{}'))
#                 email = contact.get('email', '')
#                 phone = contact.get('phone', '')
#                 addr = contact.get('address', {})
#                 address = ", ".join(filter(None, [addr.get('address1', ''), addr.get('address2', ''), addr.get('city', ''), addr.get('state', '')]))
#             except:
#                 email = phone = address = ''

#             image_filename = f"{pet_id}_adopted_resized.jpg"
#             image_path = os.path.join('static', 'adopted', image_filename)
#             if os.path.exists(image_path):
#                 photo_url = url_for('static', filename=f'adopted/{image_filename}')
#             else:
#                 try:
#                     photo_data = pet.get('primary_photo_cropped', '{}')
#                     photo_dict = ast.literal_eval(photo_data)
#                     photo_url = photo_dict.get('medium', url_for('static', filename='default.png'))
#                 except:
#                     photo_url = url_for('static', filename='default.png')

#             adopted.append({
#                 'id': pet_id,
#                 'name': pet_name,
#                 'photo': photo_url,
#                 'adopted_by': 'Shelter Adoption',
#                 'email': email,
#                 'phone': phone,
#                 'address': address,
#                 'date': pet.get('published_at', '')
#             })

#     # Filter search
#     if query:
#         adopted = [p for p in adopted if query in p['name'].lower() or query in p['id'].lower()]

#     return render_template('adopted.html', pets=adopted, query=query)


@app.route('/adopted')
def adopted_pets():
    query = request.args.get('q', '').strip().lower()
    pets = load_pets()

    # ✅ Correct file name (same as in adopt route)
    adoption_requests = []
    try:
        with open('adoption_requests.csv', newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            adoption_requests = list(reader)
    except FileNotFoundError:
        pass

    adopted = []

    for pet in pets:
        pet_id = str(pet.get('id', '')).strip()
        pet_name = pet.get('name', '').strip()

        # --- CASE 1: Adopted by user ---
        req = next((r for r in adoption_requests if r.get('pet_id') == pet_id), None)
        if req:
            image_filename = f"{pet_id}_adopted_resized.jpg"
            image_path = os.path.join('static', 'adopted', image_filename)
            
            if os.path.exists(image_path):
                photo_url = url_for('static', filename=f'adopted/{image_filename}')
            else:
                # fallback if image not copied properly
                alt_image = os.path.join('static', 'adoptable', f"{pet_id}_resized.jpg")
                if os.path.exists(alt_image):
                    photo_url = url_for('static', filename=f'adoptable/{pet_id}_resized.jpg')
                else:
                    photo_url = url_for('static', filename='default.png')

            adopted.append({
                'id': pet_id,
                'name': pet_name,
                'photo': photo_url,
                'adopted_by': req.get('name', 'You'),
                'email': req.get('email', ''),
                'phone': req.get('phone', '9109472631'),  # ✅ fixed phone display
                'address': req.get('address', ''),
                'date': req.get('date_time', '')
            })
            continue

        # --- CASE 2: Adopted by shelter ---
        if pet.get('status', '').lower() == 'adopted':
            try:
                contact = ast.literal_eval(pet.get('contact', '{}'))
                email = contact.get('email', '')
                phone = contact.get('phone', '9109472631')  # ✅ add fallback number
                addr = contact.get('address', {})
                address = ", ".join(filter(None, [
                    addr.get('address1', ''),
                    addr.get('address2', ''),
                    addr.get('city', ''),
                    addr.get('state', '')
                ]))
            except:
                email = ''
                phone = '9109472631'
                address = ''

            image_filename = f"{pet_id}_adopted_resized.jpg"
            image_path = os.path.join('static', 'adopted', image_filename)
            
            if os.path.exists(image_path):
                photo_url = url_for('static', filename=f'adopted/{image_filename}')
            else:
                photo_url = url_for('static', filename='default.png')

            adopted.append({
                'id': pet_id,
                'name': pet_name,
                'photo': photo_url,
                'adopted_by': 'Shelter Adoption',
                'email': email,
                'phone': phone,
                'address': address,
                'date': pet.get('published_at', '')
            })

    # 🔍 Search filter
    if query:
        adopted = [p for p in adopted if query in p['name'].lower() or query in p['id'].lower()]

    return render_template('adopted.html', pets=adopted, query=query)


import os
import csv
from flask import flash, redirect, url_for, request, render_template



def load_requests():
    requests = []
    filename = 'adoption_requests.csv'   # <-- update this to your real file
    if os.path.exists(filename):
        with open(filename, newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                requests.append(row)
    return requests
from datetime import datetime

@app.route('/pet/<pet_id>')
def pet_details(pet_id):
    pets = load_pets()  # Load pets from pets.csv
    pet = next((p for p in pets if str(p.get('id')) == str(pet_id)), None)

    if not pet:
        flash("Pet not found!", "error")
        return redirect(url_for('available_pets'))

    # Parse nested fields safely
    def safe_eval(value):
        try:
            return ast.literal_eval(value) if isinstance(value, str) else value
        except:
            return {}

    pet_details = {
        'id': pet.get('id', ''),
        'name': pet.get('name', ''),
        'age': pet.get('age', ''),
        'species': pet.get('species', ''),
        'gender': pet.get('gender', ''),
        'size': pet.get('size', ''),
        'colors': safe_eval(pet.get('colors', '{}')),
        'breeds': safe_eval(pet.get('breeds', '{}')),
        'attributes': safe_eval(pet.get('attributes', '{}')),
        'environment': safe_eval(pet.get('environment', '{}')),
        'contact': safe_eval(pet.get('contact', '{}')),
        'tags': safe_eval(pet.get('tags', '[]')),
        'photos': safe_eval(pet.get('photos', '[]')),
        'primary_photo_cropped': safe_eval(pet.get('primary_photo_cropped', '{}')),
        'videos': safe_eval(pet.get('videos', '[]')),
        'coat': pet.get('coat', ''),
        'distance': pet.get('distance', ''),
        'organization_id': pet.get('organization_id', ''),
        'organization_animal_id': pet.get('organization_animal_id', ''),
        'status': pet.get('status', ''),
        'status_changed_at': pet.get('status_changed_at', ''),
        'published_at': pet.get('published_at', ''),
        'url': pet.get('url', ''),
        'description': pet.get('description', 'No description available.'),
        'type': pet.get('type', ''),
        'adopted_by': pet.get('adopted_by', ''),
        'adoption_email': pet.get('adoption_email', ''),
        'adoption_phone': pet.get('adoption_phone', ''),
        'adoption_address': pet.get('adoption_address', ''),
        'adopted_date': pet.get('adopted_date', ''),
        '_links': safe_eval(pet.get('_links', '{}'))
    }

    return render_template('pet_details.html', pet=pet_details)

# @app.route('/adopt/<pet_id>', methods=['GET','POST'])
# def adopt_pet(pet_id):
#     pets = load_pets()
#     pet = next((p for p in pets if p['id'] == pet_id), None)
    
#     if not pet:
#         flash("Pet not found!", "error")
#         return redirect(url_for('available_pets'))

#     if request.method == 'POST':
#         name = request.form['name']
#         email = request.form['email']
#         phone = request.form['phone']
#         address = request.form['address']

#         file_path = 'adoption_requests.csv'
#         fieldnames = ['request_id','pet_id','pet_name','pet_image','name','email','phone','address','status','date_time']

#         # Load existing requests
#         requests = []
#         if os.path.exists(file_path):
#             with open(file_path, 'r', newline='', encoding='utf-8') as f:
#                 reader = csv.DictReader(f)
#                 requests = list(reader)

#         request_id = len(requests) + 1
#         now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

#         new_request = {
#             'request_id': str(request_id),
#             'pet_id': pet_id,
#             'pet_name': pet['name'],
#             'pet_image': pet.get('primary_photo_cropped', {}).get('small', ''),  # optional
#             'name': name,
#             'email': email,
#             'phone': phone,
#             'address': address,
#             'status': 'Pending',
#             'date_time': now
#         }

#         requests.append(new_request)

#         with open(file_path, 'w', newline='', encoding='utf-8') as f:
#             writer = csv.DictWriter(f, fieldnames=fieldnames)
#             writer.writeheader()
#             writer.writerows(requests)

#         flash('Your adoption request has been submitted successfully!', 'success')
#         return redirect(url_for('available_pets'))

#     return render_template('adopt_form.html', pet=pet)
from flask import request, redirect, url_for, flash, render_template
from datetime import datetime
import os
import csv

@app.route('/adopt/<pet_id>', methods=['GET', 'POST'])
def adopt_pet(pet_id):
    pets = load_pets()
    pet = next((p for p in pets if p['id'] == pet_id), None)
    
    if not pet:
        flash("Pet not found!", "error")
        return redirect(url_for('available_pets'))

    if request.method == 'POST':
        # Get form data
        name = request.form['name']
        email = request.form['email']
        phone = request.form['phone']
        address = request.form['address']

        file_path = 'adoption_requests.csv'
        fieldnames = ['request_id','pet_id','pet_name','pet_image','name','email','phone','address','status','date_time']

        # Load existing requests
        requests = []
        if os.path.exists(file_path):
            with open(file_path, 'r', newline='', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                requests = list(reader)

        # Generate request ID and timestamp
        request_id = len(requests) + 1
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # Safely get pet image
        pet_image = ''
        if isinstance(pet.get('primary_photo_cropped'), list) and len(pet['primary_photo_cropped']) > 0:
            pet_image = pet['primary_photo_cropped'][0].get('small', '')

        # Create new request
        new_request = {
            'request_id': str(request_id),
            'pet_id': pet_id,
            'pet_name': pet['name'],
            'pet_image': pet_image,
            'name': name,
            'email': email,
            'phone': phone,
            'address': address,
            'status': 'Pending',
            'date_time': now
        }

        requests.append(new_request)

        # Save requests back to CSV
        with open(file_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(requests)

        flash('Your adoption request has been submitted successfully!', 'success')
        return redirect(url_for('available_pets'))

    return render_template('adopt_form.html', pet=pet)


# ------------------ Admin Routes ------------------

# @app.route('/admin/requests')
# def admin_requests():
#     if 'role' not in session or session['role'] != 'admin':
#         flash("Unauthorized access!", "error")
#         return redirect(url_for('login'))
#     requests = load_requests()
#     pets = load_pets()
#     return render_template('admin_requests.html', requests=requests, pets=pets)
@app.route('/admin/requests')
def admin_requests():
    if 'role' not in session or session['role'] != 'admin':
        flash("Unauthorized access!", "error")
        return redirect(url_for('login'))

    file_path = 'adoption_requests.csv'
    requests = []
    if os.path.exists(file_path):
        with open(file_path, 'r', newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            requests = list(reader)

    pending_requests = [r for r in requests if r['status'] == 'Pending']

    return render_template('admin_requests.html', requests=pending_requests)



@app.route('/admin/request/<pet_id>/<action>')
def update_request(pet_id, action):
    import csv
    updated_rows = []

    with open('requests.csv', 'r') as file:
        reader = csv.DictReader(file)
        for row in reader:
            if row['pet_id'] == pet_id:
                row['status'] = action
            updated_rows.append(row)

    # Write back
    with open('requests.csv', 'w', newline='') as file:
        writer = csv.DictWriter(file, fieldnames=updated_rows[0].keys())
        writer.writeheader()
        writer.writerows(updated_rows)

    flash(f'Request {action} successfully.', 'success')
    return redirect(url_for('admin_requests'))

@app.route('/adoption_requests')
def adoption_requests():
    requests = []
    file_path = 'adoption_requests.csv'

    if os.path.exists(file_path):
        with open(file_path, 'r') as file:
            reader = csv.DictReader(file)
            requests = list(reader)

    if not requests:
        flash("No adoption requests yet.", "info")

    return render_template('adoption_requests.html', requests=requests)
@app.route('/admin/requests/<int:req_id>/approve')
def approve_request(req_id):
    requests = []
    pet_id_to_adopt = None
    adopter_info = {}
    
    # Load adoption requests
    with open('adoption_requests.csv', 'r', newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row['request_id'] == str(req_id):
                row['status'] = 'Approved'
                pet_id_to_adopt = row['pet_id']
                adopter_info = {
                    'adopted_by': row['name'],
                    'adoption_email': row['email'],
                    'adoption_phone': row['phone'],
                    'adoption_address': row['address'],
                    'adopted_date': row.get('date_submitted', '')
                }
            requests.append(row)
    
    # Save updated requests
    fieldnames_req = requests[0].keys()
    with open('adoption_requests.csv', 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames_req)
        writer.writeheader()
        writer.writerows(requests)
    
    # Update pet info in pets.csv
    if pet_id_to_adopt:
        # Load pet data
     pets = []
    with open('pets.csv', 'r', newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for pet in reader:
           if pet['id'] == pet_id_to_adopt:
            pet['status'] = 'Adopted'
            pet.update(adopter_info)  # adds new keys like adopted_by, adoption_email...
           pets.append(pet)

# Dynamically include all keys from all pets
    all_fieldnames = set()
    for pet in pets:
        all_fieldnames.update(pet.keys())
    all_fieldnames = list(all_fieldnames)

# Save back
    with open('pets.csv', 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=all_fieldnames)
        writer.writeheader()
        writer.writerows(pets)

    
    flash("Pet adopted successfully!", "success")
    return redirect(url_for('admin_requests'))


# @app.route('/admin/requests/<int:req_id>/approve')
# def approve_request(req_id):
#     import csv
#     from shutil import copyfile

#     requests_file = 'adoption_requests.csv'
#     pets_file = 'pets.csv'
#     adopted_folder = 'static/adopted'

#     # --- Load requests ---
#     requests = []
#     pet_id_to_adopt = None
#     pet_image_filename = None
#     with open(requests_file, 'r', newline='', encoding='utf-8') as f:
#         reader = csv.DictReader(f)
#         for row in reader:
#             if row['request_id'] == str(req_id):
#                 row['status'] = 'Approved'
#                 pet_id_to_adopt = row['pet_id']
#                 pet_image_filename = row.get('pet_image', '')
#             requests.append(row)

#     # --- Save updated requests ---
#     fieldnames_req = ['request_id','pet_id','pet_name','pet_image','name','email','phone','address','status','date_time']
#     with open(requests_file, 'w', newline='', encoding='utf-8') as f:
#         writer = csv.DictWriter(f, fieldnames=fieldnames_req)
#         writer.writeheader()
#         writer.writerows(requests)

#     # --- Update pet status ---
#     if pet_id_to_adopt:
#         pets = []
#         pet_to_move = None
#         with open(pets_file, 'r', newline='', encoding='utf-8') as f:
#             reader = csv.DictReader(f)
#             for pet in reader:
#                 if pet['id'] == pet_id_to_adopt:
#                     pet['status'] = 'Adopted'
#                     pet_to_move = pet
#                 pets.append(pet)

#         # Save updated pets
#         fieldnames_pet = list(pets[0].keys())
#         with open(pets_file, 'w', newline='', encoding='utf-8') as f:
#             writer = csv.DictWriter(f, fieldnames=fieldnames_pet)
#             writer.writeheader()
#             writer.writerows(pets)

#         # --- Move image to adopted folder ---
#         if pet_to_move and pet_image_filename:
#             src_path = os.path.join('static/adoptable', os.path.basename(pet_image_filename))
#             dst_path = os.path.join(adopted_folder, os.path.basename(pet_image_filename))
#             if os.path.exists(src_path):
#                 copyfile(src_path, dst_path)
#                 os.remove(src_path)  # remove from available folder

#     flash("Pet approved and moved to adopted!", "success")
#     return redirect(url_for('admin_requests'))


@app.route('/admin/requests/<int:req_id>/reject')
def reject_request(req_id):
    requests = load_requests()
    for row in requests:
        if row['request_id'] == str(req_id):
            row['status'] = 'Rejected'

    fieldnames = list(requests[0].keys()) if requests else []
    with open('adoption_requests.csv', 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(requests)

    flash("Request rejected!", "error")
    return redirect(url_for('admin_requests'))

if __name__ == '__main__':
    app.run(debug=True)
