"""Flask web app for name verification."""

from flask import Flask, render_template, request, jsonify
import generator
import verifier
import state

app = Flask(__name__)


@app.route("/")
def index():
    return render_template("index.html", current_target=state.get_target_name())


@app.route("/generate", methods=["POST"])
def generate_name():
    data = request.get_json()
    prompt = data.get("prompt", "").strip()
    
    if not prompt:
        return jsonify({"success": False, "error": "Please provide a prompt."}), 400
    
    try:
        name = generator.generate_and_get_name(prompt)
        return jsonify({
            "success": True,
            "target_name": name,
            "message": f"Generated: {name}"
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/verify", methods=["POST"])
def verify_name():
    data = request.get_json()
    candidate = data.get("candidate_name", "").strip()
    
    if not candidate:
        return jsonify({"success": False, "error": "Please provide a candidate name."}), 400
    
    try:
        result = verifier.verify_name(candidate)
        return jsonify({
            "success": True,
            "match": result.match,
            "confidence": round(result.confidence, 4),
            "confidence_percent": f"{result.confidence:.1%}",
            "reason": result.reason,
            "target_name": result.target_name,
            "candidate_name": result.candidate_name
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/status")
def status():
    target = state.get_target_name()
    return jsonify({"has_target": target is not None, "target_name": target})


@app.route("/clear", methods=["POST"])
def clear_target():
    state.clear_target_name()
    return jsonify({"success": True, "message": "Cleared."})


if __name__ == "__main__":
    print("Name Verification App - http://localhost:5000")
    app.run(debug=True, port=5000)
