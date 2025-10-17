#=========================================
# Leaderboard system using flask and mysql
#=========================================

# Import Flask modules for API creation and JSON handling
from flask import Flask, request, jsonify

#import mysql connector to connect flask with mysql database
import mysql.connector

#initialize flask app
app = Flask(__name__)

# MySQL database connection
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="12345",
    database="game"
)
cursor = db.cursor(dictionary=True)

#-------------------------
#Submit Score API Endpoint
#-------------------------
@app.route('/submit_score', methods=['POST'])
def submit_score():
    # Receive JSON data from client
    data = request.json
    # Extract 'username' and 'score' from the request data
    username = data.get('username')
    score = data.get('score')
    #if username or score is missing, return an error
    if not username or score is None:
        return jsonify({"error": "Username and score required"}), 400

    #Check if the user already exists in the database
    cursor.execute("SELECT id FROM users WHERE username=%s", (username,))
    user = cursor.fetchone()    #fetch one row
    if user:
        # If user exists, get their user_id
        user_id = user['id']
    else:
        # If user does not exist, insert a new record in the 'users' table
        cursor.execute("INSERT INTO users (username) VALUES (%s)", (username,))
        db.commit()
        user_id = cursor.lastrowid

    #Insert the user's score into the 'scores' table
    cursor.execute("INSERT INTO scores (user_id, score) VALUES (%s, %s)", (user_id, score))
    db.commit()

    return jsonify({"message": "Score submitted successfully!"})

# -----------------------------
# Fetch top N scores
# -----------------------------
@app.route('/top_scores/<int:n>', methods=['GET'])
def top_scores(n):
    cursor.execute("""
        SELECT u.username, s.score
        FROM scores s
        JOIN users u ON s.user_id = u.id
        ORDER BY s.score DESC, s.created_at ASC
        LIMIT %s
    """, (n,))
    results = cursor.fetchall()
    # Return the results as JSON
    return jsonify(results)

#--------------------------
#      Run Flask App
#---------------------------
if __name__ == '__main__':
    app.run(debug=True)
