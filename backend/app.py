from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
import os
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///local.db'
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('postgresql://neondb_owner:npg_3F0NErQWlyjn@ep-fragrant-haze-aduknc06-pooler.c-2.us-east-1.aws.neon.tech/neondb?sslmode=require&channel_binding=require')
db = SQLAlchemy(app)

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

# --- ¡Nuevas rutas para actualizar y eliminar tareas! ---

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
        db.create_all()
    app.run(debug=True)