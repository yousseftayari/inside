from flask import Flask, jsonify, request, g
from flask_cors import CORS
import sqlite3
import os

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

DATABASE = './instance/database.db'

# Ensure instance folder exists
os.makedirs(os.path.dirname(DATABASE), exist_ok=True)

# ---------------- Database helpers ----------------
def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row
    return db

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

def init_db():
    with sqlite3.connect(DATABASE) as conn:
        cursor = conn.cursor()

        # Check if users table exists
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users'")
        if not cursor.fetchone():
            # Create the users table from scratch
            cursor.execute("""
                CREATE TABLE users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    email TEXT NOT NULL,
                    password TEXT NOT NULL
                )
            """)
        else:
            # Add missing columns if they don't exist
            cursor.execute("PRAGMA table_info(users)")
            columns = [col[1] for col in cursor.fetchall()]
            if "email" not in columns:
                cursor.execute("ALTER TABLE users ADD COLUMN email TEXT")
            if "password" not in columns:
                cursor.execute("ALTER TABLE users ADD COLUMN password TEXT")

        # Create other tables if they don't exist
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS documents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                numero_dossier TEXT,
                numero_carton TEXT,
                modele TEXT
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS states (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                document_id INTEGER,
                name TEXT,
                quantity INTEGER,
                FOREIGN KEY(document_id) REFERENCES documents(id) ON DELETE CASCADE
            )
        """)
        conn.commit()



# Initialize DB
init_db()
# ---------------- Users ----------------
@app.route('/api/users', methods=['GET'])
def get_users():
    db = get_db()
    cursor = db.cursor()
    cursor.execute("SELECT id, username, email FROM users")
    users = [dict(row) for row in cursor.fetchall()]
    return jsonify(users), 200

@app.route('/api/users/<int:user_id>', methods=['GET'])
def get_user_by_id(user_id):
    db = get_db()
    cursor = db.cursor()
    cursor.execute("SELECT id, username, email FROM users WHERE id = ?", (user_id,))
    user = cursor.fetchone()
    if not user:
        return jsonify({"error": "User not found"}), 404
    return jsonify(dict(user)), 200

# ---------------- Authentication ----------------
@app.route('/api/auth/register', methods=['POST'])
def register():
    data = request.get_json()
    username = data.get('username')
    email = data.get('email')
    password = data.get('password')

    if not username or not email or not password:
        return jsonify({"error": "Username, email and password are required"}), 400

    db = get_db()
    cursor = db.cursor()
    # Check duplicates
    cursor.execute("SELECT * FROM users WHERE username = ? OR email = ?", (username, email))
    if cursor.fetchone():
        return jsonify({"error": "Username or email already exists"}), 409

    cursor.execute(
        "INSERT INTO users (username, email, password) VALUES (?, ?, ?)",
        (username, email, password)
    )
    db.commit()
    return jsonify({"message": "User registered successfully", "user": {"username": username, "email": email}}), 201

@app.route('/api/auth/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    if not username or not password:
        return jsonify({"error": "Username and password are required"}), 400

    db = get_db()
    cursor = db.cursor()
    cursor.execute("SELECT * FROM users WHERE username = ? AND password = ?", (username, password))
    user = cursor.fetchone()

    if user:
        return jsonify({"token": f"fake_token_{username}_{user['id']}", "username": username}), 200
    else:
        return jsonify({"error": "Invalid username or password"}), 401

# ---------------- Documents ----------------
@app.route('/api/documents', methods=['POST'])
def add_document():
    data = request.get_json()
    numero_dossier = data.get('numero_dossier')
    numero_carton = data.get('numero_carton')
    modele = data.get('modele')
    states = data.get('states', [])

    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        "INSERT INTO documents (numero_dossier, numero_carton, modele) VALUES (?, ?, ?)",
        (numero_dossier, numero_carton, modele)
    )
    doc_id = cursor.lastrowid

    for state in states:
        cursor.execute(
            "INSERT INTO states (document_id, name, quantity) VALUES (?, ?, ?)",
            (doc_id, state.get('name'), state.get('quantity', 0))
        )
    db.commit()
    return jsonify({"message": "Document added successfully", "document_id": doc_id}), 201

@app.route('/api/documents', methods=['GET'])
def get_documents():
    search_query = request.args.get('search', '').lower()
    db = get_db()
    cursor = db.cursor()

    if search_query:
        cursor.execute("""
            SELECT * FROM documents
            WHERE LOWER(numero_dossier) LIKE ?
               OR LOWER(numero_carton) LIKE ?
               OR LOWER(modele) LIKE ?
        """, (f"%{search_query}%", f"%{search_query}%", f"%{search_query}%"))
    else:
        cursor.execute("SELECT * FROM documents")

    docs = cursor.fetchall()
    results = []
    for doc in docs:
        cursor.execute("SELECT name, quantity FROM states WHERE document_id = ?", (doc['id'],))
        states = [dict(row) for row in cursor.fetchall()]
        results.append({
            "id": doc['id'],
            "numero_dossier": doc['numero_dossier'],
            "numero_carton": doc['numero_carton'],
            "modele": doc['modele'],
            "states": states
        })
    return jsonify(results)

@app.route('/api/documents/<int:doc_id>', methods=['GET'])
def get_document_by_id(doc_id):
    db = get_db()
    cursor = db.cursor()
    cursor.execute("SELECT * FROM documents WHERE id = ?", (doc_id,))
    doc = cursor.fetchone()
    if not doc:
        return jsonify({"error": "Document not found"}), 404

    cursor.execute("SELECT name, quantity FROM states WHERE document_id = ?", (doc_id,))
    states = [dict(row) for row in cursor.fetchall()]
    return jsonify({
        "id": doc['id'],
        "numero_dossier": doc['numero_dossier'],
        "numero_carton": doc['numero_carton'],
        "modele": doc['modele'],
        "states": states
    })

@app.route('/api/documents/<int:doc_id>', methods=['PUT'])
def update_document(doc_id):
    data = request.get_json()
    numero_dossier = data.get('numero_dossier')
    numero_carton = data.get('numero_carton')
    modele = data.get('modele')
    states = data.get('states', [])

    db = get_db()
    cursor = db.cursor()
    cursor.execute("SELECT * FROM documents WHERE id = ?", (doc_id,))
    if not cursor.fetchone():
        return jsonify({"error": "Document not found"}), 404

    cursor.execute(
        "UPDATE documents SET numero_dossier = ?, numero_carton = ?, modele = ? WHERE id = ?",
        (numero_dossier, numero_carton, modele, doc_id)
    )
    cursor.execute("DELETE FROM states WHERE document_id = ?", (doc_id,))
    for state in states:
        cursor.execute(
            "INSERT INTO states (document_id, name, quantity) VALUES (?, ?, ?)",
            (doc_id, state.get('name'), state.get('quantity', 0))
        )
    db.commit()
    return jsonify({"message": "Document updated successfully"}), 200

@app.route('/api/documents/<int:doc_id>', methods=['DELETE'])
def delete_document(doc_id):
    db = get_db()
    cursor = db.cursor()
    cursor.execute("DELETE FROM states WHERE document_id = ?", (doc_id,))
    cursor.execute("DELETE FROM documents WHERE id = ?", (doc_id,))
    db.commit()
    return jsonify({"message": "Document deleted successfully"}), 200

# ---------------- Main ----------------
if __name__ == '__main__':
    app.run(debug=True)
