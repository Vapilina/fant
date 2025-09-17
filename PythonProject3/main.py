import pymysql
from flask import Flask, render_template, request

app = Flask(__name__)

# Подключение к базе данных
db = pymysql.connect(
    host='localhost',
    user='root',
    password='1234',
    database='insights_db',
    connect_timeout=60
)

WEEKDAYS = {
    1: "Понедельник – Муладхара",
    2: "Вторник – Свадхистана",
    3: "Среда – Манипура",
    4: "Четверг – Анахата",
    5: "Пятница – Вишуддха",
    6: "Суббота – Аджна",
    7: "Воскресенье – Сахасрара"
}

@app.route('/', methods=['GET', 'POST'])
def index():
    cursor = db.cursor()

    if request.method == 'POST':
        edit_mode = request.form.get('edit_mode', 'off') == 'on'
        open_day = request.form.get('open_day')

        if 'update' in request.form:
            insight_id = request.form['insight_id']
            title = request.form['title']
            description = request.form['description']
            insight = request.form['insight']
            difficulty = int(request.form['difficulty'])
            weekday = int(request.form['weekday'])

            cursor.execute("""
                UPDATE insights SET title=%s, description=%s, insight=%s, difficulty=%s, weekday=%s
                WHERE id=%s
            """, (title, description, insight, difficulty, weekday, insight_id))
            db.commit()

            # При изменении, чтобы таблица открылась по новому дню, если изменили weekday
            open_day = str(weekday)

        elif 'add' in request.form:
            title = request.form['title']
            description = request.form['description']
            insight = request.form['insight']
            difficulty = int(request.form['difficulty'])
            weekday = int(request.form['weekday'])

            cursor.execute("""
                INSERT INTO insights (title, description, insight, difficulty, weekday)
                VALUES (%s, %s, %s, %s, %s)
            """, (title, description, insight, difficulty, weekday))
            db.commit()

            open_day = str(weekday)
            edit_mode = True

        elif 'delete' in request.form:
            insight_id = request.form['insight_id']
            open_day = request.form.get('open_day')
            cursor.execute("DELETE FROM insights WHERE id = %s", (insight_id,))
            db.commit()

        # После POST рендерим с сохранением состояния
        insights_by_day = {}
        for i in range(1, 8):
            cursor.execute("SELECT * FROM insights WHERE weekday = %s ORDER BY difficulty ASC", (i,))
            insights_by_day[i] = cursor.fetchall()

        return render_template('index.html', insights_by_day=insights_by_day, weekdays=WEEKDAYS, edit_mode=edit_mode, open_day=open_day)

    else:
        # GET запрос — по умолчанию edit_mode выкл, open_day пустой
        insights_by_day = {}
        for i in range(1, 8):
            cursor.execute("SELECT * FROM insights WHERE weekday = %s ORDER BY difficulty ASC", (i,))
            insights_by_day[i] = cursor.fetchall()

        return render_template('index.html', insights_by_day=insights_by_day, weekdays=WEEKDAYS, edit_mode=False, open_day=None)


if __name__ == '__main__':
    app.run(debug=True)
