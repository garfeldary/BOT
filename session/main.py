import hmac
import hashlib

import sql_functions
from config import TOKEN
from urllib.parse import unquote

from flask import Flask, render_template, request, flash, session
from datetime import datetime
import datetime
import time

app = Flask(__name__)
app.config['SECRET_KEY'] = ''


def validate(init_data, token):
    """
    Проверка данных, полученных из веб-приложения Telegram, используя метод,
    описанный здесь: https://core.telegram.org/bots/webapps#validating-data-received-via-the-web-app
    init_data: строка, передаваемая веб-приложением
    token: токен Telegram-бота
    """

    try:
        pos = init_data.find('hash=')
        hash_str = init_data[pos + 5:]  # hash из init_data
        init_data_without_hash = init_data[:pos - 1]  # init_data без hash

        init_data_without_hash = unquote(init_data_without_hash).split("&")  # Список по &
        data_check_string = []
        for i in init_data_without_hash:
            data_check_string.append(i.split("="))  # Список в списке по =

        data_check_string = sorted(data_check_string)  # Сортировка списка

        data_check_string = "\n".join([f'{i[0]}={i[1]}' for i in data_check_string])  # В строку с \n

        secret_key = hmac.new("WebAppData".encode(), token.encode(), hashlib.sha256).digest()

        return hmac.new(secret_key, data_check_string.encode(), hashlib.sha256).hexdigest() == hash_str
    except:
        return False


@app.route("/", methods=["POST", "GET"])
def registration():
    if request.method == 'POST':
        try:
            if validate(request.form['init_data'], TOKEN):
                pass
            else:
                return "500 Error", 500
            session['username'] = request.form['id']

            return render_template('index.html', category=sql_functions.active_categories(),
                                   balance=sql_functions.balance(session['username']))
        except:
            return "500 Error", 500
    return render_template('registration.html')


@app.route("/index", methods=["POST", "GET"])
def start():
    try:
        if request.method == 'POST':
            try:
                if validate(request.form['init_data'], TOKEN):
                    pass
                else:
                    return "500 Error", 500
                if request.form['submit_button'] == '🕦':
                    return render_template('free_time.html', category=sql_functions.active_categories(),
                                           name_category=request.form['category'],
                                           daten=request.form['daten'], datek=request.form['datek'],
                                           timen=request.form['timen'], timek=request.form['timek'],
                                           date=request.form['date'],
                                           balance=sql_functions.balance(session['username']))
                if request.form['category'] == '' or request.form['daten'] == '' or \
                        request.form['datek'] == '' or request.form['timen'] == '' or request.form['timek'] == '':
                    flash('Не все заполнено', category='error')
                    return render_template('index.html', category=sql_functions.active_categories(),
                                           balance=sql_functions.balance(session['username']),
                                           name_category=request.form['category'], daten=request.form['daten'],
                                           datek=request.form['datek'], timen=request.form['timen'],
                                           timek=request.form['timek'], cost='', date=request.form['date'])
                else:
                    daten1 = datetime.datetime.strptime(request.form['daten'], '%Y-%m-%d').strftime('%d/%m/%y')
                    daten = str(daten1) + ' ' + str(request.form['timen']) + ':00'
                    datek1 = datetime.datetime.strptime(request.form['datek'], '%Y-%m-%d').strftime('%d/%m/%y')
                    datek = str(datek1) + ' ' + str(request.form['timek']) + ':00'

                    llist = [session['username'], request.form['category'], daten, datek]
                    datetimen = str(request.form['daten']) + ' ' + str(request.form['timen']) + ':00'

                    daten = datetime.datetime.strptime(daten, '%d/%m/%y %H:%M')
                    datek = datetime.datetime.strptime(datek, '%d/%m/%y %H:%M')

                    duration = datek - daten
                    duration_in_s = duration.total_seconds()
                    hours = divmod(duration_in_s, 3600)[0]  # Разность дат в часах

                    if hours <= 12:
                        if daten < datek and datetime.datetime.now() < datetime.datetime.strptime(datetimen,
                                                                                                  '%Y-%m-%d %H:%M'):
                            if sql_functions.free_computers(llist[1], llist[2], llist[3]):
                                pass
                            else:
                                flash('Нет свободных компьютеров', category='error')
                                return render_template('index.html', category=sql_functions.active_categories(),
                                                       balance=sql_functions.balance(session['username']),
                                                       name_category=request.form['category'],
                                                       daten=request.form['daten'],
                                                       datek=request.form['datek'], timen=request.form['timen'],
                                                       timek=request.form['timek'], cost='', date=request.form['date'])
                            if request.form['submit_button'] == 'Оформить':
                                cost = sql_functions.cost(llist[0], llist[1], llist[2], llist[3])
                                balance = sql_functions.balance(session['username'])
                                if cost > balance:
                                    summ = cost - balance
                                    return render_template('payment.html', category=sql_functions.active_categories(),
                                                           balance=sql_functions.balance(session['username']),
                                                           name_category=request.form['category'],
                                                           daten=request.form['daten'], datek=request.form['datek'],
                                                           timen=request.form['timen'], timek=request.form['timek'],
                                                           cost=cost, date=request.form['date'],
                                                           summ=summ)
                                else:
                                    sql_functions.ordering_a_session(llist[0], llist[1], llist[2], llist[3])
                                    flash('Сеанс куплен', category='success')
                                    return render_template('index.html', category=sql_functions.active_categories(),
                                                           balance=sql_functions.balance(session['username']),
                                                           name_category=request.form['category'],
                                                           daten=request.form['daten'], datek=request.form['datek'],
                                                           timen=request.form['timen'], timek=request.form['timek'],
                                                           cost='', date=request.form['date'])
                            elif request.form['submit_button'] == 'Рассчитать стоимость':
                                cost = sql_functions.cost(llist[0], llist[1], llist[2], llist[3])
                                return render_template('index.html', category=sql_functions.active_categories(),
                                                       balance=sql_functions.balance(session['username']),
                                                       name_category=request.form['category'],
                                                       daten=request.form['daten'], datek=request.form['datek'],
                                                       timen=request.form['timen'], timek=request.form['timek'],
                                                       cost=cost, date=request.form['date'])
                        else:
                            flash('Время введено некорректно', category='error')
                            return render_template('index.html', category=sql_functions.active_categories(),
                                                   balance=sql_functions.balance(session['username']),
                                                   name_category=request.form['category'], daten=request.form['daten'],
                                                   datek=request.form['datek'], timen=request.form['timen'],
                                                   timek=request.form['timek'], cost='', date=request.form['date'])
                    else:
                        flash('Нельзя заказать сеанс больше 12 часов', category='error')
                        return render_template('index.html', category=sql_functions.active_categories(),
                                               balance=sql_functions.balance(session['username']),
                                               name_category=request.form['category'], daten=request.form['daten'],
                                               datek=request.form['datek'], timen=request.form['timen'],
                                               timek=request.form['timek'], cost='', date=request.form['date'])
            except:
                flash('Время выбрано некорректно или занято', category='error')
                return render_template('index.html', category=sql_functions.active_categories(),
                                       balance=sql_functions.balance(session['username']),
                                       name_category=request.form['category'], daten=request.form['daten'],
                                       datek=request.form['datek'], timen=request.form['timen'],
                                       timek=request.form['timek'], cost='', date=request.form['date'])
        return render_template('index.html', category=sql_functions.active_categories(),
                               balance=sql_functions.balance(session['username']))
    except:
        flash('Ой! Что-то пошло не так', category='error')
        return render_template('index.html')


@app.route("/free_time", methods=["POST", "GET"])
def free_time():
    try:
        if request.method == 'POST':
            try:

                if request.form['submit_button'] == 'Назад':
                    return render_template('index.html', category=sql_functions.active_categories(),
                                           name_category=request.form['category'],
                                           daten=request.form['daten'], datek=request.form['datek'],
                                           timen=request.form['timen'], timek=request.form['timek'],
                                           date=request.form['date'], balance=request.form['balance'])
                if request.form['category'] == '' or request.form['date'] == '':
                    flash('Не все заполнено', category='error')
                    return render_template('free_time.html', category=sql_functions.active_categories(),
                                           name_category=request.form['category'], date=request.form['date'],
                                           daten=request.form['daten'], datek=request.form['datek'],
                                           timen=request.form['timen'], timek=request.form['timek'],
                                           balance=request.form['balance'])
                else:
                    date_session1 = request.form['date'].replace('T', ' ')
                    date_session = datetime.datetime.strptime(date_session1, '%Y-%m-%d').strftime('%d/%m/%Y')

                    txt = []
                    for i in sql_functions.computer_numbers(request.form['category']):
                        txt.append('№ компьютера: ' + str(i[0]))
                        busytimesession = []
                        for j in sql_functions.current_sessions(date_session, request.form['category'], str(i[0])):
                            timen = int(str(j[0])[11:13])
                            timek = int(str(j[1])[11:13])
                            daten = datetime.datetime.strptime(str(j[0])[:10], '%Y-%m-%d').strftime('%d/%m/%Y')
                            datek = datetime.datetime.strptime(str(j[1])[:10], '%Y-%m-%d').strftime('%d/%m/%Y')

                            daten1 = time.strptime(str(daten), "%d/%m/%Y")
                            datek1 = time.strptime(str(datek), "%d/%m/%Y")
                            date_session1 = time.strptime(str(date_session), "%d/%m/%Y")

                            if daten1 == date_session1:
                                if daten1 < datek1:
                                    while timen < 24:
                                        busytimesession.append(timen)
                                        timen += 1
                                elif daten1 == datek1:
                                    while timen <= timek:
                                        busytimesession.append(timen)
                                        timen += 1

                            if daten1 < date_session1:
                                i = 0
                                while i <= timek:
                                    busytimesession.append(i)
                                    i += 1

                        busytimesession = list(set(busytimesession))
                        alltime = list(range(0, 24))

                        for j in range(len(alltime)):
                            if len(str(alltime[j])) == 1:
                                alltime[j] = '0' + str(alltime[j]) + ':00'
                            else:
                                alltime[j] = str(alltime[j]) + ':00'
                            if int((alltime[j][:-3])) in busytimesession:
                                alltime[j] = str(alltime[j]) + '-'
                            else:
                                alltime[j] = str(alltime[j]) + '+'

                        for j in range(len(alltime)):
                            txt.append(alltime[j])

                    return render_template('free_time.html', category=sql_functions.active_categories(),
                                           name_category=request.form['category'], date=request.form['date'],
                                           time_free=txt, daten=request.form['daten'], datek=request.form['datek'],
                                           timen=request.form['timen'], timek=request.form['timek'],
                                           balance=request.form['balance'])
            except:
                flash('Ой! Что-то пошло не так', category='error')
                return render_template('free_time.html', category=sql_functions.active_categories(),
                                       name_category=request.form['category'], date=request.form['date'],
                                       daten=request.form['daten'], datek=request.form['datek'],
                                       timen=request.form['timen'], timek=request.form['timek'],
                                       balance=request.form['balance'])
        return render_template('free_time.html', category=sql_functions.active_categories())
    except:
        flash('Ой! Что-то пошло не так', category='error')
        return render_template('free_time.html')


@app.route("/payment", methods=["POST", "GET"])
def payment():
    try:
        if request.method == 'POST':
            try:
                if validate(request.form['init_data'], TOKEN):
                    pass
                else:
                    return "500 Error", 500
                if request.form['submit_button'] == 'Назад':
                    return render_template('index.html', category=sql_functions.active_categories(),
                                           name_category=request.form['category'],
                                           daten=request.form['daten'], datek=request.form['datek'],
                                           timen=request.form['timen'], timek=request.form['timek'],
                                           date=request.form['date'], balance=request.form['balance'])
                if request.form['submit_button'] == 'Пополнить':
                    sql_functions.replenishment(session['username'], request.form['summ'])
                    flash('Баланс пополнен', category='success')
                    return render_template('index.html', category=sql_functions.active_categories(),
                                           balance=sql_functions.balance(session['username']),
                                           name_category=request.form['category'],
                                           daten=request.form['daten'], datek=request.form['datek'],
                                           timen=request.form['timen'], timek=request.form['timek'],
                                           date=request.form['date'])
            except:
                flash('Ой! Что-то пошло не так', category='error')
                return render_template('payment.html', category=sql_functions.active_categories(),
                                       name_category=request.form['category'],
                                       daten=request.form['daten'], datek=request.form['datek'],
                                       timen=request.form['timen'], timek=request.form['timek'],
                                       date=request.form['date'], balance=request.form['balance'],
                                       cost=request.form['cost'], summ=request.form['summ'])
        return render_template('payment.html')
    except:
        flash('Ой! Что-то пошло не так', category='error')
        return render_template('payment.html')


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=80, debug=True)
