from flask import Flask, request, jsonify, session, render_template_string
from flask_cors import CORS
from uuid import uuid4

app = Flask(__name__)
app.secret_key = 'your_secret_key'
CORS(app)

# In-memory store for sessions (for demo purposes)
sessions = {}

@app.route('/')
def index():
    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>5 Whys Analysis</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 40px; }
            #qa { margin-top: 30px; }
            .why { margin-bottom: 10px; }
            .root-cause { color: green; font-weight: bold; }
        </style>
    </head>
    <body>
        <h2>5 Whys Root Cause Analysis</h2>
        <div id="start-section">
            <label>Describe the problem:</label>
            <input type="text" id="problem" size="60">
            <button onclick="startAnalysis()">Start</button>
        </div>
        <div id="qa" style="display:none;">
            <div id="whys"></div>
            <div id="question-section">
                <label id="question-label"></label><br>
                <input type="text" id="answer" size="60">
                <button onclick="submitAnswer()">Submit</button>
            </div>
        </div>
        <div id="result"></div>
        <script>
            let sessionId = null;
            let whys = [];

            function startAnalysis() {
                const problem = document.getElementById('problem').value;
                if (!problem) {
                    alert('Please enter a problem statement.');
                    return;
                }
                fetch('/start', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ problem })
                })
                .then(res => res.json())
                .then(data => {
                    if (data.error) {
                        alert(data.error);
                        return;
                    }
                    sessionId = data.session_id;
                    whys = [];
                    document.getElementById('start-section').style.display = 'none';
                    document.getElementById('qa').style.display = 'block';
                    document.getElementById('result').innerHTML = '';
                    document.getElementById('question-label').innerText = data.question;
                    document.getElementById('answer').value = '';
                    document.getElementById('whys').innerHTML = '';
                });
            }

            function submitAnswer() {
                const answer = document.getElementById('answer').value;
                if (!answer) {
                    alert('Please enter your answer.');
                    return;
                }
                fetch('/answer', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ session_id: sessionId, answer })
                })
                .then(res => res.json())
                .then(data => {
                    if (data.error) {
                        alert(data.error);
                        return;
                    }
                    if (data.root_cause) {
                        document.getElementById('qa').style.display = 'none';
                        let html = '<div class="root-cause">Root Cause: ' + data.root_cause + '</div>';
                        html += '<h4>Analysis:</h4><ol>';
                        data.analysis.forEach(item => {
                            html += '<li><b>' + item.question + '</b><br>Answer: ' + item.answer + '</li>';
                        });
                        html += '</ol>';
                        document.getElementById('result').innerHTML = html;
                        document.getElementById('start-section').style.display = 'block';
                        document.getElementById('problem').value = '';
                    } else {
                        whys.push({question: document.getElementById('question-label').innerText, answer: answer});
                        let html = '';
                        whys.forEach((item, idx) => {
                            html += '<div class="why"><b>Q' + (idx+1) + ':</b> ' + item.question + '<br><b>A:</b> ' + item.answer + '</div>';
                        });
                        document.getElementById('whys').innerHTML = html;
                        document.getElementById('question-label').innerText = data.question;
                        document.getElementById('answer').value = '';
                    }
                });
            }
        </script>
    </body>
    </html>
    """)

@app.route('/start', methods=['POST'])
def start_analysis():
    session_id = str(uuid4())
    data = request.json
    problem = data.get('problem')
    if not problem:
        return jsonify({'error': 'Problem statement required'}), 400
    sessions[session_id] = {
        'problem': problem,
        'whys': [],
        'current_question': f"Why does this happen: {problem}?"
    }
    return jsonify({'session_id': session_id, 'question': sessions[session_id]['current_question']}), 200

@app.route('/answer', methods=['POST'])
def answer_why():
    data = request.json
    session_id = data.get('session_id')
    answer = data.get('answer')
    if not session_id or session_id not in sessions:
        return jsonify({'error': 'Invalid session'}), 400
    if not answer:
        return jsonify({'error': 'Answer required'}), 400

    session_data = sessions[session_id]
    session_data['whys'].append({'question': session_data['current_question'], 'answer': answer})

    if len(session_data['whys']) >= 5:
        root_cause = answer
        del sessions[session_id]
        return jsonify({'message': 'Root cause identified', 'root_cause': root_cause, 'analysis': session_data['whys']}), 200
    else:
        session_data['current_question'] = f"Why does this happen: {answer}?"
        return jsonify({'question': session_data['current_question'], 'progress': len(session_data['whys'])}), 200

if __name__ == '__main__':
    app.run(debug=True, port = 5053)