from flask import Flask, render_template, jsonify, request
import re
import database

app = Flask(__name__)

# Home page
@app.route('/')
def home():
    return render_template('index.html')

# Get list of all contacts
@app.route('/api/contacts', methods=['GET'])
def get_contacts():
    contacts = database.get_contact_list()
    return jsonify({'contacts': contacts})

# Get info of a given contact
@app.route('/api/contacts/<int:contact_id>', methods=['GET'])
def get_contact(contact_id):
    contact = database.get_contact_info(contact_id)
    if not contact: #db function couldnt find contact id
        return jsonify({'error': 'Contact not found'}), 404
    return jsonify(contact)

# Create a new contact
@app.route('/api/contacts', methods=['POST'])
def add_new_contact():
    data = request.get_json()
    if not data: #no request body
        return jsonify({'error': 'No request body'}), 400
    first_name = data.get('first_name')
    last_name = data.get('last_name')
    #name validation
    if not first_name or not first_name.strip(): #no first name given or is empty/whitespace
        return jsonify({'error': 'First name required'}), 400
    if not last_name or not last_name.strip(): #no last name given or is empty/whitespace   
        return jsonify({'error': 'Last name required'}), 400
    first_name = first_name.strip()
    last_name = last_name.strip()
    contact_id = database.add_contact(first_name, last_name)
    return jsonify({'contact_id': contact_id})

# Delete a given contact
@app.route('/api/contacts/<int:contact_id>', methods=['DELETE'])
def delete_contact(contact_id):
    if not database.contact_exists(contact_id):
        return jsonify({'error': 'Contact not found'}), 400
    database.delete_contact(contact_id)
    return jsonify({'status': 'success'})

# Update name info of a given contact 
@app.route('/api/contacts/<int:contact_id>', methods=['PUT'])
def update_contact(contact_id):
    data = request.get_json()
    if not data: #no request body
        return jsonify({'error': 'No request body'}), 400
    #contact validation
    if not database.contact_exists(contact_id):
        return jsonify({'error': 'Contact not found'}), 400
    #name validation
    first_name = data.get('first_name')
    last_name = data.get('last_name')
    if not first_name or not first_name.strip(): #no first name given or is empty/whitespace
        return jsonify({'error': 'First name required'}), 400
    if not last_name or not last_name.strip(): #no last name given or is empty/whitespace   
        return jsonify({'error': 'Last name required'}), 400
    
    first_name = first_name.strip()
    last_name = last_name.strip()
    database.update_contact(contact_id, first_name, last_name)
    return jsonify({'status': 'success'})

# Add email for a given contact
@app.route('/api/contacts/<int:contact_id>/emails', methods=['POST'])
def add_email(contact_id):
    data = request.get_json()
    if not data: #no request body
        return jsonify({'error': 'No request body'}), 400
    #contact validation
    if not database.contact_exists(contact_id):
        return jsonify({'error': 'Contact not found'}), 400
    #email validation
    email_address = data.get('email_address')
    if not email_address or not email_address.strip(): #no email given or is empty/whitespace
        return jsonify({'error': 'Email address required'}), 400
    email_address = email_address.strip()
    #email regex validation
    email_regex = r'^[^\s@]+@[^\s@]+\.[^\s@]+$'
    if not re.match(email_regex, email_address): #doesnt fit format
        return jsonify({'error': 'Invalid email format'}), 400
    email_id = database.add_email(contact_id, email_address)
    return jsonify({'email_id': email_id})

# Delete a given email 
@app.route('/api/emails/<int:email_id>', methods=['DELETE'])
def delete_email(email_id):
    if not database.email_exists(email_id):
        return jsonify({'error': 'Email not found'}), 400
    database.delete_email(email_id)
    return jsonify({'status': 'success'})

if __name__ == '__main__':
    database.create_tables()
    app.run(debug=True)