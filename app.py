from flask import Flask, jsonify, request, session, send_file
from flask_cors import CORS
import os, json, uuid, time, base64
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_FILE = os.path.join(BASE_DIR, "data.json")
ONLINE_FILE = os.path.join(BASE_DIR, "online_users.json")
PHOTOS_DIR = os.path.join(BASE_DIR, "uploads", "photos")

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "skillswap-secret-key-" + str(time.time()))
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
app.config['SESSION_COOKIE_SECURE'] = False
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['PERMANENT_SESSION_LIFETIME'] = 86400
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024
app.config['UPLOAD_FOLDER'] = PHOTOS_DIR

CORS(app, supports_credentials=True, origins=["*"])

# Available skills with Kannada translations
AVAILABLE_SKILLS = {
    "en": [
        "Cooking", "Plumbing", "Electrical Work", "Gardening", "Tutoring",
        "Programming", "Graphic Design", "Car Repair", "Home Cleaning", 
        "Baby Sitting", "Yoga/Fitness", "Music Lessons", "Language Teaching",
        "Photography", "Writing/Editing", "Marketing", "Accounting", "Legal Advice",
        "Cricket Coaching", "Chess Coaching", "Badminton Coaching", 
        "Comedian/Entertainer", "Event Helper", "Professional Gardener",
        "Astronomy Guide", "First Aid Training", "Meditation Guide",
        "Carpentry", "Painting/Decorating", "Pet Care",
        "Sewing/Tailoring", "Cooking Special Dishes", "Math Tutoring",
        "Science Tutoring", "Computer Repair", "Phone Repair",
        "Bicycle Repair", "Yoga Instructor", "Dance Teacher",
        "Singing Lessons", "Art Teacher", "Craft Making",
        "Fitness Trainer", "Swimming Coach", "Cooking Baking",
        "Household Helper", "Senior Citizen Care", "Disability Support",
        "Translation Services", "Public Speaking", "Interview Preparation",
        "Resume Writing", "Career Counseling", "Financial Planning",
        "Health Advisor", "Nutritionist", "Beautician",
        "Hair Styling", "Mehndi Artist", "Tattoo Artist"
    ],
    "kn": [
        "ಅಡುಗೆ", "ಪ್ಲಂಬಿಂಗ್", "ಎಲೆಕ್ಟ್ರಿಕಲ್ ಕೆಲಸ", "ತೋಟಗಾರಿಕೆ", "ಟ್ಯೂಷನ್",
        "ಪ್ರೋಗ್ರಾಮಿಂಗ್", "ಗ್ರಾಫಿಕ್ ಡಿಸೈನ್", "ಕಾರ್ ದುರಸ್ತಿ", "ಮನೆ ಸ್ವಚ್ಛತೆ",
        "ಬೇಬಿ ಸಿಟ್ಟಿಂಗ್", "ಯೋಗ/ಫಿಟ್ನೆಸ್", "ಸಂಗೀತ ತರಗತಿಗಳು", "ಭಾಷೆ ಕಲಿಸುವುದು",
        "ಛಾಯಾಗ್ರಹಣ", "ಬರವಣಿಗೆ/ಸಂಪಾದನೆ", "ಮಾರ್ಕೆಟಿಂಗ್", "ಅಕೌಂಟಿಂಗ್", "ಕಾನೂನು ಸಲಹೆ",
        "ಕ್ರಿಕೆಟ್ ತರಬೇತಿ", "ಚೆಸ್ ತರಬೇತಿ", "ಬ್ಯಾಡ್ಮಿಂಟನ್ ತರಬೇತಿ",
        "ಹಾಸ್ಯಗಾರ/ಮನರಂಜಕ", "ಈವೆಂಟ್ ಸಹಾಯಕ", "ವೃತ್ತಿಪರ ತೋಟಗಾರ",
        "ಖಗೋಳ ಮಾರ್ಗದರ್ಶಿ", "ಪ್ರಥಮ ಚಿಕಿತ್ಸೆ ತರಬೇತಿ", "ಧ್ಯಾನ ಮಾರ್ಗದರ್ಶಿ",
        "ಬಡಗಿ ಕೆಲಸ", "ಬಣ್ಣ ಹಚ್ಚುವುದು/ಅಲಂಕಾರ", "ಸಾಕುಪ್ರಾಣಿ ಆರೈಕೆ",
        "ಹೊಲಿಗೆ/ಟೈಲರಿಂಗ್", "ವಿಶೇಷ ಅಡುಗೆ ಭಕ್ಷ್ಯಗಳು", "ಗಣಿತ ಟ್ಯೂಷನ್",
        "ವಿಜ್ಞಾನ ಟ್ಯೂಷನ್", "ಕಂಪ್ಯೂಟರ್ ದುರಸ್ತಿ", "ಫೋನ್ ದುರಸ್ತಿ",
        "ಸೈಕಲ್ ದುರಸ್ತಿ", "ಯೋಗ ಬೋಧಕ", "ನೃತ್ಯ ಶಿಕ್ಷಕ",
        "ಹಾಡುಗಾರಿಕೆ ತರಗತಿಗಳು", "ಕಲಾ ಶಿಕ್ಷಕ", "ಕರಕುಶಲ ತಯಾರಿಕೆ",
        "ಫಿಟ್ನೆಸ್ ತರಬೇತುದಾರ", "ಈಜು ತರಬೇತುದಾರ", "ಬೇಕಿಂಗ್ ಅಡುಗೆ",
        "ಮನೆ ಸಹಾಯಕ", "ಹಿರಿಯ ನಾಗರಿಕರ ಆರೈಕೆ", "ವಿಕಲಚೇತನರ ಬೆಂಬಲ",
        "ಅನುವಾದ ಸೇವೆಗಳು", "ಸಾರ್ವಜನಿಕ ಭಾಷಣ", "ಸಂದರ್ಶನ ಸಿದ್ಧತೆ",
        "ರೆಸ್ಯೂಮ್ ಬರವಣಿಗೆ", "ವೃತ್ತಿ ಸಮಾಲೋಚನೆ", "ಹಣಕಾಸು ಯೋಜನೆ",
        "ಆರೋಗ್ಯ ಸಲಹೆಗಾರ", "ಪೌಷ್ಟಿಕತಜ್ಞ", "ಬ್ಯೂಟಿಶಿಯನ್",
        "ಹೇರ್ ಸ್ಟೈಲಿಂಗ್", "ಮೆಹಂದಿ ಕಲಾವಿದ", "ಹಚ್ಚೆ ಕಲಾವಿದ"
    ]
}

# Language dictionary with complete translations
LANGUAGES = {
    'en': {
        'app_name': 'SkillSwap',
        'welcome': 'Welcome',
        'login': 'Login',
        'register': 'Register',
        'logout': 'Logout',
        'dashboard': 'Dashboard',
        'credits': 'Credits',
        'create_request': 'Create Request',
        'community_requests': 'Community Requests',
        'notifications': 'Notifications',
        'how_it_works': 'How It Works',
        'quick_stats': 'Quick Stats',
        'all_members': 'All Members',
        'my_profile': 'My Profile',
        'select_skills': 'Select 5 skills you\'re good at:',
        'address': 'Address',
        'upload_photo': 'Upload House Photo',
        'choose_file': 'Choose File',
        'no_file': 'No file chosen',
        'title': 'Title',
        'description': 'Description',
        'category': 'Category',
        'submit': 'Submit',
        'loading': 'Loading...',
        'online': 'online',
        'offline': 'offline',
        'offers': 'Offers',
        'accept': 'Accept',
        'offer_help': 'Offer Help',
        'matches_your_skill': 'Matches Your Skill',
        'requires_skill': 'Requires skill',
        'waiting_for_offers': 'Waiting for offers...',
        'completed': 'Completed',
        'no_requests': 'No requests found',
        'no_notifications': 'No notifications',
        'no_users': 'No other users yet',
        'connection_issue': 'Connection Issue Detected',
        'refresh': 'Refresh Now',
        'dismiss': 'Dismiss',
        'reconnecting': 'Reconnecting...',
        'select_category': 'Select a category',
        'new_users_get_3': 'New users get 3 free credits! Create 3 requests to start.',
        'costs_1_credit': 'Costs 1 Credit',
        'be_first_to_create': 'Be the first to create a request!',
        'youll_see_updates': 'You\'ll see updates here',
        'get_3_free_credits': 'Get 3 Free Credits',
        'create_request_step': 'Create Request',
        'use_1_credit': 'Use 1 credit to request help',
        'skill_matching': 'Skill Matching',
        'requests_are_shown': 'Requests are shown to users with matching skills',
        'earn_credits': 'Earn Credits',
        'help_others_to_earn': 'Help others to earn 1 credit per help',
        'your_credits': 'Your Credits:',
        'helps_given': 'Helps Given',
        'helps_received': 'Helps Received',
        'total_exchanges': 'Total Exchanges',
        'total': 'total',
        'loading_users': 'Loading users...',
        'please_wait': 'Please wait',
        'loading_profile': 'Loading profile...',
        'rating': 'Rating',
        'your_statistics': 'Your Statistics',
        'available_credits': 'Available Credits',
        'your_skills': 'Your Skills',
        'account_info': 'Account Info',
        'member_since': 'Member Since',
        'status': 'Status',
        'active': 'Active',
        'upload': 'Upload Photo',
        'click_to_enlarge': 'Click to enlarge',
        'close': 'Close',
        'open': 'Open',
        'offer_received': 'Offer Received',
        'help_accepted': 'Help accepted from',
        'new_request_match': 'New request in',
        'matches_your_skills': 'matches your skills'
    },
    'kn': {
        'app_name': 'ಸ್ಕಿಲ್‌ಸ್ವಾಪ್',
        'welcome': 'ಸ್ವಾಗತ',
        'login': 'ಲಾಗಿನ್',
        'register': 'ನೋಂದಾಯಿಸಿ',
        'logout': 'ಲಾಗ್‌ಔಟ್',
        'dashboard': 'ಡ್ಯಾಶ್‌ಬೋರ್ಡ್',
        'credits': 'ಕ್ರೆಡಿಟ್‌ಗಳು',
        'create_request': 'ವಿನಂತಿ ರಚಿಸಿ',
        'community_requests': 'ಸಮುದಾಯ ವಿನಂತಿಗಳು',
        'notifications': 'ಅಧಿಸೂಚನೆಗಳು',
        'how_it_works': 'ಹೇಗೆ ಕೆಲಸ ಮಾಡುತ್ತದೆ',
        'quick_stats': 'ತ್ವರಿತ ಅಂಕಿಅಂಶಗಳು',
        'all_members': 'ಎಲ್ಲಾ ಸದಸ್ಯರು',
        'my_profile': 'ನನ್ನ ಪ್ರೊಫೈಲ್',
        'select_skills': 'ನಿಮಗೆ ಬರುವ 5 ಕೌಶಲ್ಯಗಳನ್ನು ಆಯ್ಕೆಮಾಡಿ:',
        'address': 'ವಿಳಾಸ',
        'upload_photo': 'ಮನೆಯ ಫೋಟೋ ಅಪ್ಲೋಡ್ ಮಾಡಿ',
        'choose_file': 'ಫೈಲ್ ಆಯ್ಕೆಮಾಡಿ',
        'no_file': 'ಯಾವುದೇ ಫೈಲ್ ಆಯ್ಕೆಯಾಗಿಲ್ಲ',
        'title': 'ಶೀರ್ಷಿಕೆ',
        'description': 'ವಿವರಣೆ',
        'category': 'ವರ್ಗ',
        'submit': 'ಸಲ್ಲಿಸು',
        'loading': 'ಲೋಡ್ ಆಗುತ್ತಿದೆ...',
        'online': 'ಆನ್‌ಲೈನ್',
        'offline': 'ಆಫ್‌ಲೈನ್',
        'offers': 'ಆಫರ್‌ಗಳು',
        'accept': 'ಒಪ್ಪಿಕೊಳ್ಳಿ',
        'offer_help': 'ಸಹಾಯ ನೀಡಿ',
        'matches_your_skill': 'ನಿಮ್ಮ ಕೌಶಲ್ಯಕ್ಕೆ ಹೊಂದಿಕೆಯಾಗುತ್ತದೆ',
        'requires_skill': 'ಕೌಶಲ್ಯ ಬೇಕಾಗುತ್ತದೆ',
        'waiting_for_offers': 'ಆಫರ್‌ಗಳಿಗಾಗಿ ಕಾಯುತ್ತಿದೆ...',
        'completed': 'ಪೂರ್ಣಗೊಂಡಿದೆ',
        'no_requests': 'ಯಾವುದೇ ವಿನಂತಿಗಳು ಕಂಡುಬಂದಿಲ್ಲ',
        'no_notifications': 'ಯಾವುದೇ ಅಧಿಸೂಚನೆಗಳಿಲ್ಲ',
        'no_users': 'ಇನ್ನೂ ಇತರೆ ಬಳಕೆದಾರರಿಲ್ಲ',
        'connection_issue': 'ಕನೆಕ್ಷನ್ ಸಮಸ್ಯೆ ಪತ್ತೆಯಾಗಿದೆ',
        'refresh': 'ಈಗ ರಿಫ್ರೆಶ್ ಮಾಡಿ',
        'dismiss': 'ವಜಾಗೊಳಿಸಿ',
        'reconnecting': 'ಮರುಸಂಪರ್ಕಿಸಲಾಗುತ್ತಿದೆ...',
        'select_category': 'ಒಂದು ವರ್ಗವನ್ನು ಆಯ್ಕೆಮಾಡಿ',
        'new_users_get_3': 'ಹೊಸ ಬಳಕೆದಾರರು 3 ಉಚಿತ ಕ್ರೆಡಿಟ್‌ಗಳನ್ನು ಪಡೆಯುತ್ತಾರೆ! ಪ್ರಾರಂಭಿಸಲು 3 ವಿನಂತಿಗಳನ್ನು ರಚಿಸಿ.',
        'costs_1_credit': '1 ಕ್ರೆಡಿಟ್ ವೆಚ್ಚವಾಗುತ್ತದೆ',
        'be_first_to_create': 'ಮೊದಲ ವಿನಂತಿಯನ್ನು ರಚಿಸುವವರಾಗಿ!',
        'youll_see_updates': 'ನೀವು ನವೀಕರಣಗಳನ್ನು ಇಲ್ಲಿ ನೋಡುತ್ತೀರಿ',
        'get_3_free_credits': '3 ಉಚಿತ ಕ್ರೆಡಿಟ್‌ಗಳನ್ನು ಪಡೆಯಿರಿ',
        'create_request_step': 'ವಿನಂತಿ ರಚಿಸಿ',
        'use_1_credit': 'ಸಹಾಯ ಕೇಳಲು 1 ಕ್ರೆಡಿಟ್ ಬಳಸಿ',
        'skill_matching': 'ಕೌಶಲ್ಯ ಹೊಂದಾಣಿಕೆ',
        'requests_are_shown': 'ಹೊಂದಾಣಿಕೆಯ ಕೌಶಲ್ಯ ಹೊಂದಿರುವ ಬಳಕೆದಾರರಿಗೆ ವಿನಂತಿಗಳನ್ನು ತೋರಿಸಲಾಗುತ್ತದೆ',
        'earn_credits': 'ಕ್ರೆಡಿಟ್‌ಗಳನ್ನು ಗಳಿಸಿ',
        'help_others_to_earn': 'ಇತರರಿಗೆ ಸಹಾಯ ಮಾಡಿ ಪ್ರತಿ ಸಹಾಯಕ್ಕೆ 1 ಕ್ರೆಡಿಟ್ ಗಳಿಸಿ',
        'your_credits': 'ನಿಮ್ಮ ಕ್ರೆಡಿಟ್‌ಗಳು:',
        'helps_given': 'ನೀಡಿದ ಸಹಾಯ',
        'helps_received': 'ಪಡೆದ ಸಹಾಯ',
        'total_exchanges': 'ಒಟ್ಟು ವಿನಿಮಯಗಳು',
        'total': 'ಒಟ್ಟು',
        'loading_users': 'ಬಳಕೆದಾರರನ್ನು ಲೋಡ್ ಮಾಡಲಾಗುತ್ತಿದೆ...',
        'please_wait': 'ದಯವಿಟ್ಟು ನಿರೀಕ್ಷಿಸಿ',
        'loading_profile': 'ಪ್ರೊಫೈಲ್ ಲೋಡ್ ಆಗುತ್ತಿದೆ...',
        'rating': 'ರೇಟಿಂಗ್',
        'your_statistics': 'ನಿಮ್ಮ ಅಂಕಿಅಂಶಗಳು',
        'available_credits': 'ಲಭ್ಯವಿರುವ ಕ್ರೆಡಿಟ್‌ಗಳು',
        'your_skills': 'ನಿಮ್ಮ ಕೌಶಲ್ಯಗಳು',
        'account_info': 'ಖಾತೆ ಮಾಹಿತಿ',
        'member_since': 'ಸದಸ್ಯರಾಗಿದ್ದಾರೆ',
        'status': 'ಸ್ಥಿತಿ',
        'active': 'ಸಕ್ರಿಯ',
        'upload': 'ಫೋಟೋ ಅಪ್ಲೋಡ್ ಮಾಡಿ',
        'click_to_enlarge': 'ದೊಡ್ಡದಾಗಿ ನೋಡಲು ಕ್ಲಿಕ್ ಮಾಡಿ',
        'close': 'ಮುಚ್ಚಿ',
        'open': 'ತೆರೆದಿದೆ',
        'offer_received': 'ಆಫರ್ ಸ್ವೀಕರಿಸಲಾಗಿದೆ',
        'help_accepted': 'ಸಹಾಯ ಸ್ವೀಕರಿಸಲಾಗಿದೆ',
        'new_request_match': 'ಹೊಸ ವಿನಂತಿ',
        'matches_your_skills': 'ನಿಮ್ಮ ಕೌಶಲ್ಯಗಳಿಗೆ ಹೊಂದಿಕೆಯಾಗುತ್ತದೆ'
    }
}

def init_db():
    # Create directories with proper permissions
    os.makedirs(os.path.dirname(DB_FILE), exist_ok=True)
    os.makedirs(PHOTOS_DIR, exist_ok=True)
    
    if not os.path.exists(DB_FILE):
        with open(DB_FILE, "w") as f:
            json.dump({"users": [], "requests": []}, f, indent=2)
    
    if not os.path.exists(ONLINE_FILE):
        with open(ONLINE_FILE, "w") as f:
            json.dump({}, f, indent=2)

def load_db():
    try:
        with open(DB_FILE, "r") as f:
            return json.load(f)
    except:
        return {"users": [], "requests": []}

def save_db(db):
    with open(DB_FILE, "w") as f:
        json.dump(db, f, indent=2)

def update_online_status(user_id, status=True):
    try:
        with open(ONLINE_FILE, "r") as f:
            online_data = json.load(f)
    except:
        online_data = {}
    
    if status:
        online_data[user_id] = time.time()
    elif user_id in online_data:
        del online_data[user_id]
    
    current_time = time.time()
    online_data = {uid: t for uid, t in online_data.items() if current_time - t < 300}
    
    with open(ONLINE_FILE, "w") as f:
        json.dump(online_data, f, indent=2)
    
    return list(online_data.keys())

def get_online_users():
    try:
        with open(ONLINE_FILE, "r") as f:
            online_data = json.load(f)
        current_time = time.time()
        return [uid for uid, t in online_data.items() if current_time - t < 300]
    except:
        return []

def save_photo(user_id, photo_data):
    """Save base64 encoded photo to file"""
    try:
        if ',' in photo_data:
            photo_data = photo_data.split(',')[1]
        
        photo_bytes = base64.b64decode(photo_data)
        
        filename = f"{user_id}_{int(time.time())}.jpg"
        filepath = os.path.join(PHOTOS_DIR, filename)
        
        with open(filepath, 'wb') as f:
            f.write(photo_bytes)
        
        return filename
    except Exception as e:
        print(f"Error saving photo: {e}")
        return None

# Initialize on startup
init_db()

# ---------- LANGUAGE ENDPOINTS ----------
@app.route("/api/languages", methods=["GET"])
def get_languages():
    return jsonify({
        "languages": list(LANGUAGES.keys()),
        "current": session.get("language", "en")
    })

@app.route("/api/language/<lang>", methods=["POST"])
def set_language(lang):
    if lang in LANGUAGES:
        session["language"] = lang
        return jsonify({"success": True, "language": lang})
    return jsonify({"error": "Invalid language"}), 400

@app.route("/api/translations", methods=["GET"])
def get_translations():
    lang = session.get("language", "en")
    return jsonify({"translations": LANGUAGES.get(lang, LANGUAGES['en'])})

# ---------- SKILLS WITH TRANSLATIONS ----------
@app.route("/api/skills", methods=["GET"])
def get_skills():
    lang = session.get("language", "en")
    return jsonify({
        "skills": AVAILABLE_SKILLS[lang],
        "skills_en": AVAILABLE_SKILLS['en'],
        "skills_kn": AVAILABLE_SKILLS['kn'],
        "current_language": lang
    })

# ---------- CONNECTION CHECK ----------
@app.route("/api/health", methods=["GET"])
def health_check():
    return jsonify({
        "status": "healthy",
        "timestamp": time.time(),
        "session_active": "user_id" in session
    })

# ---------- PAGES ----------
@app.route("/")
def home():
    return send_file(os.path.join(BASE_DIR, "index.html"))

@app.route("/dashboard")
def dashboard():
    return send_file(os.path.join(BASE_DIR, "dashboard.html"))

# ---------- AUTH ----------
@app.route("/api/register", methods=["POST"])
def register():
    data = request.json
    
    if not data:
        return jsonify({"error": "No data"}), 400
    
    required = ["username", "email", "password", "address", "skills"]
    for field in required:
        if not data.get(field):
            return jsonify({"error": f"Missing {field}"}), 400
    
    skills = data.get("skills", [])
    if not isinstance(skills, list) or len(skills) != 5:
        return jsonify({"error": "Please select exactly 5 skills"}), 400
    
    for skill in skills:
        if skill not in AVAILABLE_SKILLS['en']:
            return jsonify({"error": f"Invalid skill: {skill}"}), 400

    db = load_db()
    
    if any(u["email"] == data["email"] for u in db["users"]):
        return jsonify({"error": "Email already exists"}), 400

    photo_filename = None
    if data.get("photo"):
        photo_filename = save_photo(data["username"], data["photo"])
    
    new_user = {
        "id": str(uuid.uuid4()),
        "username": data["username"],
        "email": data["email"],
        "password": data["password"],
        "address": data["address"],
        "skills": skills,
        "photo": photo_filename,
        "credits": 3,
        "helps_given": 0,
        "helps_received": 0,
        "rating": 5.0,
        "total_transactions": 0,
        "created_at": datetime.now().isoformat(),
        "last_seen": time.time(),
        "language": data.get("language", "en")
    }
    
    db["users"].append(new_user)
    save_db(db)
    
    session["user_id"] = new_user["id"]
    session["username"] = new_user["username"]
    session["language"] = new_user["language"]
    
    update_online_status(new_user["id"], True)
    
    return jsonify({
        "success": True, 
        "user": {
            "id": new_user["id"],
            "username": new_user["username"],
            "email": new_user["email"],
            "address": new_user["address"],
            "skills": new_user["skills"],
            "photo": new_user["photo"],
            "credits": new_user["credits"],
            "rating": new_user["rating"],
            "language": new_user["language"]
        }
    })

@app.route("/api/login", methods=["POST"])
def login():
    data = request.json
    
    if not data or "email" not in data or "password" not in data:
        return jsonify({"error": "Need email and password"}), 400
    
    db = load_db()
    
    for user in db["users"]:
        if user["email"] == data["email"] and user["password"] == data["password"]:
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            session["language"] = user.get("language", "en")
            
            user["last_seen"] = time.time()
            save_db(db)
            update_online_status(user["id"], True)
            
            return jsonify({
                "success": True,
                "user": {
                    "id": user["id"],
                    "username": user["username"],
                    "email": user["email"],
                    "address": user["address"],
                    "skills": user["skills"],
                    "photo": user.get("photo"),
                    "credits": user["credits"],
                    "rating": user["rating"],
                    "language": user.get("language", "en")
                }
            })
    
    return jsonify({"error": "Wrong email or password"}), 401

@app.route("/api/logout", methods=["POST"])
def logout():
    if "user_id" in session:
        update_online_status(session["user_id"], False)
    session.clear()
    return jsonify({"success": True})

@app.route("/api/current_user", methods=["GET"])
def current_user():
    if "user_id" not in session:
        return jsonify({"user": None})
    
    update_online_status(session["user_id"], True)
    
    db = load_db()
    for user in db["users"]:
        if user["id"] == session["user_id"]:
            user["last_seen"] = time.time()
            save_db(db)
            
            return jsonify({
                "user": {
                    "id": user["id"],
                    "username": user["username"],
                    "email": user["email"],
                    "address": user["address"],
                    "skills": user["skills"],
                    "photo": user.get("photo"),
                    "credits": user["credits"],
                    "rating": user["rating"],
                    "language": user.get("language", "en"),
                    "helps_given": user.get("helps_given", 0),
                    "helps_received": user.get("helps_received", 0),
                    "total_transactions": user.get("total_transactions", 0)
                }
            })
    
    return jsonify({"user": None})

# ---------- USERS & PROFILES ----------
@app.route("/api/users", methods=["GET"])
def list_users():
    if "user_id" not in session:
        return jsonify({"error": "Login required"}), 401
    
    db = load_db()
    online_users = get_online_users()
    current_lang = session.get("language", "en")
    
    users_list = []
    for user in db["users"]:
        if user["id"] == session["user_id"]:
            continue
        
        displayed_skills = user["skills"]
        if current_lang == "kn":
            displayed_skills = []
            for skill in user["skills"]:
                if skill in AVAILABLE_SKILLS['en']:
                    idx = AVAILABLE_SKILLS['en'].index(skill)
                    displayed_skills.append(AVAILABLE_SKILLS['kn'][idx])
                else:
                    displayed_skills.append(skill)
        
        users_list.append({
            "id": user["id"],
            "username": user["username"],
            "address": user["address"],
            "skills": displayed_skills,
            "skills_en": user["skills"],
            "photo": user.get("photo"),
            "rating": user["rating"],
            "helps_given": user.get("helps_given", 0),
            "helps_received": user.get("helps_received", 0),
            "total_transactions": user.get("total_transactions", 0),
            "is_online": user["id"] in online_users
        })
    
    return jsonify({"users": users_list})

@app.route("/api/users/<user_id>", methods=["GET"])
def get_user_profile(user_id):
    if "user_id" not in session:
        return jsonify({"error": "Login required"}), 401
    
    db = load_db()
    online_users = get_online_users()
    current_lang = session.get("language", "en")
    
    for user in db["users"]:
        if user["id"] == user_id:
            displayed_skills = user["skills"]
            if current_lang == "kn":
                displayed_skills = []
                for skill in user["skills"]:
                    if skill in AVAILABLE_SKILLS['en']:
                        idx = AVAILABLE_SKILLS['en'].index(skill)
                        displayed_skills.append(AVAILABLE_SKILLS['kn'][idx])
                    else:
                        displayed_skills.append(skill)
            
            return jsonify({
                "user": {
                    "id": user["id"],
                    "username": user["username"],
                    "address": user["address"],
                    "skills": displayed_skills,
                    "skills_en": user["skills"],
                    "photo": user.get("photo"),
                    "rating": user["rating"],
                    "credits": user["credits"],
                    "helps_given": user.get("helps_given", 0),
                    "helps_received": user.get("helps_received", 0),
                    "total_transactions": user.get("total_transactions", 0),
                    "created_at": user.get("created_at", ""),
                    "is_online": user["id"] in online_users
                }
            })
    
    return jsonify({"error": "User not found"}), 404

@app.route("/api/online_users", methods=["GET"])
def online_users():
    if "user_id" not in session:
        return jsonify({"online_count": 0, "users": []})
    
    online_user_ids = get_online_users()
    db = load_db()
    
    online_list = []
    for user in db["users"]:
        if user["id"] in online_user_ids and user["id"] != session["user_id"]:
            online_list.append({
                "id": user["id"],
                "username": user["username"],
                "skills": user["skills"][:3],
                "photo": user.get("photo")
            })
    
    return jsonify({
        "online_count": len(online_list),
        "users": online_list
    })

# ---------- REQUESTS WITH TRANSLATION ----------
@app.route("/api/requests", methods=["GET"])
def list_requests():
    db = load_db()
    current_lang = session.get("language", "en")
    
    user_credits = None
    user_skills = []
    if "user_id" in session:
        for user in db["users"]:
            if user["id"] == session["user_id"]:
                user_credits = user["credits"]
                user_skills = user.get("skills", [])
                break
    
    categorized_requests = {}
    all_requests = db["requests"][::-1]
    
    # Create translated versions of all requests
    translated_requests = []
    for req in all_requests:
        req_copy = req.copy()
        category = req.get("category", "General")
        
        # Translate category
        display_category = category
        if current_lang == "kn" and category in AVAILABLE_SKILLS['en']:
            idx = AVAILABLE_SKILLS['en'].index(category)
            display_category = AVAILABLE_SKILLS['kn'][idx]
        
        # Translate status
        status_text = req.get("status", "open")
        if current_lang == "kn":
            if status_text == "open":
                status_text = "ತೆರೆದಿದೆ"
            elif status_text == "offer_received":
                status_text = "ಆಫರ್ ಸ್ವೀಕರಿಸಲಾಗಿದೆ"
            elif status_text == "completed":
                status_text = "ಪೂರ್ಣಗೊಂಡಿದೆ"
        
        req_copy["display_category"] = display_category
        req_copy["display_status"] = status_text
        
        # Translate completion message if exists
        if req.get("completion_message") and current_lang == "kn":
            # Simple translation for completion message
            if "Help accepted from" in req["completion_message"]:
                parts = req["completion_message"].split(" from ")
                if len(parts) > 1:
                    req_copy["completion_message"] = f"ಸಹಾಯ ಸ್ವೀಕರಿಸಲಾಗಿದೆ {parts[1]}"
        
        translated_requests.append(req_copy)
        
        # For categorization (using original category)
        if category not in categorized_requests:
            categorized_requests[category] = []
        categorized_requests[category].append(req_copy)
    
    return jsonify({
        "categorized_requests": categorized_requests,
        "all_requests": translated_requests,
        "user_credits": user_credits,
        "user_skills": user_skills,
        "current_language": current_lang,
        "skill_translations": {
            "en": AVAILABLE_SKILLS['en'],
            "kn": AVAILABLE_SKILLS['kn']
        }
    })

@app.route("/api/requests", methods=["POST"])
def create_request():
    if "user_id" not in session:
        return jsonify({"error": "Please login first"}), 401
    
    data = request.json
    
    if not data or not data.get("title") or not data.get("description"):
        return jsonify({"error": "Need title and description"}), 400
    
    db = load_db()
    
    user = None
    for u in db["users"]:
        if u["id"] == session["user_id"]:
            user = u
            break
    
    if not user:
        return jsonify({"error": "User not found"}), 404
    
    if user["credits"] < 1:
        return jsonify({"error": "You need at least 1 credit to create a request. Help someone first to earn credits!"}), 400
    
    new_request = {
        "id": str(uuid.uuid4()),
        "title": data["title"],
        "description": data["description"],
        "category": data.get("category", "General"),
        "created_by_id": user["id"],
        "created_by": user["username"],
        "created_by_photo": user.get("photo"),
        "address": user["address"],
        "status": "open",
        "offers": [],
        "completion_message": "",
        "created_at": datetime.now().isoformat(),
        "skill_match": []
    }
    
    category = data.get("category", "General")
    for u in db["users"]:
        if u["id"] != user["id"] and category in u.get("skills", []):
            new_request["skill_match"].append(u["id"])
    
    user["credits"] -= 1
    user["helps_received"] = user.get("helps_received", 0) + 1
    
    db["requests"].append(new_request)
    save_db(db)
    
    return jsonify({
        "success": True, 
        "credits_left": user["credits"],
        "request_id": new_request["id"]
    })

# ---------- OFFERS ----------
@app.route("/api/requests/<request_id>/offer", methods=["POST"])
def offer_help(request_id):
    if "user_id" not in session:
        return jsonify({"error": "Please login first"}), 401
    
    db = load_db()
    
    user = None
    for u in db["users"]:
        if u["id"] == session["user_id"]:
            user = u
            break
    
    if not user:
        return jsonify({"error": "User not found"}), 404
    
    request_found = None
    for req in db["requests"]:
        if req["id"] == request_id:
            request_found = req
            break
    
    if not request_found:
        return jsonify({"error": "Request not found"}), 404
    
    if request_found["created_by_id"] == user["id"]:
        return jsonify({"error": "Cannot offer help to your own request"}), 400
    
    request_category = request_found.get("category", "General")
    if request_category not in user.get("skills", []):
        return jsonify({"error": f"You haven't listed '{request_category}' as one of your skills"}), 400
    
    for offer in request_found["offers"]:
        if offer["user_id"] == user["id"]:
            return jsonify({"error": "Already offered help"}), 400
    
    data = request.json or {}
    
    new_offer = {
        "id": str(uuid.uuid4()),
        "user_id": user["id"],
        "username": user["username"],
        "user_photo": user.get("photo"),
        "address": user["address"],
        "message": data.get("message", "I can help with this!"),
        "status": "pending",
        "created_at": datetime.now().isoformat(),
        "user_rating": user.get("rating", 5.0)
    }
    
    request_found["offers"].append(new_offer)
    request_found["status"] = "offer_received"
    user["helps_given"] = user.get("helps_given", 0) + 1
    
    save_db(db)
    
    return jsonify({"success": True})

@app.route("/api/requests/<request_id>/accept/<offer_id>", methods=["POST"])
def accept_offer(request_id, offer_id):
    if "user_id" not in session:
        return jsonify({"error": "Please login first"}), 401
    
    db = load_db()
    
    request_found = None
    for req in db["requests"]:
        if req["id"] == request_id:
            request_found = req
            break
    
    if not request_found:
        return jsonify({"error": "Request not found"}), 404
    
    if request_found["created_by_id"] != session["user_id"]:
        return jsonify({"error": "Not your request"}), 403
    
    for offer in request_found["offers"]:
        if offer["id"] == offer_id:
            for o in request_found["offers"]:
                o["status"] = "rejected"
            
            offer["status"] = "accepted"
            request_found["status"] = "completed"
            
            # Create bilingual completion message
            current_lang = session.get("language", "en")
            if current_lang == "kn":
                request_found["completion_message"] = f"ಸಹಾಯ ಸ್ವೀಕರಿಸಲಾಗಿದೆ {offer['username']} ({offer['address']})! 🎉"
            else:
                request_found["completion_message"] = f"Help accepted from {offer['username']} ({offer['address']})! 🎉"
            
            for helper in db["users"]:
                if helper["id"] == offer["user_id"]:
                    helper["credits"] = helper.get("credits", 0) + 1
                    helper["total_transactions"] = helper.get("total_transactions", 0) + 1
                    break
            
            for creator in db["users"]:
                if creator["id"] == session["user_id"]:
                    creator["total_transactions"] = creator.get("total_transactions", 0) + 1
                    break
            
            save_db(db)
            return jsonify({"success": True})
    
    return jsonify({"error": "Offer not found"}), 404

# ---------- NOTIFICATIONS ----------
@app.route("/api/notifications", methods=["GET"])
def notifications():
    if "user_id" not in session:
        return jsonify({"notifications": []})
    
    db = load_db()
    user_id = session["user_id"]
    current_lang = session.get("language", "en")
    
    notes = []
    for req in db["requests"]:
        if req["created_by_id"] == user_id and req["completion_message"]:
            notes.append(req["completion_message"])
    
    for req in db["requests"]:
        if req["status"] == "open" and user_id in req.get("skill_match", []):
            category = req['category']
            if current_lang == "kn" and category in AVAILABLE_SKILLS['en']:
                idx = AVAILABLE_SKILLS['en'].index(category)
                category = AVAILABLE_SKILLS['kn'][idx]
            
            if current_lang == "kn":
                notes.append(f"📢 '{category}' ನಲ್ಲಿ ಹೊಸ ವಿನಂತಿ ನಿಮ್ಮ ಕೌಶಲ್ಯಗಳಿಗೆ ಹೊಂದಿಕೆಯಾಗುತ್ತದೆ: {req['title']}")
            else:
                notes.append(f"📢 New request in '{category}' matches your skills: {req['title']}")
    
    return jsonify({"notifications": notes})

# ---------- PHOTO UPLOAD ----------
@app.route("/api/upload_photo", methods=["POST"])
def upload_photo():
    if "user_id" not in session:
        return jsonify({"error": "Login required"}), 401
    
    data = request.json
    if not data or not data.get("photo"):
        return jsonify({"error": "No photo data"}), 400
    
    db = load_db()
    
    for user in db["users"]:
        if user["id"] == session["user_id"]:
            photo_filename = save_photo(session["user_id"], data["photo"])
            
            if user.get("photo"):
                old_photo_path = os.path.join(PHOTOS_DIR, user["photo"])
                if os.path.exists(old_photo_path):
                    try:
                        os.remove(old_photo_path)
                    except:
                        pass
            
            user["photo"] = photo_filename
            save_db(db)
            
            return jsonify({"success": True, "photo": photo_filename})
    
    return jsonify({"error": "User not found"}), 404

@app.route("/api/photo/<filename>", methods=["GET"])
def get_photo(filename):
    try:
        filepath = os.path.join(PHOTOS_DIR, filename)
        if os.path.exists(filepath):
            return send_file(filepath)
        else:
            return jsonify({"error": "Photo not found"}), 404
    except:
        return jsonify({"error": "Photo not found"}), 404

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    print("=" * 50)
    print("✅ SkillSwap v4.0 is running!")
    print(f"🌐 Port: {port}")
    print(f"📁 Uploads folder: {PHOTOS_DIR}")
    print("🎁 NEW USERS GET 3 FREE CREDITS!")
    print("🌍 Full Bilingual Support: English & Kannada")
    print("📸 Photo Upload & Enlarged View Feature")
    print("🔄 Requests now translate to Kannada!")
    print("=" * 50)
    app.run(host="0.0.0.0", port=port, debug=False)