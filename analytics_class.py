from flask import Flask, render_template_string, jsonify, request
from datetime import datetime
import json

app = Flask(__name__)

analytics_data = {
    "stats": [
        {
            "label": "Взаємодій з аудиторією",
            "value": "6,8%",
            "change": "+2,1% порівняно з минулим місяцем",
            "icon": "users"
        },
        {
            "label": "Середній час перегляду",
            "value": "9,4%",
            "change": "+1,5% у порівнянні з минулим місяцем",
            "icon": "clock"
        },
        {
            "label": "Середній вік цільового сегменту",
            "value": "14",
            "change": "За остаточні дані",
            "icon": "target"
        },
        {
            "label": "Ефективність контенту",
            "value": "0,82",
            "change": "Зростає повільно (0,02)",
            "icon": "trending"
        }
    ],
    "topics": [
        {
            "id": 1,
            "topic": "ШІ, нейромережі та машинне навчання",
            "keywords": "AI-освідомість, автономність, етика ШІ, AGI",
            "growth": "10,8%",
            "trend": "зростає",
            "targetAudience": "Молодий вік 25-34, СЕО, IT-фахівці",
            "popularity": "Високий пошук серед молоді",
            "status": "високий"
        },
        {
            "id": 2,
            "topic": "Короткі відеоролики",
            "keywords": "мікро-огляд, час-влоги, вірусні формати",
            "growth": "9,9%",
            "trend": "стабільно",
            "targetAudience": "Підлітки, молодь 16-28 років",
            "popularity": "TikTok та Reels",
            "status": "високий"
        },
        {
            "id": 3,
            "topic": "Тревел інфлюєнс",
            "keywords": "Хілінг, відповідне, еко-життя",
            "growth": "9,3%",
            "trend": "зростає",
            "targetAudience": "Жінки 28-45 років",
            "popularity": "SNAP, світовий туризм",
            "status": "високий"
        },
        {
            "id": 4,
            "topic": "Огляд інструментів",
            "keywords": "СТК, ПВ, А.І. додатків",
            "growth": "8,7%",
            "trend": "спад",
            "targetAudience": "Студенти 18-35 років",
            "popularity": "Тех спільноти",
            "status": "добрий"
        },
        {
            "id": 5,
            "topic": "Креативні майстри",
            "keywords": "мінімалізм, фотографії, дизайн",
            "growth": "8,1%",
            "trend": "спад",
            "targetAudience": "Художники, креативні духи",
            "popularity": "Нішеві спільноти",
            "status": "середній"
        }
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
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: #f9fafb;
            color: #111827;
        }
        .header {
            background: white;
            border-bottom: 1px solid #e5e7eb;
            padding: 1rem 2rem;
        }
        .header-content {
            max-width: 1280px;
            margin: 0 auto;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        .header-left { display: flex; align-items: center; gap: 1rem; }
        .logo {
            width: 40px;
            height: 40px;
            background: #2563eb;
            border-radius: 8px;
            display: flex;
            align-items: center;
            justify-content: center;
            color: white;
            font-size: 20px;
        }
        .header-title h1 { font-size: 1.25rem; font-weight: 600; }
        .header-title p { font-size: 0.875rem; color: #6b7280; }
        .header-right {
            display: flex;
            gap: 1rem;
            align-items: center;
            font-size: 0.875rem;
            color: #6b7280;
        }
        .container { max-width: 1280px; margin: 0 auto; padding: 2rem; }
        .section-title { font-size: 1.125rem; font-weight: 600; margin-bottom: 1rem; }
        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 1rem;
            margin-bottom: 2rem;
        }
        .stat-card {
            background: white;
            border: 1px solid #e5e7eb;
            border-radius: 8px;
            padding: 1.25rem;
        }
        .stat-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 0.5rem;
        }
        .stat-label { font-size: 0.875rem; color: #6b7280; }
        .stat-value { font-size: 1.875rem; font-weight: 700; margin-bottom: 0.25rem; }
        .stat-change { font-size: 0.75rem; color: #059669; }
        .topics-section {
            background: white;
            border: 1px solid #e5e7eb;
            border-radius: 8px;
            overflow: hidden;
        }
        .topics-header { padding: 1.5rem; border-bottom: 1px solid #e5e7eb; }
        .topics-controls {
            display: flex;
            gap: 1rem;
            margin-top: 1rem;
            flex-wrap: wrap;
        }
        .search-input {
            flex: 1;
            min-width: 250px;
            padding: 0.5rem 1rem;
            border: 1px solid #e5e7eb;
            border-radius: 8px;
            font-size: 0.875rem;
        }
        .btn {
            padding: 0.5rem 1.5rem;
            border: none;
            border-radius: 8px;
            font-size: 0.875rem;
            font-weight: 500;
            cursor: pointer;
        }
        .btn-primary { background: #2563eb; color: white; }
        .btn-primary:hover { background: #1d4ed8; }
        select {
            padding: 0.5rem 1rem;
            border: 1px solid #e5e7eb;
            border-radius: 8px;
            font-size: 0.875rem;
        }
        table { width: 100%; border-collapse: collapse; }
        thead { background: #f9fafb; border-bottom: 1px solid #e5e7eb; }
        th {
            padding: 0.75rem 1.5rem;
            text-align: left;
            font-size: 0.75rem;
            font-weight: 500;
            color: #6b7280;
            text-transform: uppercase;
        }
        td {
            padding: 1rem 1.5rem;
            border-bottom: 1px solid #e5e7eb;
            font-size: 0.875rem;
        }
        tbody tr:hover { background: #f9fafb; }
        .badge {
            display: inline-block;
            padding: 0.25rem 0.75rem;
            border-radius: 9999px;
            font-size: 0.75rem;
            font-weight: 500;
        }
        .badge-green { background: #d1fae5; color: #065f46; }
        .badge-blue { background: #dbeafe; color: #1e40af; }
        .badge-yellow { background: #fef3c7; color: #92400e; }
        .badge-orange { background: #fed7aa; color: #9a3412; }
        .insights-panel {
            background: white;
            border: 1px solid #e5e7eb;
            border-radius: 8px;
            padding: 1.5rem;
            margin-top: 1.5rem;
        }
        .insights-title { font-size: 0.875rem; font-weight: 600; margin-bottom: 1rem; }
        .insights-list { list-style: none; }
        .insights-list li {
            display: flex;
            margin-bottom: 0.5rem;
            font-size: 0.875rem;
            color: #374151;
        }
        .insights-list li::before {
            content: "•";
            color: #2563eb;
            font-weight: bold;
            margin-right: 0.5rem;
        }
    </style>
</head>
<body>
    <div class="header">
        <div class="header-content">
            <div class="header-left">
                <div class="logo">📊</div>
                <div class="header-title">
                    <h1>Аналітична панель авторів</h1>
                    <p>Рекомендаційна система тем на основу аналізу інтересів аудиторії</p>
                </div>
            </div>
            <div class="header-right">
                <span>Модель: Hybrid (NLP + Trends)</span>
                <span>SLCA: 200 тис.</span>
                <select><option>Demo</option></select>
            </div>
        </div>
    </div>

    <div class="container">
        <h2 class="section-title">Оперативні показники (останні 7 днів)</h2>
        <div class="stats-grid" id="statsGrid"></div>

        <div class="topics-section">
            <div class="topics-header">
                <h2 class="section-title">Рекомендовані теми на найближчий місяць публікацій</h2>
                <div class="topics-controls">
                    <input type="text" id="searchInput" class="search-input" placeholder="Пошук теми або ключового слова">
                    <button class="btn btn-primary" onclick="filterTopics()">Обробити</button>
                    <select id="filterSelect">
                        <option value="all">Пошуковець: усі</option>
                        <option value="високий">Тільки високі</option>
                    </select>
                    <select id="sortSelect">
                        <option value="growth">Прирост: 7 днів</option>
                        <option value="popularity">За популярністю</option>
                    </select>
                </div>
            </div>

            <table>
                <thead>
                    <tr>
                        <th>№</th>
                        <th>Тема</th>
                        <th>Ключові фрази/поняття</th>
                        <th>Приріст %</th>
                        <th>Тренд</th>
                        <th>Цільовість</th>
                        <th>Статус</th>
                    </tr>
                </thead>
                <tbody id="topicsTable"></tbody>
            </table>
        </div>

        <div class="insights-panel">
            <h3 class="insights-title">Короткий зовнішній прогноз</h3>
            <ul class="insights-list">
                <li>Організовані формат: 50–65 секунд відео або картинки + 4–6 слайди</li>
                <li>Оптимальна частота публікації: 12-16 постів у тиждень (1-3 на день)</li>
                <li>Статистика віральності: міцність комунікація на 25-30%</li>
                <li>Заголовки: А/Б тест при відкриття</li>
            </ul>
        </div>
    </div>

    <script>
        let allTopics = [];

        function getStatusBadgeClass(status) {
            const classes = {
                'високий': 'badge-green',
                'стабільно': 'badge-blue',
                'добрий': 'badge-yellow',
                'середній': 'badge-orange',
                'зростає': 'badge-green',
                'спад': 'badge-orange'
            };
            return classes[status] || 'badge-blue';
        }

        function renderStats(stats) {
            const grid = document.getElementById('statsGrid');
            grid.innerHTML = stats.map(stat => `
                <div class="stat-card">
                    <div class="stat-header">
                        <span class="stat-label">${stat.label}</span>
                    </div>
                    <div class="stat-value">${stat.value}</div>
                    <div class="stat-change">${stat.change}</div>
                </div>
            `).join('');
        }

        function renderTopics(topics) {
            const tbody = document.getElementById('topicsTable');
            tbody.innerHTML = topics.map((topic, index) => `
                <tr>
                    <td>${index + 1}</td>
                    <td><strong>${topic.topic}</strong></td>
                    <td>${topic.keywords}</td>
                    <td><strong>${topic.growth}</strong></td>
                    <td><span class="badge ${getStatusBadgeClass(topic.trend)}">${topic.trend}</span></td>
                    <td>${topic.targetAudience}</td>
                    <td><span class="badge ${getStatusBadgeClass(topic.status)}">${topic.status}</span></td>
                </tr>
            `).join('');
        }

        function filterTopics() {
            const searchValue = document.getElementById('searchInput').value.toLowerCase();
            const filterValue = document.getElementById('filterSelect').value;

            let filtered = allTopics.filter(topic => {
                const matchesSearch = topic.topic.toLowerCase().includes(searchValue) || 
                                     topic.keywords.toLowerCase().includes(searchValue);
                const matchesFilter = filterValue === 'all' || topic.status === filterValue;
                return matchesSearch && matchesFilter;
            });

            renderTopics(filtered);
        }

        async function loadData() {
            try {
                const response = await fetch('/api/data');
                const data = await response.json();
                allTopics = data.topics;
                renderStats(data.stats);
                renderTopics(data.topics);
            } catch (error) {
                console.error('Помилка завантаження даних:', error);
            }
        }

        document.getElementById('searchInput').addEventListener('input', filterTopics);
        document.getElementById('filterSelect').addEventListener('change', filterTopics);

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
    print("Запуск аналітичної панелі...")
    print("Відкрийте браузер: http://127.0.0.1:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)