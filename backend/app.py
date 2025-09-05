from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
import os
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# --- ¡Configuración de la base de datos corregida! ---
# Usa la variable de entorno 'DATABASE_URL' si existe (para Render).
# De lo contrario, usa la base de datos local de SQLite (para desarrollo).
database_url = os.environ.get('DATABASE_URL', 'sqlite:///local.db')
app.config['SQLALCHEMY_DATABASE_URI'] = database_url
db = SQLAlchemy(app)
# --- ¡Fin de la corrección! ---

class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    text = db.Column(db.String(200), nullable=False)
    completed = db.Column(db.Boolean, default=False)

    def __repr__(self):
        return f'<Task {self.text}>'

@app.route('/api/tasks', methods=['POST', 'GET'])
def handle_tasks():
    if request.method == 'POST':
        data = request.get_json()
        new_task = Task(text=data['text'])
        db.session.add(new_task)
        db.session.commit()
        return jsonify({'message': 'Task created'}), 201
    
    if request.method == 'GET':
        tasks = Task.query.all()
        output = []
        for task in tasks:
            output.append({
                'id': task.id,
                'text': task.text,
                'completed': task.completed
            })
        return jsonify({'tasks': output})

@app.route('/api/tasks/<int:task_id>', methods=['PUT', 'DELETE'])
def handle_task(task_id):
    task = Task.query.get_or_404(task_id)
    if request.method == 'PUT':
        data = request.get_json()
        task.completed = data['completed']
        db.session.commit()
        return jsonify({'message': 'Task updated'}), 200

    if request.method == 'DELETE':
        db.session.delete(task)
        db.session.commit()
        return jsonify({'message': 'Task deleted'}), 200

if __name__ == '__main__':
    with app.app_context():
        # db.create_all() debe ser ejecutado solo una vez
        # en la primera ejecución para crear las tablas
        pass  # Se recomienda ejecutar esto manualmente con un script
    app.run(debug=True)