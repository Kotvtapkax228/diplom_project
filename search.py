from flask import Flask, render_template_string, jsonify, request
import json

app = Flask(__name__)

analytics_data = {
    "stats": {
        "total_views": {"value": "6,8%", "change": "+2,1% порівняно з минулим місяцем", "label": "Охват"},
        "recommendations": {"value": "9,4%", "change": "+1,5% у порівнянні з минулим місяцем",
                            "label": "Рекомендації тем"},
        "avg_age": {"value": "14", "change": "З класичних метрик", "label": "Сегменти критерію"},
        "effectiveness": {"value": "0,82", "change": "Показник вимірюється", "label": "Ефективність контенту"}
    },
    "filters": {
        "start_date": "КВП",
        "recommendations": "97%",
        "segment": "близько",
        "effectiveness": "7718.8%",
        "costs": "859 СМУ",
        "planning": "ранні"
    },
    "topics": [
        {
            "id": 1,
            "topic": "ШІ, нейромережі та машинне навчання",
            "keywords": "AI-освідомість, автономність, етика ШІ, машинне навчання, AGI, навчання ШІ, майбутнє ШІ",
            "growth": "10,8%",
            "trend": "зростає",
            "audience": "Молодий вік 25-34, СЕО, IT-фахівці, інвестори, США, Канада",
            "status": "високий"
        },
        {
            "id": 2,
            "topic": "Короткі відеоролики",
            "keywords": "мікро-огляд, час-влоги, вірусні формати (вертикальні відео, швидкий темп)",
            "growth": "9,9%",
            "trend": "стабільно",
            "audience": "Підлітки, молодь середній вік 16-28, США, Бразилія",
            "status": "високий"
        },
        {
            "id": 3,
            "topic": "Тревел інфлюєнс",
            "keywords": "Хілінг, відповідне, еко-життя (подорож, Відпочинок Заліз, етично)",
            "growth": "9,3%",
            "trend": "зростає",
            "audience": "Жінки середній вік 28-45, Іспанія, США",
            "status": "високий"
        },
        {
            "id": 4,
            "topic": "Огляд інструментів",
            "keywords": "СТК, ПВ, А.І. додатків, розробок (пошукові інструменти, помічник огляду)",
            "growth": "8,7%",
            "trend": "спад",
            "audience": "Підлітки, вік 18-35, студенти, молодь",
            "status": "добрий"
        },
        {
            "id": 5,
            "topic": "Креативні майстри та візуальні історії",
            "keywords": "мінімалізм, фотографії, дизайн, ілюстрації, СІ-твори (стилізація, тренди)",
            "growth": "8,1%",
            "trend": "спад",
            "audience": "Нішеві художники, креативні духи",
            "status": "середній"
        }
    ],
    "insights": [
        "Організований формат: 50-65 секунд відео або картинки + 4-6 слайди",
        "Оптимальна чистота публікації: 12-16 постів у тиждень (1-3 на день), пік 18:00 та 21:00",
        "Статистика: \"від проходження\" міцність комунікація на 25-30%",
        "Заголовки: А/В тест при відкриття \"як залишатися гнучкі?\" та \"чому вірусність лише?\""
    ]
}

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="uk">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Аналітична панель авторів</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }

        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
            background: #f5f7fa;
            color: #333;
            font-size: 14px;
        }

        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 16px 24px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        }

        .header-left {
            display: flex;
            align-items: center;
            gap: 12px;
        }

        .logo {
            width: 32px;
            height: 32px;
            background: rgba(255,255,255,0.2);
            border-radius: 8px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 18px;
        }

        .header-title h1 {
            font-size: 16px;
            font-weight: 600;
            margin-bottom: 2px;
        }

        .header-title p {
            font-size: 12px;
            opacity: 0.9;
        }

        .header-right {
            display: flex;
            gap: 16px;
            align-items: center;
            font-size: 13px;
        }

        .header-right select {
            background: rgba(255,255,255,0.2);
            border: 1px solid rgba(255,255,255,0.3);
            color: white;
            padding: 6px 12px;
            border-radius: 6px;
            font-size: 12px;
        }

        .container {
            max-width: 1400px;
            margin: 0 auto;
            padding: 24px;
        }

        .sidebar {
            background: white;
            border-radius: 8px;
            padding: 20px;
            margin-bottom: 20px;
            box-shadow: 0 1px 3px rgba(0,0,0,0.1);
        }

        .sidebar-item {
            display: flex;
            justify-content: space-between;
            padding: 12px 0;
            border-bottom: 1px solid #f0f0f0;
        }

        .sidebar-item:last-child { border-bottom: none; }

        .sidebar-label {
            color: #666;
            font-size: 13px;
        }

        .sidebar-value {
            font-weight: 600;
            color: #333;
        }

        .main-content {
            display: grid;
            grid-template-columns: 200px 1fr;
            gap: 20px;
        }

        .content-area {
            background: white;
            border-radius: 8px;
            padding: 24px;
            box-shadow: 0 1px 3px rgba(0,0,0,0.1);
        }

        .section-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 20px;
        }

        .section-title {
            font-size: 16px;
            font-weight: 600;
            color: #333;
        }

        .date-range {
            color: #999;
            font-size: 12px;
        }

        .stats-grid {
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 16px;
            margin-bottom: 24px;
        }

        .stat-card {
            background: #fff;
            border: 1px solid #e8eaed;
            border-radius: 8px;
            padding: 16px;
            transition: all 0.2s;
        }

        .stat-card:hover {
            box-shadow: 0 4px 12px rgba(0,0,0,0.08);
            transform: translateY(-2px);
        }

        .stat-label {
            color: #666;
            font-size: 12px;
            margin-bottom: 8px;
        }

        .stat-value {
            font-size: 28px;
            font-weight: 700;
            color: #333;
            margin-bottom: 4px;
        }

        .stat-change {
            color: #10b981;
            font-size: 11px;
        }

        .topics-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 16px;
        }

        .controls {
            display: flex;
            gap: 12px;
            margin-bottom: 20px;
        }

        .search-box {
            flex: 1;
            padding: 10px 16px;
            border: 1px solid #e0e0e0;
            border-radius: 6px;
            font-size: 13px;
        }

        .btn {
            padding: 10px 20px;
            border: none;
            border-radius: 6px;
            font-size: 13px;
            font-weight: 500;
            cursor: pointer;
            transition: all 0.2s;
        }

        .btn-primary {
            background: #667eea;
            color: white;
        }

        .btn-primary:hover {
            background: #5568d3;
        }

        select.filter {
            padding: 10px 16px;
            border: 1px solid #e0e0e0;
            border-radius: 6px;
            font-size: 13px;
            background: white;
        }

        table {
            width: 100%;
            border-collapse: collapse;
        }

        thead {
            background: #f8f9fa;
        }

        th {
            padding: 12px 16px;
            text-align: left;
            font-size: 11px;
            font-weight: 600;
            color: #666;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            border-bottom: 2px solid #e0e0e0;
        }

        td {
            padding: 16px;
            border-bottom: 1px solid #f0f0f0;
            font-size: 13px;
            vertical-align: top;
        }

        tbody tr:hover {
            background: #f8f9fa;
        }

        .topic-name {
            font-weight: 600;
            color: #333;
            margin-bottom: 4px;
        }

        .keywords {
            color: #666;
            font-size: 12px;
            line-height: 1.5;
        }

        .growth {
            font-weight: 700;
            color: #333;
            font-size: 14px;
        }

        .badge {
            display: inline-block;
            padding: 4px 12px;
            border-radius: 12px;
            font-size: 11px;
            font-weight: 600;
        }

        .badge-green {
            background: #d1fae5;
            color: #065f46;
        }

        .badge-blue {
            background: #dbeafe;
            color: #1e40af;
        }

        .badge-yellow {
            background: #fef3c7;
            color: #92400e;
        }

        .badge-orange {
            background: #fed7aa;
            color: #9a3412;
        }

        .insights-box {
            background: #f0f4ff;
            border-left: 4px solid #667eea;
            border-radius: 8px;
            padding: 20px;
            margin-top: 24px;
        }

        .insights-title {
            font-size: 14px;
            font-weight: 600;
            color: #333;
            margin-bottom: 12px;
        }

        .insights-list {
            list-style: none;
        }

        .insights-list li {
            padding: 8px 0 8px 20px;
            position: relative;
            color: #555;
            font-size: 13px;
            line-height: 1.6;
        }

        .insights-list li:before {
            content: "•";
            color: #667eea;
            font-weight: bold;
            position: absolute;
            left: 0;
        }
    </style>
</head>
<body>
    <div class="header">
        <div class="header-left">
            <div class="logo">🎯</div>
            <div class="header-title">
                <h1>Аналітична панель авторів</h1>
                <p>Рекомендаційна система тем контенту на основі аналізу інтересів аудиторії</p>
            </div>
        </div>
        <div class="header-right">
            <span>Модель: Hybrid (NLP + Trends)</span>
            <span>SLCA: 200 тис.</span>
            <select>
                <option>Arthur Domo</option>
                <option>Demo User</option>
            </select>
        </div>
    </div>

    <div class="container">
        <div class="main-content">
            <div class="sidebar">
                <div class="sidebar-item">
                    <span class="sidebar-label">Початок</span>
                    <span class="sidebar-value" id="start-date">КВП</span>
                </div>
                <div class="sidebar-item">
                    <span class="sidebar-label">Рекомендації тем</span>
                    <span class="sidebar-value" id="recommendations">97%</span>
                </div>
                <div class="sidebar-item">
                    <span class="sidebar-label">Сегменти критерію</span>
                    <span class="sidebar-value" id="segment">близько</span>
                </div>
                <div class="sidebar-item">
                    <span class="sidebar-label">Ефективність контенту</span>
                    <span class="sidebar-value" id="effectiveness">7718.8%</span>
                </div>
                <div class="sidebar-item">
                    <span class="sidebar-label">Затрати</span>
                    <span class="sidebar-value" id="costs">859 СМУ</span>
                </div>
                <div class="sidebar-item">
                    <span class="sidebar-label">Планування</span>
                    <span class="sidebar-value" id="planning">ранні</span>
                </div>
            </div>

            <div class="content-area">
                <div class="section-header">
                    <h2 class="section-title">Оперативні показники (останні 7 днів)</h2>
                    <span class="date-range">дані оновлено для періоду</span>
                </div>

                <div class="stats-grid">
                    <div class="stat-card">
                        <div class="stat-label">Охват</div>
                        <div class="stat-value">6,8%</div>
                        <div class="stat-change">+2,1% порівняно з минулим місяцем</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-label">Рекомендації тем</div>
                        <div class="stat-value">9,4%</div>
                        <div class="stat-change">+1,5% у порівнянні з минулим місяцем</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-label">Сегменти критерію</div>
                        <div class="stat-value">14</div>
                        <div class="stat-change">З класичних метрик</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-label">Ефективність контенту</div>
                        <div class="stat-value">0,82</div>
                        <div class="stat-change">Показник вимірюється</div>
                    </div>
                </div>

                <div class="topics-header">
                    <h2 class="section-title">Рекомендовані теми на найближчий місяць публікацій</h2>
                </div>

                <div class="controls">
                    <input type="text" class="search-box" id="searchBox" placeholder="Пошук теми або ключового слова">
                    <button class="btn btn-primary" onclick="filterTopics()">Обробити</button>
                    <select class="filter" id="filterStatus">
                        <option value="all">Пошуковець: усі</option>
                        <option value="високий">Тільки високі</option>
                        <option value="добрий">Добрі</option>
                    </select>
                    <select class="filter" id="sortBy">
                        <option value="growth">Прирост: 7 днів</option>
                        <option value="trend">За трендом</option>
                    </select>
                </div>

                <table>
                    <thead>
                        <tr>
                            <th style="width: 40px;">№</th>
                            <th>Тема</th>
                            <th>Ключові фрази/поняття</th>
                            <th style="width: 80px;">Приріст %</th>
                            <th style="width: 100px;">Тренд</th>
                            <th>Цільовість</th>
                            <th style="width: 100px;">Статус</th>
                        </tr>
                    </thead>
                    <tbody id="topicsTable"></tbody>
                </table>

                <div class="insights-box">
                    <h3 class="insights-title">Короткий зовнішній прогноз</h3>
                    <ul class="insights-list" id="insightsList"></ul>
                </div>
            </div>
        </div>
    </div>

    <script>
        let allTopics = [];

        function getBadgeClass(value) {
            const badges = {
                'високий': 'badge-green',
                'зростає': 'badge-green',
                'стабільно': 'badge-blue',
                'добрий': 'badge-yellow',
                'спад': 'badge-orange',
                'середній': 'badge-orange'
            };
            return badges[value] || 'badge-blue';
        }

        function renderTopics(topics) {
            const tbody = document.getElementById('topicsTable');
            tbody.innerHTML = topics.map((topic, idx) => `
                <tr>
                    <td>${idx + 1}</td>
                    <td>
                        <div class="topic-name">${topic.topic}</div>
                    </td>
                    <td>
                        <div class="keywords">${topic.keywords}</div>
                    </td>
                    <td>
                        <div class="growth">${topic.growth}</div>
                    </td>
                    <td>
                        <span class="badge ${getBadgeClass(topic.trend)}">${topic.trend}</span>
                    </td>
                    <td>
                        <div class="keywords">${topic.audience}</div>
                    </td>
                    <td>
                        <span class="badge ${getBadgeClass(topic.status)}">${topic.status}</span>
                    </td>
                </tr>
            `).join('');
        }

        function filterTopics() {
            const search = document.getElementById('searchBox').value.toLowerCase();
            const status = document.getElementById('filterStatus').value;

            let filtered = allTopics.filter(topic => {
                const matchSearch = topic.topic.toLowerCase().includes(search) || 
                                   topic.keywords.toLowerCase().includes(search);
                const matchStatus = status === 'all' || topic.status === status;
                return matchSearch && matchStatus;
            });

            renderTopics(filtered);
        }

        function renderInsights(insights) {
            const list = document.getElementById('insightsList');
            list.innerHTML = insights.map(insight => `<li>${insight}</li>`).join('');
        }

        async function loadData() {
            try {
                const response = await fetch('/api/data');
                const data = await response.json();
                allTopics = data.topics;
                renderTopics(data.topics);
                renderInsights(data.insights);
            } catch (error) {
                console.error('Помилка:', error);
            }
        }

        document.getElementById('searchBox').addEventListener('input', filterTopics);
        document.getElementById('filterStatus').addEventListener('change', filterTopics);

        loadData();
    </script>
</body>
</html>
"""


@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)


@app.route('/api/data')
def get_data():
    return jsonify(analytics_data)


@app.route('/api/topics', methods=['POST'])
def add_topic():
    new_topic = request.json
    new_topic['id'] = len(analytics_data['topics']) + 1
    analytics_data['topics'].append(new_topic)
    return jsonify(new_topic), 201


if __name__ == '__main__':
    print("=" * 50)
    print("Запуск аналітичної панелі авторів")
    print("=" * 50)
    print("Відкрийте браузер: http://127.0.0.1:5000")
    print("Для зупинки натисніть Ctrl+C")
    print("=" * 50)
    app.run(debug=True, host='0.0.0.0', port=5000)