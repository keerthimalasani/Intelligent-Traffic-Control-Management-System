from flask import Flask, render_template_string, request, jsonify

app = Flask(__name__)

violation_records = []

DASHBOARD_HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Intelligent Traffic Controller Local Dashboard</title>
    <style>
        body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; margin: 40px; background-color: #f8fafc; color: #1e293b; }
        h1 { color: #1e3a8a; font-size: 32px; margin-bottom: 5px; font-weight: 700; }
        .sub-header { color: #64748b; font-size: 16px; margin-bottom: 30px; border-bottom: 2px solid #e2e8f0; padding-bottom: 15px; }
        .violation-card { background: white; border-radius: 12px; box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.05); border-left: 8px solid #ef4444; padding: 25px; margin-bottom: 25px; }
        .card-header { display: flex; justify-content: space-between; align-items: center; border-bottom: 2px solid #f1f5f9; padding-bottom: 15px; margin-bottom: 15px; }
        .plate-badge { background: #ef4444; color: white; padding: 6px 20px; border-radius: 6px; font-weight: bold; font-size: 18px; }
        .speed-badge { background: #fee2e2; color: #ef4444; padding: 6px 12px; border-radius: 6px; font-weight: bold; font-size: 16px; }
        .fine-badge { background: #fef08a; color: #854d0e; padding: 6px 16px; border-radius: 6px; font-weight: bold; font-size: 16px; border: 1px solid #eab308; }
        .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin-bottom: 20px; }
        .section-box { background: #f8fafc; padding: 15px; border-radius: 8px; border: 1px solid #e2e8f0; }
        .section-title { font-weight: 700; color: #334155; margin-bottom: 8px; text-transform: uppercase; font-size: 13px; }
        .data-item { margin-bottom: 6px; font-size: 15px; }
        .data-value { color: #0f172a; font-weight: 600; }
        .report-box { background: #fff7ed; border: 1px solid #ffedd5; padding: 15px; border-radius: 8px; }
        .report-text { white-space: pre-wrap; font-family: inherit; font-size: 14px; color: #c2410c; line-height: 1.5; }
    </style>
    <script>setInterval(function() { window.location.reload(); }, 3000);</script>
</head>
<body>
    <h1>🚦 Intelligent Traffic Controller Local Dashboard</h1>
    <div class="sub-header">Live Localhost Link Feed: http://127.0.0.1:5000</div>
    {% for record in records[::-1] %}
    <div class="violation-card">
        <div class="card-header">
            <span class="plate-badge">💥 {{ record.license_plate }}</span>
            <span class="speed-badge">⚡ {{ record.speed_recorded }} KM/H</span>
            <span class="fine-badge">💰 FINE: ₹{{ record.fine_amount }}</span>
        </div>
        <div class="grid">
            <div class="section-box">
                <div class="section-title">Vehicle Information</div>
                <div class="data-item">Model: <span class="data-value">{{ record.vehicle_details.model }}</span></div>
            </div>
            <div class="section-box">
                <div class="section-title">Owner Profile</div>
                <div class="data-item">Name: <span class="data-value">{{ record.owner_details.name }}</span></div>
            </div>
        </div>
        <div class="report-box">
            <div class="section-title" style="color: #c2410c;">📝 AI Evaluation</div>
            <pre class="report-text">{{ record.ai_generated_report }}</pre>
        </div>
    </div>
    {% endfor %}
</body>
</html>
"""

@app.route('/')
def home():
    return render_template_string(DASHBOARD_HTML, records=violation_records)

@app.route('/v1/violations/submit', methods=['POST'])
def receive_violation():
    data = request.json
    if data:
        violation_records.append(data)
        return jsonify({"status": "success"}), 201
    return jsonify({"status": "error"}), 400

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=False)