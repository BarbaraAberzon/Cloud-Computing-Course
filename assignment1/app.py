from flask import Flask, jsonify, request, send_file
import requests
import os
import re
from datetime import datetime
from urllib.parse import urlparse
app = Flask(__name__)


# Dictionary of pet types.
# Key:   pet-type id (string)
# Value: pet-type object (dict with:
#         id, type, family, genus, attributes, lifespan, pets)
pet_types = {}

# Dictionary of pets, grouped by pet-type id.
# Key:   pet-type id (string)
# Value: another dict:
#        key:   pet name (string)
#        value: pet object (dict with: name, birthdate, picture)
pets_by_type = {}

# Simple counter to generate new pet-type IDs.
# convert to string when we create a new pet-type.
next_pet_type_id = 1


# API configuration
NINJA_API_KEY = os.getenv("NINJA_API_KEY", "UjA4kHG33oEofOpk4au2sg==Hm3gGGdRuu6njeG5")  # Use env var or fallback
NINJA_API_URL = "https://api.api-ninjas.com/v1/animals"

# Image storage directory
IMAGE_DIR = "images"
if not os.path.exists(IMAGE_DIR):
    os.makedirs(IMAGE_DIR)

# Basic route to test that the server is running
@app.route("/", methods=["GET"])
def home():
    return jsonify({"message": "Pet Store API is running"}), 200

@app.route("/pet-types", methods=["GET"])
def get_pet_types():
    all_pet_types = list(pet_types.values())
    
    # Handle query parameters
    query_params = request.args
    filtered_types = all_pet_types
    
    for key, value in query_params.items():
        if key == "hasAttribute":
            filtered_types = [pt for pt in filtered_types 
                            if any(attr.lower() == value.lower() for attr in pt["attributes"])]
        elif key in ["id", "type", "family", "genus", "lifespan"]:
            filtered_types = [pt for pt in filtered_types 
                            if str(pt[key]).lower() == value.lower()]
    
    return jsonify(filtered_types), 200

def fetch_animal_info(animal_name):
    """Fetch animal information from Ninja API"""
    try:
        headers = {
            'X-Api-Key': NINJA_API_KEY
        }
        response = requests.get(f"{NINJA_API_URL}?name={animal_name}", headers=headers)
        
        if response.status_code == 200:
            animals = response.json()
            # Find exact match (case insensitive)
            for animal in animals:
                if animal.get('name', '').lower() == animal_name.lower():
                    return animal
            return None
        else:
            return response.status_code
    except:
        return 500

def parse_lifespan(lifespan_str):
    """Parse lifespan string to get the minimum number"""
    if not lifespan_str:
        return None
    
    # Extract all numbers from the string
    numbers = re.findall(r'\d+', lifespan_str)
    if numbers:
        return int(numbers[0])  # Return the first (lowest) number
    return None

def parse_attributes(animal_data):
    """Parse temperament or group_behavior into attributes array"""
    # Prefer temperament over group_behavior
    text = animal_data.get('characteristics', {}).get('temperament')
    if not text:
        text = animal_data.get('characteristics', {}).get('group_behavior')
    
    if not text:
        return []
    
    # Split into words and remove punctuation
    words = re.findall(r'\w+', text)
    return words

@app.route("/pet-types", methods=["POST"])
def post_pet_types():
    # Check that the request is JSON
    if not request.is_json:
        return jsonify({"error": "Expected application/json media type"}), 415

    # Try to read the JSON body
    data = request.get_json(silent=True)
    if data is None:
        return jsonify({"error": "Malformed data"}), 400

    # Validate that "type" exists and is a string
    if "type" not in data or not isinstance(data["type"], str):
        return jsonify({"error": "Malformed data"}), 400

    animal_type = data["type"].strip()
    #empty string
    if animal_type == "":
        return jsonify({"error": "Malformed data"}), 400

    
    # Check if this pet type already exists
    for existing_type in pet_types.values():
        if existing_type["type"].lower() == animal_type.lower():
            return jsonify({"error": "Malformed data"}), 400

    # Fetch animal info from Ninja API
    result = fetch_animal_info(animal_type)

    # Case 1: API error 
    if isinstance(result, int) and result != 200:
        return jsonify({"server error": f"API response code {result}"}), 500

    # Case 2: type not found in Ninja 
    if result is None:
        return jsonify({"error": "Malformed data"}), 400

    # Case 3: success
    animal_info = result

    # Create a new id
    global next_pet_type_id
    new_id = str(next_pet_type_id)
    next_pet_type_id += 1

    # Extract information from Ninja API response
    taxonomy = animal_info.get('taxonomy', {})
    characteristics = animal_info.get('characteristics', {})
    
    family = taxonomy.get('family', '')
    genus = taxonomy.get('genus', '')
    attributes = parse_attributes(animal_info)
    lifespan = parse_lifespan(characteristics.get('lifespan'))

    # Build the pet-type object
    pet_type_obj = {
        "id": new_id,
        "type": animal_type,
        "family": family,
        "genus": genus,
        "attributes": attributes,
        "lifespan": lifespan,
        "pets": []
    }

    # Save it in the pet_types dictionary
    pet_types[new_id] = pet_type_obj

    # Also initialize empty dict for pets of this type
    pets_by_type[new_id] = {}

    # Return the created object with status 201
    return jsonify(pet_type_obj), 201

@app.route("/pet-types/<pet_type_id>", methods=["GET"])
def get_pet_type(pet_type_id):
    if pet_type_id not in pet_types:
        return jsonify({"error": "Not found"}), 404
    
    return jsonify(pet_types[pet_type_id]), 200

@app.route("/pet-types/<pet_type_id>", methods=["DELETE"])
def delete_pet_type(pet_type_id):
    if pet_type_id not in pet_types:
        return jsonify({"error": "Not found"}), 404
    
    # Check if pet-type has pets
    if pet_types[pet_type_id]["pets"]:
        return jsonify({"error": "Malformed data"}), 400
    
    # Delete the pet-type
    del pet_types[pet_type_id]
    if pet_type_id in pets_by_type:
        del pets_by_type[pet_type_id]
    
    return "", 204

def download_image(url, filename):
    """Download image from URL and save to local file"""
    try:
        response = requests.get(url)
        if response.status_code == 200:
            filepath = os.path.join(IMAGE_DIR, filename)
            with open(filepath, 'wb') as f:
                f.write(response.content)
            return True
        return False
    except:
        return False

def parse_date_range(date_str):
    """Parse date string and return datetime object"""
    if not date_str:
        return None

    date_str = date_str.strip()   

    try:
        return datetime.strptime(date_str, "%d-%m-%Y")
    except ValueError:
        return None


@app.route("/pet-types/<pet_type_id>/pets", methods=["GET"])
def get_pets(pet_type_id):
    if pet_type_id not in pet_types:
        return jsonify({"error": "Not found"}), 404
    
    pets = list(pets_by_type.get(pet_type_id, {}).values())
    
    # Handle query parameters for date filtering
    birth_date_gt = request.args.get('birthdateGT')
    birth_date_lt = request.args.get('birthdateLT')
    
    if birth_date_gt or birth_date_lt:
        filtered_pets = []
        for pet in pets:
            if pet['birthdate'] == 'NA':
                continue
            
            pet_date = parse_date_range(pet['birthdate'])
            if not pet_date:
                continue
            
            include_pet = True
            
            if birth_date_gt:
                gt_date = parse_date_range(birth_date_gt)
                if gt_date and pet_date <= gt_date:
                    include_pet = False
            
            if birth_date_lt:
                lt_date = parse_date_range(birth_date_lt)
                if lt_date and pet_date >= lt_date:
                    include_pet = False
            
            if include_pet:
                filtered_pets.append(pet)
        
        pets = filtered_pets
    
    return jsonify(pets), 200

@app.route("/pet-types/<pet_type_id>/pets", methods=["POST"])
def post_pet(pet_type_id):
    if pet_type_id not in pet_types:
        return jsonify({"error": "Not found"}), 404
    
    if not request.is_json:
        return jsonify({"error": "Expected application/json media type"}), 415

    data = request.get_json(silent=True)
    if data is None:
        return jsonify({"error": "Malformed data"}), 400

    # Validate required name field
    if "name" not in data or not isinstance(data["name"], str):
        return jsonify({"error": "Malformed data"}), 400

    pet_name = data["name"].strip()
    if pet_name == "":
        return jsonify({"error": "Malformed data"}), 400

    # Check if pet with this name already exists for this type
    if pet_name in pets_by_type.get(pet_type_id, {}):
        return jsonify({"error": "Malformed data"}), 400

    # Handle optional fields
    birthdate = "NA"
    if "birthdate" in data:
        if not isinstance(data["birthdate"], str):
            return jsonify({"error": "Malformed data"}), 400
        birth_str = data["birthdate"].strip()
        if parse_date_range(birth_str) is None:
            return jsonify({"error": "Malformed data"}), 400
        birthdate = birth_str

    picture_url = data.get('picture-url')
    picture_filename = 'NA'
    
    # Download image if URL provided
    if picture_url and picture_url.strip():
        # Generate unique filename
        parsed_url = urlparse(picture_url)
        ext = os.path.splitext(parsed_url.path)[1] or '.jpg'
        picture_filename = f"{pet_name}-{pet_types[pet_type_id]['type'].replace(' ', '')}{ext}"
        
        if download_image(picture_url, picture_filename):
            pass  # Successfully downloaded
        else:
            picture_filename = 'NA'

    # Create pet object
    pet_obj = {
        "name": pet_name,
        "birthdate": birthdate,
        "picture": picture_filename
    }

    # Add to pets_by_type
    if pet_type_id not in pets_by_type:
        pets_by_type[pet_type_id] = {}
    pets_by_type[pet_type_id][pet_name] = pet_obj

    # Update pet-type's pets list
    pet_types[pet_type_id]["pets"].append(pet_name)

    return jsonify(pet_obj), 201

@app.route("/pet-types/<pet_type_id>/pets/<pet_name>", methods=["GET"])
def get_pet(pet_type_id, pet_name):
    if pet_type_id not in pet_types:
        return jsonify({"error": "Not found"}), 404
    
    if pet_name not in pets_by_type.get(pet_type_id, {}):
        return jsonify({"error": "Not found"}), 404
    
    pet = pets_by_type[pet_type_id][pet_name]
    return jsonify(pet), 200

@app.route("/pet-types/<pet_type_id>/pets/<pet_name>", methods=["DELETE"])
def delete_pet(pet_type_id, pet_name):
    if pet_type_id not in pet_types:
        return jsonify({"error": "Not found"}), 404
    
    if pet_name not in pets_by_type.get(pet_type_id, {}):
        return jsonify({"error": "Not found"}), 404
    
    pet = pets_by_type[pet_type_id][pet_name]
    
    # Delete associated image file if it exists
    if pet["picture"] != "NA":
        image_path = os.path.join(IMAGE_DIR, pet["picture"])
        if os.path.exists(image_path):
            os.remove(image_path)
    
    # Remove from pets_by_type
    del pets_by_type[pet_type_id][pet_name]
    
    # Remove from pet-type's pets list
    if pet_name in pet_types[pet_type_id]["pets"]:
        pet_types[pet_type_id]["pets"].remove(pet_name)
    
    return "", 204

@app.route("/pet-types/<pet_type_id>/pets/<pet_name>", methods=["PUT"])
def put_pet(pet_type_id, pet_name):
    if pet_type_id not in pet_types:
        return jsonify({"error": "Not found"}), 404
    
    if pet_name not in pets_by_type.get(pet_type_id, {}):
        return jsonify({"error": "Not found"}), 404
    
    if not request.is_json:
        return jsonify({"error": "Expected application/json media type"}), 415

    data = request.get_json(silent=True)
    if data is None:
        return jsonify({"error": "Malformed data"}), 400

    # Validate required name field
    if "name" not in data or not isinstance(data["name"], str):
        return jsonify({"error": "Malformed data"}), 400

    new_name = data["name"].strip()
    
    # If name is changing, check it doesn't conflict
    if new_name != pet_name and new_name in pets_by_type.get(pet_type_id, {}):
        return jsonify({"error": "Malformed data"}), 400

    current_pet = pets_by_type[pet_type_id][pet_name]
    
    # Handle optional fields
    birthdate = data.get('birthdate', current_pet['birthdate'])
    picture_url = data.get('picture-url')
    picture_filename = current_pet['picture']
    
    # Handle image update
    if picture_url and picture_url.strip():
        # Check if it's the same URL (don't re-download)
        # For simplicity, we'll always download if URL is provided
        parsed_url = urlparse(picture_url)
        ext = os.path.splitext(parsed_url.path)[1] or '.jpg'
        new_picture_filename = f"{new_name}-{pet_types[pet_type_id]['type'].replace(' ', '')}{ext}"
        
        if download_image(picture_url, new_picture_filename):
            # Delete old image if it exists and is different
            if picture_filename != "NA" and picture_filename != new_picture_filename:
                old_path = os.path.join(IMAGE_DIR, picture_filename)
                if os.path.exists(old_path):
                    os.remove(old_path)
            picture_filename = new_picture_filename

    # Create updated pet object
    updated_pet = {
        "name": new_name,
        "birthdate": birthdate,
        "picture": picture_filename
    }

    # If name changed, update the dictionary key
    if new_name != pet_name:
        del pets_by_type[pet_type_id][pet_name]
        pets_by_type[pet_type_id][new_name] = updated_pet
        
        # Update pet-type's pets list
        pets_list = pet_types[pet_type_id]["pets"]
        if pet_name in pets_list:
            pets_list[pets_list.index(pet_name)] = new_name
    else:
        pets_by_type[pet_type_id][pet_name] = updated_pet

    return jsonify(updated_pet), 200

@app.route("/pictures/<filename>", methods=["GET"])
def get_picture(filename):
    file_path = os.path.join(IMAGE_DIR, filename)
    
    if not os.path.exists(file_path):
        return jsonify({"error": "Not found"}), 404
    
    # Determine MIME type based on file extension
    _, ext = os.path.splitext(filename)
    if ext.lower() in ['.jpg', '.jpeg']:
        mimetype = 'image/jpeg'
    elif ext.lower() == '.png':
        mimetype = 'image/png'
    else:
        mimetype = 'application/octet-stream'
    
    return send_file(file_path, mimetype=mimetype)

# Entry point for running the Flask server
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001)