from extensions import db
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

# ---------------- User Model ----------------
class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def set_password(self, password):
        """Hash and set the password"""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        """Verify password against hash"""
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f"<User {self.username}>"

    @classmethod
    def get_all(cls):
        db = get_db()
        cursor = db.cursor()
        cursor.execute("SELECT * FROM users")
        rows = cursor.fetchall()
        return [cls(row['id'], row['username'], row.get('email'), row['password']) for row in rows]

    @classmethod
    def get_by_id(cls, user_id):
        db = get_db()
        cursor = db.cursor()
        cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
        row = cursor.fetchone()
        if row:
            return cls(row['id'], row['username'], row.get('email'), row['password'])
        return None    


# ---------------- Document Model ----------------
class Document(db.Model):
    __tablename__ = 'documents'

    id = db.Column(db.Integer, primary_key=True)
    numero_dossier = db.Column(db.String(100), nullable=False, unique=True)
    numero_carton = db.Column(db.String(100), nullable=False)
    modele = db.Column(db.String(100), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationship to states
    states = db.relationship(
        'DocumentState',
        backref='document',
        lazy='dynamic',
        cascade='all, delete-orphan'
    )

    def to_dict(self):
        return {
            'id': self.id,
            'numero_dossier': self.numero_dossier,
            'numero_carton': self.numero_carton,
            'modele': self.modele,
            'states': [state.to_dict() for state in self.states]
        }

    def __repr__(self):
        return f"<Document {self.numero_dossier}>"


# ---------------- DocumentState Model ----------------
class DocumentState(db.Model):
    __tablename__ = 'document_states'

    id = db.Column(db.Integer, primary_key=True)
    document_id = db.Column(db.Integer, db.ForeignKey('documents.id'), nullable=False)
    state_type = db.Column(db.String(50), nullable=False)
    sub_state = db.Column(db.String(200))
    quantity = db.Column(db.Integer, nullable=True)

    def get_sub_states(self):
        """Return sub_states as a list"""
        return self.sub_state.split(',') if self.sub_state else []

    def to_dict(self):
        return {
            'id': self.id,
            'state_type': self.state_type,
            'sub_state': self.sub_state,
            'sub_states_list': self.get_sub_states(),
            'quantity': self.quantity
        }

    def __repr__(self):
        return f"<DocumentState {self.state_type} of Document {self.document_id}>"
