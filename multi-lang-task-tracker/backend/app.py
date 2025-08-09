from flask import Flask, jsonify

app = Flask(__name__)

@app.route("/tasks")
def get_tasks():
    return jsonify([{"id": 1, "title": "Test Task"}])

def helper_example(a, b):
    """Example helper function"""
    return a + b

if __name__ == "__main__":
    app.run(port=5000, debug=True)
