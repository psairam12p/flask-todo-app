# app.py - Simple Flask To-Do & Notes app

# Import Flask class and helpers from flask package
from flask import Flask, render_template, request, redirect, url_for, jsonify, abort
# Import SQLAlchemy extension for ORM and SQLite support
from flask_sqlalchemy import SQLAlchemy
# Import datetime so we can store created timestamps
from datetime import datetime

# Create Flask application instance. __name__ helps Flask find static/templates.
app = Flask(__name__)

# Configure the database URI: use a file-based SQLite database named 'app.db'.
# 'sqlite:///' means SQLite and three slashes indicate a relative file path.
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///app.db'
# Turn off track modifications flag to avoid unnecessary overhead and warnings.
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Create SQLAlchemy db instance bound to the app for ORM features.
db = SQLAlchemy(app)

# Define a simple model named Task for storing to-do items and notes.
class Task(db.Model):
    # Primary key column 'id' as integer and auto-incremented.
    id = db.Column(db.Integer, primary_key=True)
    # 'title' column: short string up to 200 characters, cannot be null.
    title = db.Column(db.String(200), nullable=False)
    # 'description' column: optional longer text field.
    description = db.Column(db.Text, nullable=True)
    # 'completed' column: boolean flag to mark completion, defaults to False.
    completed = db.Column(db.Boolean, default=False)
    # 'created_at' column: timestamp recorded when the row is created, defaults to current time.
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Representational string for debugging — returns "<Task id: title>".
    def __repr__(self):
        return f"<Task {self.id}: {self.title}>"

# Route: home page that shows all tasks.
@app.route('/')
def index():
    # Query all tasks ordered by newest first using created_at descending.
    tasks = Task.query.order_by(Task.created_at.desc()).all()
    # Render the 'index.html' template, passing the tasks list to the template.
    return render_template('index.html', tasks=tasks)

# Route: create a new task (POST)
@app.route('/create', methods=['POST'])
def create():
    # Extract 'title' from submitted form; if missing, abort with 400 Bad Request.
    title = request.form.get('title')
    if not title:
        # Abort with HTTP 400 if no title provided.
        abort(400, description="Title is required")
    # Get optional description from the form.
    description = request.form.get('description')
    # Create Task instance with provided data.
    task = Task(title=title, description=description)
    # Add to the DB session (staging area).
    db.session.add(task)
    # Commit the session to save the new row to the database.
    db.session.commit()
    # Redirect back to the home page after creation.
    return redirect(url_for('index'))

# Route: mark task complete / toggle completion (GET used for simplicity)
@app.route('/toggle/<int:task_id>')
def toggle(task_id):
    # Fetch the task by id or return 404 if not found.
    task = Task.query.get_or_404(task_id)
    # Toggle the boolean flag.
    task.completed = not task.completed
    # Commit change to database.
    db.session.commit()
    # Redirect back to the main page.
    return redirect(url_for('index'))

# Route: delete a task
@app.route('/delete/<int:task_id>')
def delete(task_id):
    # Fetch the task or 404
    task = Task.query.get_or_404(task_id)
    # Remove task from the session (marks for deletion).
    db.session.delete(task)
    # Commit to persist deletion.
    db.session.commit()
    # Redirect home after deletion.
    return redirect(url_for('index'))

# Route: display edit form for a task
@app.route('/edit/<int:task_id>', methods=['GET', 'POST'])
def edit(task_id):
    # Fetch the task or 404
    task = Task.query.get_or_404(task_id)
    # If the request is POST, update the fields and save.
    if request.method == 'POST':
        # Update title and description from the form (require title).
        title = request.form.get('title')
        if not title:
            abort(400, description="Title is required")
        task.title = title
        task.description = request.form.get('description')
        # Commit updated values.
        db.session.commit()
        # Redirect to home after saving.
        return redirect(url_for('index'))
    # For GET requests, render the edit page with the task details.
    return render_template('edit.html', task=task)

# Provide a minimal JSON REST endpoint to fetch tasks (example of API exposure).
@app.route('/api/tasks')
def api_tasks():
    # Query all tasks
    tasks = Task.query.order_by(Task.created_at.desc()).all()
    # Convert each Task object into a dictionary for JSON serialization.
    tasks_data = [
        {
            'id': t.id,
            'title': t.title,
            'description': t.description,
            'completed': t.completed,
            'created_at': t.created_at.isoformat()
        } for t in tasks
    ]
    # Return JSON response with list of tasks.
    return jsonify(tasks_data)

# Only run the app when this script is executed directly (not when imported).
if __name__ == '__main__':
    # Create DB tables if they don't exist yet.
    with app.app_context():
        db.create_all()
    # Start Flask's built-in development server on port 5000 in debug mode.
    app.run(debug=True)
