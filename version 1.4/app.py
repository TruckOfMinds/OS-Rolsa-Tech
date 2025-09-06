from flask import Flask, render_template, redirect, request, session, flash, make_response
import sqlite3 as sql
import hashlib
import secrets
import re
import markdown as md
from datetime import datetime

app = Flask(__name__)

 # generates a 32 byte hexadecimal string
app.secret_key = secrets.token_hex(32) 



# ---- Repeated Processes ----


'''
 @function set_active()

 @desc sets all pages to inactive—0—then sets one to 'active',
    will be used as a class to style the page button the use is currently on.
 @param tab - the menu option activated.
'''
def set_active(tab):

    active = {
        'home': 0,
        'products': 0,
        'services': 0,
        'login': 0,
        'signup': 0,
        'account': 0
    }
    active.update({tab: 'active'})
    return active

'''
 @function query()

 @desc queries the database with any given query, performing either
    fetchall() or fetchone() depending on the number of results.
 @returns the results of the query (either as a tuple or list of tuples) or nothing.
 @param statement - the SQL query to be executed.
 @param inputs - @default {NoneType} None - the tuple of inputs to be filled into statement.
 @param fetch - @default {str} all - the retrieval method.
    @value {str} all - use fetchall() - the value if the passed value is not one
        of the other two.
    @value {str} one - use fetchone().
    @value {str} none - use no method.
'''
def query(statement, inputs=None, fetch='all'):

    conn = sql.connect('data.db')
    with conn:
        cur = conn.cursor()
        if inputs is None:
            cur.execute(statement)
        else:
            cur.execute(statement, inputs)
        match fetch:
            case 'one':
                res = cur.fetchone()
            case 'none':
                return
            case 'all':
                res = cur.fetchall()
        return res


'''
 @function empty()

 @desc checks if an array-like data structure has any missing values.
 @returns {bool} True if no values are empty, {bool} False otherwise.
 @param array - data structure to be checked (i.e. sets, lists, tuples).
'''
def empty(array):

    for i in array:
        if i == '':
            flash('Please Fill in All Fields', 'error')
            return False
    return True


'''
 @function hashify()

 @desc converts a string to a byte string before hashing it.
 @returns {str} hashed value.
 @param val - value to be hashed.
'''
def hashify(val):
    return hashlib.sha256(str(val).encode()).hexdigest()



# ---- Functions For Cleanliness ----



'''
 @function check_login()

 @desc collects form data that is then used to check login details and
    sends a corresponding flash message for each outcome.
 @returns {bool} True if data is valid, {bool} False otherwise.
 @param form - the form results from login.html.
'''
def check_login(form):

    uname, pword = [val for key, val in form.items()]
    if empty((uname, pword)): # if true

        res = query(
            'SELECT UserID, uName, pWord FROM Users WHERE uName = ?', (uname,), 'one' # uses fetchone()
            )

        # if account exists
        if res is not None:

            if res[2] == hashify(pword):

                session['user'] = res[0]
                flash(f'Welcome Back, {res[1]}', 'success')
                return True
            
            else:
                flash('Incorrect Password', 'error')
        else:
            flash('Incorrect Username', 'error')
    return False


'''
 @function check_sign_up()

 @desc collects form data that is then used to create a new account and
    sends a flash error message if the username is not unique.
 @returns {bool} True if data is valid, {bool} False otherwise.
 @param form - the form results from signup.html.
'''
def check_sign_up(form):

     # assigns a value in the form to each variable
     # and wraps them in a list
    fname, lname, uname, pword, c_pword = [val for key, val in form.items()]

    if empty((fname, lname, uname, pword, c_pword)):
        
        res = query(
            'SELECT uName FROM Users WHERE uName = ?', (uname,), 'one' # uses fetchone()
        )

        if res is not None:
            flash('Username is Already in Use', 'error')

        else:
            if pword != c_pword:
                flash('Passwords Do Not Match', 'error')

            elif bool(
                re.fullmatch(
                    r'^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*#?&])[A-Za-z\d@$!#%*?&]{6,20}$',
                    pword
                            )
                ) is False:

                flash(
                    '''
                    Password Should Contain 6-20 Characters and at Least One: 
                    Capital Letter, Lowercase Letter, Number, and Special Character (@$!%*#?&)
                    ''', 'error'
                )

            else:
                query(
                    'INSERT INTO Users (uName, fName, lName, pWord) \
                        VALUES(?, ?, ?, ?)', (uname, fname, lname, hashify(pword),), 'none' # no method
                )
                 # creates a session, value = UserID of account created
                session['user'] = query(
                    'SELECT UserID FROM Users WHERE uName = ?', (uname,), 'one' # uses fetchone()
                )[0]
                flash('Account Created, Welcome to Rolsa Tech!', 'success')
                return True
        
    return False


'''
 @function process_service()

 @desc collects user input for booking a service and validates it.
    denies booking if there are 20 or more on that date.
    inserts purchase into the database if all conditions are met.
 @returns {bool} True or False depending on if booking was successful.
 @param form - the results from the form tag in one_service.html.
 @param s_type - @default {NoneType} None - the type of service being booked.
    @value {str} con - consultation.
    @value {str} ins - installation.
'''
def process_service(form, s_type=None):
    booked_date, comments = [val for key, val in form.items()]

    if empty((booked_date, comments)):

        if s_type is None:
            flash('Select a Type of Service', 'error')
            return False
        
        res = query(
            'SELECT serTime FROM Purchases WHERE SerID = ?', (s_type,)
        )
        if res is not None:
            if len(res) >= 20:
                flash('Date is Fully Booked. Please Choose Another Date', 'error')
                return False
            
            now = datetime.now().strftime('%d/%m/%Y')

            booked_date = f'{booked_date[:10]} {booked_date[11:]}'
            booked_date = datetime.strptime(booked_date, '%Y-%m-%d %H:%M')
            booked_date = booked_date.strftime('%d/%m/%Y %H:%M')

            # if user's buying a specific product
            if request.cookies.get('product_type') is None:
                print(now, booked_date, comments, session.get('user'), s_type)
                query(
                    'INSERT INTO Purchases (purDate, serTime, comments, UserID, SerID) \
                        VALUES(?, ?, ?, ?, ?)', (now, booked_date, comments, session.get('user'), s_type,), 'none'
                )
            else:
                query(
                    'INSERT INTO Purchases (purDate, serTime, comments, UserID, ProdID, SerID) \
                        VALUES(?, ?, ?, ?, ?)', (now, booked_date, comments, session.get('user'), request.cookies.get('product_type'), s_type,), 'none'
                )
            return True
        
'''
 @function carbon_calc()

 @desc calculates the total and individual carbon emissions from the form in index.html.
    Updates the EnegyUsage table to track the user's carbon emissions per month.
 @returns {list} calc - a list of integer values for each category (energy, tranport and food) and a total sum
 @param {ImmutibleDict} form - the result from the form in index.html
'''
def carbon_calc(form):
    form_items = [float(val) if val != '' else 0 for key, val in form.items()]
    calc = []
    carbon_data = [238, 32, 29.5, 132, 245.3]
    now = datetime.now().strftime('%B %Y')

    for i in range(5):
        equation = form_items[i] * carbon_data[i]     
        if int(equation) == equation:
            equation = int(equation)
        calc.append(equation)

    calc.append(sum(calc))

    if session.get('user'):
        res = query(
            'SELECT lastDate, totalUsage FROM EnegyUsage WHERE UserID = ?', (session.get('user'),), 'one'
        )
        if res:
            prev_date = res[0]
            if prev_date == now:
                total = float(res[1]) + calc[5]
            else:
                total = calc[5]
            print((total, now, session.get('User'),))

            query(
                'UPDATE EnegyUsage SET totalUsage = ?, lastDate = ? WHERE UserID = ?', (total, now, session.get('user'),), 'none'
            )
        else:
            query(
                'INSERT INTO EnegyUsage (totalUsage, lastDate, UserID) \
                    VALUES(?, ?, ?)', (calc[5], now, session.get('user'),), 'none'
            )
    return calc
        



# ---- App Routes ----


 # Landing
@app.route('/', methods=['GET', 'POST'])
@app.route('/home', methods=['GET', 'POST'])
def home():
    calc = [0, 0, 0, 0, 0, 0]
    if request.method == 'POST':
        result = request.form
        calc = carbon_calc(result)
        
        active = set_active('home')
        resp = make_response(
            render_template('index.html', on=active, calc=calc)
        )
        resp.set_cookie('toResults', 'True')
        return resp
            
    active = set_active('home')
    return render_template('index.html', on=active, calc=calc)

""" --in development--
 # All Products
@app.route('/products')
def products():
    active = set_active('products')
    return render_template('products.html', on=active)


 # One Product
@app.route('/products/<product>')
def product(product):
    pass 
"""


 # All Services
@app.route('/services')
def services():
    active = set_active('services')
    return render_template('services.html', on=active)


 # One Service
@app.route('/services/<service>', methods=['GET', 'POST'])
def service(service):

    if request.method == 'POST':

        if not session.get('user'):
            flash('Please Log in to Make any Orders', 'warning')
            return redirect('/login')
        else:
            result = request.form
            print(result)
             # cookie will always be present at this stage,
             # unless deleted mannually
            passed = process_service(result, request.cookies.get('service_type'))

            if passed:
                flash('Order Was Successful!', 'success')
                return redirect('/home')
            else:
                match request.cookies.get('service_type'):
                    case 'con':
                        return redirect('/services/consultations')
                    case 'ins':
                        return redirect('/services/installations')

    else: # GET request
        all_services = ['consultations', 'consultation', 'consult', 'installations', 'installation', 'install']

        # .lower() removes case sensitivity
        if service.lower() in all_services:
            c_names = all_services[:3]
            i_names = all_services[3:]
            
            active = set_active('services')
            resp = make_response(
                render_template('one_service.html', on=active, service=service, c_names=c_names, i_names=i_names)
            )
            if service.lower() in c_names:
                resp.set_cookie('service_type', 'con')
            else:
                resp.set_cookie('service_type', 'ins')
            
            return resp
        
        else:
            return redirect('/services')


 # Login
@app.route('/login', methods=['GET', 'POST'])
def login():

     #if user is logged in
    if session.get('user'):
        return redirect('/home')
    
     #if form was submitted
    elif request.method == 'POST':
        result = request.form
        passed = check_login(result)
        if passed:
            return redirect('/home')

    active = set_active('login')
    return render_template('login.html', on=active)


 # Sign Up
@app.route('/signup', methods=['GET', 'POST'])
def sign_up():

     #if user is logged in
    if session.get('user'):
        return redirect('/home')
    
     #if form was submitted
    elif request.method == 'POST':
        result = request.form
        passed = check_sign_up(result)
        if passed:
            return redirect('/home')

    active = set_active('signup')
    return render_template('signup.html', on=active)


 # Profile
@app.route('/account')
def account():
    if session.get('user'):
        res = query(
            'SELECT uName, fName, lName FROM Users WHERE UserID = ?', (session.get('user'),), 'one'
        )
        res_2 = query(
            'SELECT totalUsage, lastDate FROM EnegyUsage WHERE UserID = ?', (session.get('user'),), 'one'
        )
        if res_2 is None:
            co2 = 0
            month = None
        else:
            co2 = res_2[0]
            month = res_2[1]

        if res:
            data = {
                'uname': res[0],
                'fname': res[1], 
                'lname': res[2],
                'co2':   co2,
                'month': month
            }

        else:
            flash('Please Log in to Your Account', 'warning')
            return redirect('/login')
    else:
        flash('Please Log in to Your Account', 'warning')
        return redirect('/login')

    active = set_active('account')
    return render_template('account.html', on=active, data=data)


@app.route('/logout')
def logout():
    if session.get('user'):
        session.pop('user', None)
    else:
        flash('Please Log in to Your Account', 'warning')
        return redirect('/login')


@app.route('/delete')
def delete():
    if session.get('user'):
        query(
            'DELETE FROM * WHERE UserID = ?', (session.get('user'),), 'none'
        )
    else:
        flash('Please Log in to Your Account', 'warning')
        return redirect('/login')


@app.errorhandler(404)
def page_not_found(e):
    active = set_active(None)
    return render_template('404.html', on=active)


 # Run Web App
if __name__ == '__main__':
    app.run(debug=True)
