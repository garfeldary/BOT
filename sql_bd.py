import pypyodbc

connection = pypyodbc.connect('Driver={SQL Server};'
                              'Server=GARFIELD;'
                              'Database=КомпьютерныйКлуб;')
cursor = connection.cursor()
