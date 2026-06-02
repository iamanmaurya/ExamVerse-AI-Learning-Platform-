import os
import random
import smtplib
from datetime import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

from flask import Flask, request, jsonify
from flask_cors import CORS
import bcrypt
from pymongo import MongoClient

app = Flask(__name__)
# Enable Global CORS for strict browser asset queries compatibility
CORS(app, resources={r"/api/*": {"origins": "*"}})

# ==================== CONFIGURATIONS ====================
MONGO_URI = "mongodb://localhost:27017/"
DB_NAME = "examverse_db"

# SMTP Configuration Registry (Replace with your parameters)
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
SENDER_EMAIL = "manumaurya006@gmail.com" 
SENDER_PASSWORD = "ovrt gfiw fxgf kccv" 


try:
    mongo_client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=3000)
    db = mongo_client[DB_NAME]
    users_collection = db["users"]
    results_collection = db["results"]
    otp_collection = db["otps"]
    questions_collection = db["mock_questions"]
    
    otp_collection.create_index("created_at", expireAfterSeconds=300)
    print("✓ Successfully connected to MongoDB Community Server")
except Exception as e:
    print(f"✗ Failed to connect to MongoDB: {e}")

# ==================== SYSTEM PRE-SEED LOGIC ====================
def initialize_structural_question_bank():
    try:
        if questions_collection.count_documents({}) == 0:
            print("⚡ Database pool empty. Provisioning 100-item evaluation matrix maps...")
            exams = ["SSC CGL", "Banking PO", "Railway RRB", "UPSC CSE"]
            sections = ["Quantitative Aptitude", "Logical Reasoning", "English Language", "General Awareness"]
            
            sample_topics = {
                "Quantitative Aptitude": ["Profit & Loss", "Time & Work", "Percentage", "Algebra", "Geometry"],
                "Logical Reasoning": ["Coding Decoding", "Blood Relation", "Number Series", "Direction Sense"],
                "English Language": ["Vocabulary", "Grammar Rules", "Idioms & Phrases", "Spotting Errors"],
                "General Awareness": ["Indian Polity", "Modern History", "Physical Geography", "General Science"]
            }
            
            seeded_docs = []
            for exam in exams:
                for sec in sections:
                    for i in range(1, 26):
                        topic = random.choice(sample_topics[sec])
                        seeded_docs.append({
                            "exam_type": exam,
                            "section": sec,
                            "topic": topic,
                            "q": f"[{exam} - {sec}] Core Analytical Evaluation Question Model #{i}. Given the active evaluation constraints surrounding standard {topic} arrays, calculate the ultimate parameter balance.",
                            "options": [
                                f"Calibrated Control Array Parameter Option A", 
                                f"Alternative Dynamic Boundary Variable Option B", 
                                f"Isolating Matrix Resolution Option C", 
                                f"Baseline Control Derivative Parameter Option D"
                            ],
                            "correct": random.randint(0, 3),
                            "difficulty": random.choice(["Easy", "Medium", "Hard"])
                        })
            questions_collection.insert_many(seeded_docs)
            print("✓ Successfully seeded 400 specialized items into MongoDB cluster pools.")
    except Exception as e:
        print(f"✗ Seed process bypass: {e}")

# Trigger seeding execution directly inside the constructor
try:
    initialize_structural_question_bank()
except Exception:
    pass

# ==================== SMTP TRANSPORT PIPELINE ====================
def send_otp_email(target_email, otp_code, mode="Authentication"):
    msg = MIMEMultipart('alternative')
    msg['Subject'] = f"ExamVerse AI - Verification Token: {otp_code}"
    msg['From'] = f"ExamVerse AI <{SENDER_EMAIL}>"
    msg['To'] = target_email
    
    html_content = f"""
    <html>
      <body style="font-family: sans-serif; background-color: #0F172A; color: #ffffff; padding: 20px;">
        <div style="max-width: 500px; margin: 0 auto; background-color: #1E293B; border: 1px solid #334155; padding: 30px; border-radius: 16px;">
          <h2 style="color: #FFD60A; text-align: center;">ExamVerse AI Workspace</h2>
          <hr style="border: 0; border-top: 1px solid #334155; margin: 20px 0;"/>
          <p style="font-size: 14px;">Hello Candidate,</p>
          <p style="font-size: 14px;">Your temporary verification token for <strong>{mode}</strong> setup is active below:</p>
          <div style="background-color: #0F172A; border: 1px solid #FFD60A; padding: 15px; border-radius: 8px; text-align: center; font-size: 24px; font-weight: bold; color: #FFD60A; letter-spacing: 4px; margin: 25px 0;">
            {otp_code}
          </div>
          <p style="font-size: 11px; color: #64748B; text-align: center;">Expires inside 5-minutes parameters automatically.</p>
        </div>
      </body>
    </html>
    """
    msg.attach(MIMEText(html_content, 'html'))
    try:
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        server.sendmail(SENDER_EMAIL, target_email, msg.as_string())
        server.quit()
        return True
    except Exception:
        return False

# ==================== ROUTE ENDPOINTS MANAGEMENT ====================

@app.route('/api/auth/request-otp', methods=['POST'])
def request_otp():
    data = request.get_json() or {}
    email = data.get('email')
    action_type = data.get('action')
    if not email or not action_type: 
        return jsonify({"isOk": False, "msg": "Missing identification string parameters."}), 400
        
    user_exists = users_collection.find_one({"email": email})
    if action_type == 'register' and user_exists: 
        return jsonify({"isOk": False, "msg": "Email profile registration collision."}), 409
    elif action_type == 'login' and not user_exists: 
        return jsonify({"isOk": False, "msg": "No account matched inside collection."}), 404
        
    otp_code = str(random.randint(100000, 999999))
    otp_collection.update_one({"email": email}, {"$set": {"email": email, "otp": otp_code, "created_at": datetime.utcnow()}}, upsert=True)
    
    if send_otp_email(email, otp_code, mode=action_type.upper()): 
        return jsonify({"isOk": True, "msg": "Token array dispatched."}), 200
    return jsonify({"isOk": False, "msg": "SMTP transmission sequence failure."}), 500

@app.route('/api/auth/verify-register', methods=['POST'])
def verify_register():
    data = request.get_json() or {}
    name, email, password, otp_attempt = data.get('name'), data.get('email'), data.get('password'), data.get('otp')
    if not all([name, email, password, otp_attempt]): 
        return jsonify({"isOk": False, "msg": "Incomplete verification array payload structures."}), 400
        
    otp_record = otp_collection.find_one({"email": email})
    if not otp_record or otp_record["otp"] != str(otp_attempt): 
        return jsonify({"isOk": False, "msg": "Invalid validation block code key sequence."}), 401
        
    otp_collection.delete_one({"email": email})
    hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
    
    user_document = {
        "name": name, "email": email, "exam": data.get('exam', 'SSC CGL'), 
        "password": hashed_password, "registered_at": datetime.utcnow()
    }
    users_collection.insert_one(user_document)
    return jsonify({"isOk": True, "user": {"name": name, "email": email, "exam": user_document["exam"]}}), 201

@app.route('/api/auth/verify-login', methods=['POST'])
def verify_login():
    data = request.get_json() or {}
    email, password, otp_attempt = data.get('email'), data.get('password'), data.get('otp')
    
    user = users_collection.find_one({"email": email})
    if not user or not bcrypt.checkpw(password.encode('utf-8'), user["password"]): 
        return jsonify({"isOk": False, "msg": "Invalid account credentials."}), 401
        
    otp_record = otp_collection.find_one({"email": email})
    if not otp_record or otp_record["otp"] != str(otp_attempt): 
        return jsonify({"isOk": False, "msg": "Security verification token tracking failed."}), 401
        
    otp_collection.delete_one({"email": email})
    return jsonify({"isOk": True, "user": {"name": user["name"], "email": user["email"], "exam": user["exam"]}}), 200

@app.route('/api/mocks/generate', methods=['GET'])
def get_exam_mock():
    exam_type = request.args.get('exam_type', 'SSC CGL')
    cursor = questions_collection.find({"exam_type": exam_type}, {"_id": 0})
    questions = list(cursor)
    if len(questions) == 0:
        cursor = questions_collection.find({}, {"_id": 0})
        questions = list(cursor)[:100]
    random.shuffle(questions)
    return jsonify(questions), 200

@app.route('/api/results/analyze', methods=['POST'])
def analyze_and_save_mock():
    data = request.get_json() or {}
    user_email = data.get('user_email')
    exam_type = data.get('exam_type')
    responses_list = data.get('responses', [])
    time_taken = data.get('time_taken', 0)
    
    correct_count, wrong_count, skipped_count = 0, 0, 0
    section_breakdown, topic_performance = {}, {}

    for item in responses_list:
        sec = item.get('section', 'General')
        topic = item.get('topic', 'Core Concepts')
        sel = item.get('selected')
        corr = item.get('correct')
        
        if sec not in section_breakdown: section_breakdown[sec] = {"correct": 0, "total": 0}
        if topic not in topic_performance: topic_performance[topic] = {"correct": 0, "total": 0}
        
        section_breakdown[sec]["total"] += 1
        topic_performance[topic]["total"] += 1
        
        if sel is None or sel == -1 or sel == "":
            skipped_count += 1
        elif int(sel) == int(corr):
            correct_count += 1
            section_breakdown[sec]["correct"] += 1
            topic_performance[topic]["correct"] += 1
        else:
            wrong_count += 1

    score = (correct_count * 4) - (wrong_count * 1)
    accuracy = int((correct_count / (correct_count + wrong_count or 1)) * 100)
    
    weak_areas = [t for t, metrics in topic_performance.items() if (metrics["correct"]/metrics["total"]) < 0.6]
    strong_areas = [t for t, metrics in topic_performance.items() if (metrics["correct"]/metrics["total"]) >= 0.75]
    
    feedback_string = f"System computed score profile: {score} Pts. "
    if len(weak_areas) > 0:
        feedback_string += f"Pinpointed specific conceptual leaks within standard {', '.join(weak_areas[:2])} tracking vectors. Recommended actions: Launch dedicated practice sandbox modules to rebuild accuracy thresholds."
    else:
        feedback_string += "Velocity trends and response precision map within consistent optimum curves across all active exam parameters."

    result_document = {
        "user_email": user_email, "exam_type": exam_type, "score": score, "accuracy": accuracy,
        "correct": correct_count, "wrong": wrong_count, "skipped": skipped_count, "time_taken": time_taken,
        "section_analysis": section_breakdown, "feedback": feedback_string, "strong_topics": strong_areas[:3],
        "weak_topics": weak_areas[:3], "saved_at": datetime.utcnow()
    }
    results_collection.insert_one(result_document)
    result_document.pop('_id', None)
    return jsonify({"isOk": True, "analysis": result_document}), 201

@app.route('/api/results/get', methods=['GET'])
def fetch_results():
    email = request.args.get('email')
    if not email: return jsonify([]), 400
    cursor = results_collection.find({"user_email": email}, {"_id": 0}).sort("saved_at", -1)
    return jsonify(list(cursor)), 200

@app.route('/api/ai/query', methods=['POST'])
def ai_query():
    data = request.get_json() or {}
    prompt = data.get('prompt', '').lower()
    
    responses = {
        "time and work": "• <b>Time & Work Core Concept:</b> If A takes x days, 1 day work = 1/x.<br>• Combined efficiency formula: 1/A + 1/B = 1/Total Days.<br>• <i>Shortcut Tip:</i> Convert directly to total unit fractions to avoid calculation lag loops.",
        "percentage": "• <b>Percentage Scaling Matrix:</b> Base equation = (Value / Total) * 100.<br>• For progressive compound loops, execute multiplication fractions directly mapping sequential steps (e.g., 20% growth scaling = cross multiply by 1.2).",
        "profit and loss": "• <b>Profit/Loss Engine Weights:</b> Profit % is always processed relative to Cost Price (CP).<br>• Formula: SP = CP * (1 + P/100). If Marked Price parameters intersect, SP = MP * (1 - D/100)."
    }
    
    reply = responses.get("default", "• <b>AI Analysis Complete:</b> Query compiled successfully. To optimize speed optimization ratings across this section, split compound terms into linear units. Try asking about 'time and work' or 'percentage' to test custom module responses!")
    for key in responses:
        if key in prompt: reply = responses[key]
        
    return jsonify({"reply": reply}), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)