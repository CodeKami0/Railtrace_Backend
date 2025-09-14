
import os
import uuid
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import qrcode
from pymongo import MongoClient
from dotenv import load_dotenv
# from aptos_sdk.client import RestClient
# from aptos_sdk.account import Account
# from aptos_sdk.bcs import Serializer

# Load environment variables from .env file
load_dotenv()

# Get the absolute path of the directory containing this file
APP_ROOT = os.path.dirname(os.path.abspath(__file__))
# The template and static folders are relative to the app's root path (APP_ROOT)
app = Flask(__name__, template_folder='templates', static_folder='static')
CORS(app)

# --- Placeholders for your credentials and configurations ---
# MongoDB Configuration
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
DB_NAME = "my_database"
COLLECTION_NAME = "my_collection"

# Aptos Blockchain Configuration
# Replace with your actual Aptos node URL
APTOS_NODE_URL = os.getenv("APTOS_NODE_URL", "https://fullnode.devnet.aptoslabs.com/v1")
# Replace with your Aptos private key
APTOS_PRIVATE_KEY = os.getenv("APTOS_PRIVATE_KEY")
# Replace with the address of your deployed smart contract
MODULE_ADDRESS = os.getenv("MODULE_ADDRESS")


# --- Initialize Clients ---
# MongoDB Client
try:
    client = MongoClient(MONGO_URI)
    db = client[DB_NAME]
    collection = db[COLLECTION_NAME]
    print("Connected to MongoDB.")
except Exception as e:
    print(f"Error connecting to MongoDB: {e}")
    client = None

# Aptos REST Client (uncomment when ready)
# try:
#     rest_client = RestClient(APTOS_NODE_URL)
#     print("Connected to Aptos Node.")
# except Exception as e:
#     print(f"Error connecting to Aptos Node: {e}")
#     rest_client = None


# --- Helper Functions ---

def generate_qr_code(uid):
    """Generates a QR code for the given UID and saves it as a file."""
    qr_code_dir = os.path.join(APP_ROOT, 'static', 'qrcodes')
    if not os.path.exists(qr_code_dir):
        os.makedirs(qr_code_dir)
    
    img = qrcode.make(uid)
    # The path returned is for the URL, relative to the static folder
    qr_code_path_for_url = f"qrcodes/{uid}.png"
    # The path to save the file is an absolute path
    qr_code_save_path = os.path.join(qr_code_dir, f"{uid}.png")
    img.save(qr_code_save_path)
    # We return the URL path, which will be appended to '/static/'
    return f"static/{qr_code_path_for_url}"

def store_on_aptos_blockchain(uid):
    """
    Placeholder function to store the UID on the Aptos blockchain.
    This function will need to be implemented with your smart contract details.
    """
    print(f"--- Pretending to store UID on Aptos Blockchain ---")
    print(f"UID: {uid}")
    return True

def is_uid_on_blockchain(uid):
    """
    Placeholder function to verify if the UID exists on the Aptos blockchain.
    You'll need to implement a way to query your smart contract for the UID.
    """
    print(f"--- Pretending to check UID on Aptos Blockchain ---")
    print(f"UID: {uid}")
    return True


# --- API Routes ---

@app.route('/api/submit', methods=['POST'])
def submit_data():
    data = request.json
    if not data:
        return jsonify({"error": "No data provided"}), 400

    uid = str(uuid.uuid4())

    if not store_on_aptos_blockchain(uid):
         return jsonify({"error": "Failed to store UID on the blockchain"}), 500

    if client:
        try:
            document = {"uid": uid, "data": data}
            collection.insert_one(document)
            print(f"Stored document in MongoDB with UID: {uid}")
        except Exception as e:
            print(f"Error storing data in MongoDB: {e}")
            return jsonify({"error": "Failed to store data in the database"}), 500
    else:
        print("MongoDB not connected. Skipping database insertion.")

    qr_code_path = generate_qr_code(uid)
    qr_code_url = request.host_url + qr_code_path

    return jsonify({
        "message": "Data received successfully",
        "uid": uid,
        "qr_code_url": qr_code_url
    })

@app.route('/api/verify/<string:uid>', methods=['GET'])
def verify_uid(uid):
    if not uid:
        return jsonify({"error": "No UID provided"}), 400

    if not is_uid_on_blockchain(uid):
        return jsonify({"error": "UID not found on the blockchain"}), 404

    if client:
        try:
            document = collection.find_one({"uid": uid})
            if document:
                del document["_id"]
                return jsonify(document["data"])
            else:
                return jsonify({"error": "UID not found in the database"}), 404
        except Exception as e:
            print(f"Error retrieving data from MongoDB: {e}")
            return jsonify({"error": "Failed to retrieve data from the database"}), 500
    else:
        print("MongoDB not connected. Skipping database check.")
        return jsonify({"error": "Database not connected"}), 500

@app.route('/')
def index():
    """Serves the main HTML page."""
    return render_template("index.html")

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=8080)
