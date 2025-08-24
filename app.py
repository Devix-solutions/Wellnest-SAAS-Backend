# Approach 1: Simple redirect-based authentication (No sessions)
from flask import Flask, request, jsonify, render_template, redirect, url_for
from dotenv import load_dotenv
import pymongo
import os

load_dotenv()
from pymongo import MongoClient

client = MongoClient("mongodb+srv://vyan80901:vyan123S@projects.uiozr0k.mongodb.net/?retryWrites=true&w=majority&appName=Projects")
try:
    client.admin.command('ping')
    print("Successfully connected to MongoDB!")
except Exception as e:
    print(f"Connection failed: {e}")

db = client["saas"]
collection = db['information']

app = Flask(__name__)
# No secret key needed!

@app.route('/')
def hello_world():
    return render_template('index.html')

@app.route('/signup', methods=['POST'])
def submit_signup():
    if request.method == 'POST':
        if request.is_json:
            form_data = request.get_json()
        else:
            form_data = request.form.to_dict()

        # Check if user already exists
        existing_user = collection.find_one({'email': form_data.get('email')})
        if existing_user:
            return jsonify({"status": "fail", "message": "User already exists"}), 400

        # Insert new user
        collection.insert_one(form_data)
        
        # Return success with redirect instruction
        return jsonify({
            "status": "success", 
            "message": "Account created successfully",
            "user_name": form_data.get('fullname', ''),
            "user_email": form_data.get('email', ''),
            "redirect": "/dashboard"
        }), 200
    else:
        return jsonify({"error": "Method not allowed"}), 405

@app.route('/login', methods=['POST', 'GET'])
def login():
    if request.method == 'POST':
        if request.is_json:
            data = request.get_json()
        else:
            data = request.form.to_dict()
        
        email = data.get('email')
        password = data.get('password')
        
        user = collection.find_one({'email': email, 'password': password})
        if user:
            name = user.get('fullname', user.get('name', ''))
            initial = name[0].upper() if name else ''
            
            if request.is_json:
                return jsonify({
                    "status": "success", 
                    "message": "Login successful",
                    "user_name": name,
                    "user_email": email,
                    "initial": initial,
                    "redirect": "/dashboard"
                }), 200
            else:
                # Direct render for form submission
                return render_template('Dashboard.html', 
                                     initial=initial, 
                                     user_name=name,
                                     user_email=email)
        else:
            if request.is_json:
                return jsonify({"status": "fail", "message": "Invalid credentials"}), 401
            else:
                return render_template('login.html', error="Invalid credentials")
    else:
        return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    # Since we don't have sessions, we'll render a basic dashboard
    # In a real app, you'd pass user data via URL params or use a different auth method
    return render_template('Dashboard.html')

@app.route('/data', methods=['GET'])
def get_data():
    try:
        data = list(collection.find({}, {'_id': False}))
        return jsonify(data), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(port=8500, host='0.0.0.0', debug=True)