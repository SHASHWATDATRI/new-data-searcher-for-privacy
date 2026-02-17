from flask import Flask, render_template_string, request
import os

app = Flask(__name__)

filem = {
    'reservations': r"C:\Users\MSII\OneDrive\Desktop\MYSQL\RESERVATION.SQL.sql",
    'reservation_guests': r"C:\Users\MSII\OneDrive\Desktop\MYSQL\reservation_guests.sql",
    'reservation_payments': r"C:\Users\MSII\OneDrive\Desktop\MYSQL\RESERVATION.SQL.sql",
    'reservation_rooms': r"C:\Users\MSII\OneDrive\Desktop\MYSQL\RESERVATION.SQL.sql",
    'reservation_daily_prices': r"C:\Users\MSII\OneDrive\Desktop\MYSQL\RESERVATION.SQL.sql"
}

def find_specific_data(tbl, search_id):
    result = []
    path = filem.get(tbl)
    
    if not path or not os.path.exists(path): 
        return result
        
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()
        statements = content.split(';')
        
        for stmt in statements:
            cln = stmt.strip()
            if "INSERT INTO" in cln.upper() and f"`{tbl}`" in cln:
                value = cln.upper().find("VALUES")
                if value != -1:
                    rdata = cln[value + 6:].strip().rstrip(';')
                    arow = rdata.split('),(')
                    
                    for r in arow:
                        crow = r.replace('(', '').replace(')', '').strip()
                        rdata = [item.strip().strip("'").strip('"') for item in crow.split(',')]
                        
                        if rdata and rdata[0] == str(search_id):
                            result.append(rdata)
                            
    return result

html = """
<!DOCTYPE html>
<html>
<head>
    <title>Hotel Data Finder</title>
    <style>
        body { font-family: 'Segoe UI', sans-serif; background: #f4f7f6; padding: 20px; }
        .search-container { background: white; padding: 20px; border-radius: 12px; box-shadow: 0 4px 15px rgba(0,0,0,0.1); max-width: 1000px; margin: auto; }
        .form-group { display: flex; gap: 10px; margin-bottom: 20px; }
        select, input { padding: 12px; border: 1px solid #ddd; border-radius: 6px; font-size: 14px; }
        select { flex: 1; }
        input { flex: 2; }
        button { padding: 12px 25px; background: #28a745; color: white; border: none; border-radius: 6px; cursor: pointer; font-weight: bold; }
        
        .table-wrapper { 
            width: 100%; 
            overflow-x: auto; 
            margin-top: 20px;
            border: 1px solid #eee;
        }
        
        table { width: 100%; border-collapse: collapse; min-width: 1000px; }
        th, td { border: 1px solid #eee; padding: 12px; text-align: left; white-space: nowrap; }
        th { background: #007bff; color: white; position: sticky; top: 0; }
        tr:nth-child(even) { background: #f9f9f9; }
        .no-data { text-align: center; padding: 20px; color: #666; }
    </style>
</head>
<body>
    <div class="search-container">
        <h2>Hotel Database</h2>
        <form method="GET" class="form-group">
            <select name="target_table" required>
                <option value="reservations" {% if selected_t == 'reservations' %}selected{% endif %}>Reservations</option>
                <option value="reservation_guests" {% if selected_t == 'reservation_guests' %}selected{% endif %}>Guests</option>
                <option value="reservation_payments" {% if selected_t == 'reservation_payments' %}selected{% endif %}>Payments</option>
                <option value="reservation_rooms" {% if selected_t == 'reservation_rooms' %}selected{% endif %}>Rooms</option>
                <option value="reservation_daily_prices" {% if selected_t == 'reservation_daily_prices' %}selected{% endif %}>Daily Prices</option>
            </select>
            <input type="text" name="sid" placeholder="Enter ID..." value="{{ sid }}" required>
            <button type="submit">Search</button>
        </form>

        {% if results %}
            <div class="table-wrapper">
                <table>
                    <thead>
                        <tr>
                            {% for i in range(results[0]|length) %}
                                <th>Col {{ i + 1 }}</th>
                            {% endfor %}
                        </tr>
                    </thead>
                    <tbody>
                        {% for row in results %}
                        <tr>
                            {% for cell in row %}
                                <td>{{ cell }}</td>
                            {% endfor %}
                        </tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
            <p style="font-size: 12px; color: #666; margin-top: 10px;">← Scroll to see all columns →</p>
        {% elif sid %}
            <div class="no-data">No results found for ID "{{ sid }}" in table "{{ selected_t }}".</div>
        {% endif %}
    </div>
</body>
</html>
"""

@app.route('/')
def index():
    tname = request.args.get('target_table')
    sid = request.args.get('sid')
    data = find_specific_data(tname, sid) if tname and sid else []
    return render_template_string(html, results=data, selected_t=tname, sid=sid)

if __name__ == '__main__':
    app.run(debug=True, port=5000)