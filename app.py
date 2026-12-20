from flask import Flask, render_template, request, redirect
import sqlite3

from duplicate_detection import find_similar_complaints

app = Flask(__name__)


# Database Connection
def get_db_connection():
    conn = sqlite3.connect("antardrishti.db")
    conn.row_factory = sqlite3.Row
    return conn


# Automatic Priority Detection
def detect_priority(complaint):

    complaint = complaint.lower()

    high_words = [
        "emergency", "danger", "harassment",
        "unsafe", "serious"
    ]

    medium_words = [
        "not working", "problem", "issue",
        "delay", "poor"
    ]

    for word in high_words:
        if word in complaint:
            return "High"

    for word in medium_words:
        if word in complaint:
            return "Medium"

    return "Low"
# Update Pending Complaints
def update_pending_priorities():

    conn = get_db_connection()

    pending_complaints = conn.execute(
        "SELECT id, complaint FROM complaints WHERE priority='Pending'"
    ).fetchall()

    for row in pending_complaints:

        priority = detect_priority(row['complaint'])

        conn.execute(
            "UPDATE complaints SET priority=? WHERE id=?",
            (priority, row['id'])
        )

    conn.commit()
    conn.close()

# Home Page
@app.route('/')
def home():
    return render_template('index.html')


# Complaint Page
@app.route('/complaint')
def complaint():
    return render_template('complaint.html')


# Submit Complaint
@app.route('/submit_complaint', methods=['POST'])
def submit_complaint():

    name = request.form['name']
    category = request.form['category']
    complaint = request.form['complaint']

    # Detect Priority
    priority = detect_priority(complaint)

    conn = get_db_connection()

    # Get Old Complaints
    old_complaints = conn.execute(
        "SELECT complaint FROM complaints"
    ).fetchall()

    old_complaints = [
        row['complaint'] for row in old_complaints
    ]

    # Detect Similar Complaints
    similar_complaints = find_similar_complaints(
        complaint,
        old_complaints
    )

    # Save Complaint
    conn.execute(
        """INSERT INTO complaints
        (name, category, complaint, priority)
        VALUES (?, ?, ?, ?)""",
        (name, category, complaint, priority)
    )

    conn.commit()
    conn.close()

    # Display Result
    if similar_complaints:

        return (
            "Complaint submitted successfully! "
            "Priority: " + priority +
            " | Similar complaints found: " +
            str(len(similar_complaints))
        )

    return (
        "Complaint submitted successfully! "
        "Priority: " + priority
    )
    # Update Complaint Status
@app.route('/update_status/<int:complaint_id>', methods=['POST'])
def update_status(complaint_id):

    status = request.form['status']

    conn = get_db_connection()

    conn.execute(
        "UPDATE complaints SET status=? WHERE id=?",
        (status, complaint_id)
    )

    conn.commit()
    conn.close()

    return redirect('/admin')
# Student Complaint Tracking Page
@app.route('/track')
def track():
    return render_template('track.html')


# Search Complaint Status
@app.route('/track_complaint', methods=['POST'])
def track_complaint():

    complaint_id = request.form['complaint_id']

    conn = get_db_connection()

    complaint = conn.execute(
        "SELECT * FROM complaints WHERE id=?",
        (complaint_id,)
    ).fetchone()

    conn.close()

    return render_template(
        'track.html',
        complaint=complaint
    )

# Admin Dashboard
@app.route('/admin')
def admin():

    update_pending_priorities()

    conn = get_db_connection()

    # AI Insights: Most Reported Category
    category_data = conn.execute("""
        SELECT category, COUNT(*) AS total
        FROM complaints
        GROUP BY category
        ORDER BY total DESC
        LIMIT 1
    """).fetchone()

    most_reported_category = (
        category_data['category'] if category_data else "No Data"
    )

        # Get all complaints
    complaints = conn.execute(
        "SELECT * FROM complaints ORDER BY id DESC"
    ).fetchall()

    # AI-Based Hidden Problem Detection
    hidden_problems = conn.execute("""
        SELECT category, COUNT(*) AS total
        FROM complaints
        GROUP BY category
        HAVING COUNT(*) >= 2
        ORDER BY total DESC
    """).fetchall()
        # AI-Based Solution Recommendations

    recommendations = {
        "Technology": "Improve Wi-Fi infrastructure and internet connectivity.",
        "Infrastructure": "Repair damaged facilities and improve campus infrastructure.",
        "Education": "Improve teaching methods and provide additional learning support.",
        "Hostel": "Improve hostel facilities and address student accommodation issues.",
        "Other": "Review student complaints and take appropriate action."
    }

    ai_recommendations = []

    for problem in hidden_problems:
        category = problem['category']

        ai_recommendations.append({
            "category": category,
            "total": problem['total'],
            "solution": recommendations.get(
                category,
                "Investigate this issue and take appropriate action."
            )
        })
    # Total complaints
    total_complaints = conn.execute(
        "SELECT COUNT(*) FROM complaints"
    ).fetchone()[0]

    # Priority statistics
    high_count = conn.execute(
        "SELECT COUNT(*) FROM complaints WHERE priority='High'"
    ).fetchone()[0]

    medium_count = conn.execute(
        "SELECT COUNT(*) FROM complaints WHERE priority='Medium'"
    ).fetchone()[0]

    low_count = conn.execute(
        "SELECT COUNT(*) FROM complaints WHERE priority='Low'"
    ).fetchone()[0]
    # Priority Chart Data
    priority_data = {
        "High": high_count,
        "Medium": medium_count,
        "Low": low_count
    }

    conn.close()
    return render_template(
        'admin.html',
        complaints=complaints,
        total_complaints=total_complaints,
        high_count=high_count,
        medium_count=medium_count,
        low_count=low_count,
        most_reported_category=most_reported_category,
        priority_data=priority_data,
        hidden_problems=hidden_problems,
        ai_recommendations=ai_recommendations
    )
# Run Application
if __name__ == '__main__':
    app.run(debug=True)