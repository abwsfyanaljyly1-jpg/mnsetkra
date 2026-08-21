from flask import Flask, render_template_string, request, jsonify
import sqlite3

app = Flask(__name__)

def init_db():
    conn = sqlite3.connect('reports.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            report_number TEXT UNIQUE NOT NULL,
            patient_name TEXT NOT NULL,
            report_date TEXT NOT NULL,
            status TEXT NOT NULL,
            details TEXT NOT NULL
        )
    ''')
    # إضافة تقرير تجريبي للاختبار
    cursor.execute('''
        INSERT OR IGNORE INTO reports (report_number, patient_name, report_date, status, details)
        VALUES ('REP-12345', 'أحمد محمد', '2026-08-01', 'سليم ومصادق عليه', 'تقرير طبي خلو من الأمراض المعدية')
    ''')
    conn.commit()
    conn.close()

# واجهة المستخدم البسيطة (HTML)
html_template = '''
<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
    <meta charset="UTF-8">
    <title>منصة التحقق من التقارير</title>
    <style>
        body { font-family: Tahoma, sans-serif; background-color: #f4f4f9; padding: 50px; text-align: center; }
        .box { background: white; padding: 30px; border-radius: 8px; width: 400px; margin: auto; box-shadow: 0px 0px 10px rgba(0,0,0,0.1); }
        input { width: 80%; padding: 10px; margin: 10px 0; border: 1px solid #ccc; border-radius: 4px; }
        button { background: #28a745; color: white; border: none; padding: 10px 20px; border-radius: 4px; cursor: pointer; }
        button:hover { background: #218838; }
        .result { margin-top: 20px; padding: 15px; border-radius: 4px; }
        .success { background: #d4edda; color: #155724; }
        .error { background: #f8d7da; color: #721c24; }
    </style>
</head>
<body>
    <div class="box">
        <h2>التحقق من صحة التقرير</h2>
        <input type="text" id="report_num" placeholder="أدخل رقم التقرير (مثل: REP-12345)">
        <br>
        <button onclick="checkReport()">تحقق الآن</button>
        <div id="result" class="result" style="display:none;"></div>
    </div>

    <script>
        async function checkReport() {
            let num = document.getElementById('report_num').value;
            let resDiv = document.getElementById('result');
            if(!num) { alert('الرجاء إدخال رقم التقرير'); return; }
            
            let response = await fetch('/api/verify', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({report_number: num})
            });
            let data = await response.json();
            
            resDiv.style.display = 'block';
            if(data.status === 'success') {
                resDiv.className = 'result success';
                resDiv.innerHTML = `<strong>التقرير صحيح ومرخص!</strong><br>المريض: ${data.data.patient_name}<br>التاريخ: ${data.data.report_date}<br>الحالة: ${data.data.status}`;
            } else {
                resDiv.className = 'result error';
                resDiv.innerHTML = `<strong>عذراً!</strong> ${data.message}`;
            }
        }
    </script>
</body>
</html>
'''

@app.route('/')
def home():
    return render_template_string(html_template)

@app.route('/api/verify', methods=['POST'])
def verify():
    content = request.json
    rep_num = content.get('report_number')
    
    conn = sqlite3.connect('reports.db')
    cursor = conn.cursor()
    cursor.execute('SELECT patient_name, report_date, status, details FROM reports WHERE report_number = ?', (rep_num,))
    row = cursor.fetchone()
    conn.close()
    
    if row:
        return jsonify({
            'status': 'success',
            'data': {
                'patient_name': row[0],
                'report_date': row[1],
                'status': row[2],
                'details': row[3]
            }
        })
    else:
        return jsonify({'status': 'error', 'message': 'رقم التقرير غير موجود أو غير مدعوم.'}), 404

if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)
