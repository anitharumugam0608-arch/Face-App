from flask import Flask, render_template, request, jsonify
import numpy as np
import json
import os
import base64
import cv2

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_FILE = os.path.join(BASE_DIR, "embeddings.json")
THRESHOLD = 0.6
MODEL_NAME = os.getenv("DEEPFACE_MODEL", "SFace")
DETECTOR_BACKEND = os.getenv("DEEPFACE_DETECTOR", "opencv")


def represent_face(face_img):
    # Import DeepFace lazily so the app can boot and bind the HTTP port first.
    from deepface import DeepFace

    return DeepFace.represent(
        img_path=face_img,
        enforce_detection=False,
        model_name=MODEL_NAME,
        detector_backend=DETECTOR_BACKEND,
    )[0]["embedding"]

# ---------------- LOAD DATABASE ----------------
if os.path.exists(DB_FILE):
    with open(DB_FILE, "r") as f:
        database = json.load(f)
else:
    database = {}

# ---------------- COSINE ----------------
def cosine(a, b):
    a = np.array(a)
    b = np.array(b)
    if a.shape != b.shape:
        return -1.0
    return np.dot(a, b) / (np.linalg.norm(a)*np.linalg.norm(b))

# ---------------- HOME ----------------
@app.route("/")
def home():
    return render_template("index.html")

# ---------------- IMAGE DECODER ----------------
def decode_image(img_data):
    try:
        if "," in img_data:
            img_data = img_data.split(",", 1)[1]
        img_bytes = base64.b64decode(img_data)
        np_arr = np.frombuffer(img_bytes, np.uint8)
        img = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
        return img
    except Exception:
        return None

# ---------------- REGISTER ----------------
@app.route("/register", methods=["POST"])
def register():
    global database
    try:
        data = request.get_json(silent=True) or {}
        name = str(data.get("name", "")).strip()
        uid = str(data.get("uid", "")).strip()
        image_data = data.get("image", "")

        if not name or not uid or not image_data:
            return jsonify({"status": "error", "message": "Missing name, uid, or image"}), 400

        img = decode_image(image_data)
        if img is None:
            return jsonify({"status": "error", "message": "Invalid image data"}), 400

        h, w, _ = img.shape
        face = img[0:int(h/2), :]

        emb = represent_face(face)

        database[f"{name}_{uid}"] = [emb]

        with open(DB_FILE, "w") as f:
            json.dump(database, f)

        return jsonify({"status": "registered"})
    except Exception as e:
        return jsonify({"status": "error", "message": f"Registration failed: {str(e)}"}), 500

# ---------------- RECOGNIZE ----------------
@app.route("/recognize", methods=["POST"])
def recognize():
    try:
        data = request.get_json(silent=True) or {}
        image_data = data.get("image", "")

        if not image_data:
            return jsonify({"status": "error", "message": "Missing image"}), 400

        if not database:
            return jsonify({"status": "unknown"})

        img = decode_image(image_data)
        if img is None:
            return jsonify({"status": "error", "message": "Invalid image data"}), 400

        h, w, _ = img.shape
        face = img[0:int(h/2), :]

        emb_live = represent_face(face)

        best_name = "Unknown"
        best_score = 0

        for person, emb_list in database.items():
            for db_emb in emb_list:
                score = cosine(emb_live, db_emb)

                if score > best_score:
                    best_score = score
                    best_name = person

        if best_score > THRESHOLD:
            name_uid = best_name.rsplit("_", 1)
            if len(name_uid) != 2:
                return jsonify({"status": "error", "message": "Invalid stored identity format"}), 500

            name, uid = name_uid
            return jsonify({
                "status": "success",
                "name": name,
                "uid": uid,
                "confidence": round(float(best_score) * 100, 2)
            })

        return jsonify({"status": "unknown"})
    except Exception as e:
        return jsonify({"status": "error", "message": f"Recognition failed: {str(e)}"}), 500


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})

# ---------------- RUN ----------------
if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))
    debug = os.getenv("FLASK_DEBUG", "false").lower() == "true"
    app.run(host="0.0.0.0", port=port, debug=debug)