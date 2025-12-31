import pypyodbc


def connection():
    con = pypyodbc.connect('Driver={SQL Server};'
                           'Server=GARFIELD;'
                           'Database=КомпьютерныйКлуб;')
    return con


def active_categories():
    con = connection()
    cursor = con.cursor()
    cursor.execute("SELECT Категория FROM КатегорияКомпьютера WHERE Статус = 'Активная'")
    cat = cursor.fetchall()
    categories = []
    for row in cat:
        categories.append(str(row[0]))
    cursor.close()
    con.close()
    return categories


def balance(id):
    con = connection()
    cursor = con.cursor()
    cursor.execute("SELECT БалансКошелька FROM Клиент WHERE id=?", [id])
    balance = cursor.fetchall()[0][0]
    cursor.close()
    con.close()
    return balance


# Проверка, есть ли свободные компьютеры выбранной категории в выбранное время
def free_computers(category, daten, datek):
    con = connection()
    cursor = con.cursor()
    cursor.execute("EXEC Свободные_компьютеры ?, ?, ?", [category, daten, datek])
    res = cursor.fetchone()
    cursor.close()
    con.close()
    if res is None:
        return False
    else:
        return True


def cost(id, category, daten, datek):
    con = connection()
    cursor = con.cursor()
    cursor.execute("EXEC Рассчет_суммы_сеанса ?, ?, ?, ?", [id, category, daten, datek])
    res = cursor.fetchall()[0][0]
    cursor.close()
    con.close()
    return res


def ordering_a_session(id, category, daten, datek):
    con = connection()
    cursor = con.cursor()
    cursor.execute("EXEC Заказ_сеанса ?, ?, ?, ?", [id, category, daten, datek])
    con.commit()
    cursor.close()
    con.close()


# Номера компьютеров выбранной категории
def computer_numbers(category):
    con = connection()
    cursor = con.cursor()
    cursor.execute("SELECT к.ИнвентарныйНомер FROM Компьютер AS к INNER JOIN КатегорияКомпьютера AS "
                   "кк ON к.ИДКатегории=кк.ИДКатегории WHERE кк.Категория=?", [str(category)])
    res = cursor.fetchall()
    cursor.close()
    con.close()
    return res


# Купленные сеансы после введенной даты выбранного компьютера
def current_sessions(date_session, category, computer):
    con = connection()
    cursor = con.cursor()
    cursor.execute("SELECT с.ВремяНачала, с.ВремяОкончания FROM Сеанс AS с INNER JOIN Компьютер "
                   "AS к ON с.ИнвентарныйНомер=к.ИнвентарныйНомер INNER JOIN КатегорияКомпьютера "
                   "AS кк ON к.ИДКатегории=кк.ИДКатегории WHERE с.ВремяОкончания>=? and кк.Категория=? "
                   "and к.ИнвентарныйНомер=?", [date_session, category, str(computer)])
    res = cursor.fetchall()
    cursor.close()
    con.close()
    return res


def replenishment(id, summ):
    con = connection()
    cursor = con.cursor()
    cursor.execute("EXEC Пополнение_в_кошельке ?, ?", [id, summ])
    con.commit()
    cursor.close()
    con.close()
