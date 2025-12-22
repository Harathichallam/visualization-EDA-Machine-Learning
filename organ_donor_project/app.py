
#working fine










from flask import Flask, render_template, request, redirect, url_for, session, flash
import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash
import math
import sqlite3
sent_info = set()  # (recipient_email, donor_id) pairs
app = Flask(__name__)
app.secret_key = 'secret123'

# ---------- DATABASE CONNECTION ----------
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    database="organ_donation"
)
cursor = db.cursor(dictionary=True)

# ---------- HAVERSINE FUNCTION ----------
def haversine(lat1, lon1, lat2, lon2):
    R = 6371
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon/2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c

# ---------- HOME ----------
@app.route('/')
def home():
    return render_template('index.html')

# ---------- DONOR SIGNUP ----------
@app.route('/donor_signup', methods=['GET', 'POST'])
def donor_signup():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        confirm_password = request.form['confirm_password']

        if password != confirm_password:
            flash("Passwords do not match.", "danger")
            return redirect(url_for('donor_signup'))

        hashed_password = generate_password_hash(password)

        try:
            cursor.execute("INSERT INTO donor_users (username, email, password) VALUES (%s, %s, %s)",
                           (username, email, hashed_password))
            db.commit()
            flash("Donor signup successful!", "success")
            return redirect(url_for('donor_login'))
        except mysql.connector.errors.IntegrityError:
            flash("Email already registered.", "danger")

    return render_template("donor_signup.html")

# ---------- DONOR LOGIN ----------
@app.route('/donor_login', methods=['GET', 'POST'])
def donor_login():
    if request.method == 'POST':
        email = request.form['email']
        password_input = request.form['password']

        cursor.execute("SELECT * FROM donor_users WHERE email = %s", (email,))
        donor = cursor.fetchone()

        if donor and check_password_hash(donor['password'], password_input):
            session['donor_email'] = donor['email']
            session['donor_username'] = donor['username']
            flash("Logged in as donor.", "success")
            return redirect(url_for('donor_dashboard'))
        else:
            flash("Invalid email or password.", "danger")

    return render_template("donor_login.html")

@app.route('/donor_dashboard')
def donor_dashboard():
    if 'donor_email' not in session:
        flash("Please log in to access the dashboard.", "warning")
        return redirect(url_for('donor_login'))

    return render_template("donor_dashboard.html",
                           donor_email=session['donor_email'],
                           donor_username=session['donor_username'])

@app.route('/donor_logout')
def donor_logout():
    session.pop('donor_email', None)
    session.pop('donor_username', None)
    flash("Donor logged out.", "info")
    return redirect(url_for('donor_login'))

# ---------- RECIPIENT SIGNUP ----------
@app.route('/recipient_signup', methods=['GET', 'POST'])
def recipient_signup():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        confirm_password = request.form['confirm_password']

        if password != confirm_password:
            flash("Passwords do not match.", "danger")
            return redirect(url_for('recipient_signup'))

        hashed_password = generate_password_hash(password)

        try:
            cursor.execute("INSERT INTO recipient_users (username, email, password) VALUES (%s, %s, %s)",
                           (username, email, hashed_password))
            db.commit()
            flash("Recipient signup successful!", "success")
            return redirect(url_for('recipient_login'))
        except mysql.connector.errors.IntegrityError:
            flash("Email already registered.", "danger")

    return render_template("recipient_signup.html")

# ---------- RECIPIENT LOGIN ----------
@app.route('/recipient_login', methods=['GET', 'POST'])
def recipient_login():
    if request.method == 'POST':
        email = request.form['email']
        password_input = request.form['password']

        cursor.execute("SELECT * FROM recipient_users WHERE email = %s", (email,))
        recipient = cursor.fetchone()

        if recipient and check_password_hash(recipient['password'], password_input):
            session['recipient_email'] = recipient['email']
            session['recipient_username'] = recipient['username']
            flash("Logged in as recipient.", "success")
            return redirect(url_for('recipient_dashboard'))
        else:
            flash("Invalid email or password.", "danger")

    return render_template("recipient_login.html")

@app.route('/recipient_dashboard', methods=['GET', 'POST'])
def recipient_dashboard():
    if 'recipient_email' not in session:
        flash("Please log in to access the dashboard.", "warning")
        return redirect(url_for('recipient_login'))

    recipient_username = session['recipient_username']
    recipient_email = session['recipient_email']
    donors = []
    suggested_donors = []

    if request.method == 'POST':
        organ = request.form['organ']
        city = request.form['city']
        blood_group = request.form['blood_group']

        cursor.execute("""
            SELECT Name, Blood_Group, City, Email, Contact AS Phone, Organ_Type AS Organ, Consent
            ,Hospital FROM donor_data
            WHERE Organ_Type = %s AND City = %s AND Blood_Group = %s
            LIMIT 10
        """, (organ, city, blood_group))
        donors = cursor.fetchall()

        if not donors:
            cursor.execute("""
                SELECT Name, Blood_Group, City, Email, Contact AS Phone, Organ_Type AS Organ, Consent,Hospital
                FROM donor_data
                WHERE Organ_Type = %s OR City = %s
                LIMIT 30
            """, (organ, city))
            suggested_donors = cursor.fetchall()

    return render_template("recipient_dashboard.html",
                           recipient_username=recipient_username,
                           recipient_email=recipient_email,
                           donors=donors,
                           suggested_donors=suggested_donors)

@app.route('/recipient_logout')
def recipient_logout():
    session.pop('recipient_email', None)
    session.pop('recipient_username', None)
    flash("Recipient logged out.", "info")
    return redirect(url_for('recipient_login'))

# ---------- SEARCH DONOR BY DISTANCE ----------
@app.route('/search_donor', methods=['GET', 'POST'])
def search_donor():
    if request.method == 'GET':
        return render_template("search_donor.html")

    email = request.form['email']
    cursor.execute("SELECT Latitude, Longitude FROM recipient_data WHERE Email = %s", (email,))
    recipient_location = cursor.fetchone()

    if not recipient_location:
        return render_template("search_result.html", message="❌ No recipient found with this email. Please complete your profile first.")

    recipient_lat = float(recipient_location['Latitude'])
    recipient_lon = float(recipient_location['Longitude'])

    cursor.execute("""
        SELECT ID, Name, Email, Contact AS Phone, Latitude, Longitude, Full_Address, Consent
        ,Hospital FROM donor_data
    """)
    donors = cursor.fetchall()

    if not donors:
        return render_template("search_result.html", message="⚠️ No donor data available in the system.")

    nearby_donors = []
    for donor in donors:
        donor_lat = float(donor['Latitude'])
        donor_lon = float(donor['Longitude'])
        distance = haversine(recipient_lat, recipient_lon, donor_lat, donor_lon)

        nearby_donors.append({
            'id': donor['ID'],
            'name': donor['Name'],
            'email': donor['Email'],
            # 'phone': donor['Phone'],
            'address': donor['Full_Address'],
            'latitude': donor_lat,
            'longitude': donor_lon,
            'distance_km': round(distance, 2),
            'maps_link': f"https://www.google.com/maps?q={donor_lat},{donor_lon}",
            'consent': donor['Consent'],
            'hospital': donor['Hospital']
        })

    top_donors = sorted(nearby_donors, key=lambda x: x['distance_km'])[:3]
    return render_template("search_result.html", donors=top_donors)

@app.route('/logout')
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for('home'))

# --- Helper to fetch donor by email ---
# --- Helper to fetch donor by email ---
def get_donor_by_id(donor_id):
    cursor = db.cursor(dictionary=True)
    cursor.execute("""
        SELECT id, Name, Blood_Group, City, Email, Contact AS Phone,
               Organ_Type AS Organ, Consent, Hospital
        FROM donor_data WHERE id = %s
    """, (donor_id,))
    result = cursor.fetchone()
    cursor.close()

    # Debugging output to check what is returned
    print(f"Donor details for ID {donor_id}: {result}")

    if result:
        return {
            "id": result["id"],
            "name": result["Name"],
            "blood_group": result["Blood_Group"],
            "city": result["City"],
            "email": result["Email"],
            "phone": result["Phone"],
            "organ": result["Organ"],
            "consent": result["Consent"],
            "hospital": result["Hospital"]
        }
    return None
@app.route('/prediction_logic', methods=['POST'])
def prediction_logic():
    # Fetch recipient input data from form
    hla_type = request.form.get('hla_type')
    state = request.form.get('state')
    urgency = request.form.get('urgency')
    gender = request.form.get('gender')
    location = request.form.get('location')
    organ = request.form.get('organ')
    blood_group = request.form.get('blood_group')

    # Donor email from the form
    donor_email = request.form.get('donor_email')

    # Fetch donor details using the email
    donor = get_donor_by_email(donor_email)

    if not donor:
        flash("Donor details not found.")
        return redirect(url_for('recipient_dashboard'))

    # Consent logic (assuming donor consent is stored as 0 or 1)
    consent_value = donor['consent']

    # Match prediction logic based on consent
    if consent_value == 1:  # Consent given
        prediction_result = "High"
    elif consent_value == 0:  # No consent
        prediction_result = "Low"
    else:
        prediction_result = "Medium"  # Default value if consent is 'maybe' or other states

    # Logic to process match level prediction based on recipient's data
    match_level = calculate_match(hla_type, state, urgency, gender, location, organ, blood_group, donor)

    # Render the result page with relevant data
    return render_template('prediction_result.html',
                           donor=donor,
                           prediction=prediction_result,
                           match_level=match_level)



@app.route('/donor_details', methods=['GET', 'POST'])
def donor_details():
    if request.method == 'POST':
        # Get the donor email from the form
        donor_email = request.form.get('donor_email')

        # Fetch donor details using the email
        donor = get_donor_by_email(donor_email)

        if donor:
            # If donor found, pass their details to the next page
            return render_template('prediction_form.html', donor=donor)
        else:
            flash("Donor details not found. Please check the email.")
            return redirect(url_for('donor_details'))  # or return to a specific page
    return render_template('donor_form.html')  # This is the form where they enter email

def get_donor_by_email(donor_email):
    # Create a database cursor
    cursor = db.cursor(dictionary=True)
    
    # SQL query to fetch donor details based on the email
    cursor.execute("""
        SELECT id, Name, Blood_Group, City, Email, Contact AS Phone,
               Organ_Type AS Organ, Consent, Hospital
        FROM donor_data WHERE Email = %s
    """, (donor_email,))

    # Fetch the result of the query
    result = cursor.fetchone()

    # Close the database cursor
    cursor.close()

    # Debugging output to check what is returned from the database
    print(f"Donor details for Email {donor_email}: {result}")

    # If a donor is found, return their details as a dictionary
    if result:
        return {
            "id": result["id"],
            "name": result["Name"],
            "blood_group": result["Blood_Group"],
            "city": result["City"],
            "email": result["Email"],
            "phone": result["Phone"],
            "organ": result["Organ"],
            "consent": result["Consent"],
            "hospital": result["Hospital"]
        }
    # If no donor is found, return None
    return None

    #return render_template('prediction_result.html', donor=donor, prediction=prediction)
def calculate_match(hla_type, state, urgency, gender, location, organ, blood_group, donor):
    score = 0

    if donor.get('hla_type') and hla_type and donor['hla_type'].lower() == hla_type.lower():
        score += 2

    if donor.get('state') and state and donor['state'].lower() == state.lower():
        score += 1

    if donor.get('organ') and organ and donor['organ'].lower() == organ.lower():
        score += 2

    if donor.get('blood_group') and blood_group and donor['blood_group'].lower() == blood_group.lower():
        score += 2

    if donor.get('gender') and gender and donor['gender'].lower() == gender.lower():
        score += 1

    if donor.get('location') and location and donor['location'].lower() == location.lower():
        score += 1

    if urgency:
        if urgency.lower() == "high":
            score += 2
        elif urgency.lower() == "medium":
            score += 1

    if score >= 8:
        return "Excellent Match"
    elif score >= 5:
        return "Good Match"
    else:
        return "Low Match"
    
    
    # Dummy admin credentials (for now)
ADMIN_EMAIL = "simhadridf@gmail.com"
ADMIN_PASSWORD = "admin123"

from flask import Flask, render_template, request, redirect, url_for, session, flash

app.secret_key = 'your_secret_key'  # Required for session

@app.route('/admin_login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        if email == 'simhadridf@gmail.com' and password == 'admin@123':
            session['admin_logged_in'] = True
            return redirect(url_for('admin_dashboard'))
        else:
            flash('Invalid credentials. Please try again.', 'danger')
            return render_template('admin_login.html')

    return render_template('admin_login.html')
@app.route('/')
def index():
    return render_template('index.html')

    
    
    
# @app.route('/admin_dashboard')
# def admin_dashboard():
#     if not session.get('admin_logged_in'):
#         flash("Please log in as admin.")
#         return redirect(url_for('admin_login'))

#     return render_template('admin_dashboard.html', recipient_requests=recipient_requests_list)


def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",  # your MySQL password
        database="organ_donation"
    )

@app.route('/admin_dashboard')
def admin_dashboard():
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT rr.*, d.Name, d.Age, d.Gender, d.Blood_Group, d.HLA_Type, d.Contact, d.Email as Donor_Email,
               d.Hospital, d.City as Donor_City, d.State, d.Full_Address
        FROM recipient_request rr
        JOIN donor_data d ON rr.Donor_ID = d.ID
        ORDER BY rr.Request_Date DESC
    """)
    requests = cursor.fetchall()
    cursor.close()
    conn.close()

    return render_template('admin_dashboard.html', requests=requests, sent_info=sent_info)


@app.route('/send_donor_details/<int:request_id>', methods=['GET'])
def send_donor_details(request_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM recipient_requests WHERE id = %s', (request_id,))
        request_data = cursor.fetchone()

        if request_data is None:
            return f"Request ID {request_id} not found"

        # Retrieve the donor details
        donor = get_donor_by_id(request_data['donor_id'])
        
        if donor is None:
            return "Donor not found"

        # Sending email to the recipient
        subject = 'Donor Details Request Fulfilled'
        body = f"""
        Dear Recipient,

        Here are the donor details you requested:

        Donor Name: {donor['name']}
        Donor Email: {donor['email']}
        Organ Needed: {request_data['organ_needed']}
        City: {request_data['city']}
        Prediction: {request_data['prediction']}

        Donor Contact Details:
        Blood Group: {donor['blood_group']}
        HLA Type: {donor['hla_type']}
        Location: {donor['location']}

        Best Regards,
        Admin
        """

        recipient_email = request_data['recipient_email']
        admin_email = 'challamharathi2809@gmail.com'  # Admin email
        admin_password = 'phvcnpkwtfaparow'  # Admin password for sending email

        try:
            server = smtplib.SMTP('smtp.gmail.com', 587)
            server.starttls()
            server.login(admin_email, admin_password)

            msg = MIMEMultipart()
            msg['From'] = admin_email
            msg['To'] = recipient_email
            msg['Subject'] = subject
            msg.attach(MIMEText(body, 'plain'))

            server.sendmail(admin_email, recipient_email, msg.as_string())
            server.quit()

            # Update request status to 'sent'
            cursor.execute('UPDATE donor_requests SET status = "sent" WHERE id = %s', (request_id,))
            conn.commit()

            cursor.close()
            conn.close()

            return f"Donor details successfully sent to {recipient_email}"
        
        except Exception as e:
            return f"Error sending email: {str(e)}"
    except Exception as e:
        return f"Error: {str(e)}"

    
    
    
    
@app.route('/send_donor_info')
def send_donor_info():
    recipient_email = request.args.get('recipient_email')
    donor_id = request.args.get('donor_id')

    donor = get_donor_by_ID(donor_id)
    if not donor:
        return "Donor not found"

     # Already sent check
    if (recipient_email, donor_id) in sent_info:
        return redirect(url_for('admin_dashboard'))

    subject = "Complete Donor Details"
    body = f"""
    Dear Recipient,

    Here are the full details of your matched donor:

    Name: {donor.get('Name')}
    Age: {donor.get('Age')}
    Gender: {donor.get('Gender')}
    Blood Group: {donor.get('Blood_Group')}
    HLA Type: {donor.get('HLA_Type')}
    Organ Type: {donor.get('Organ_Type')}
    Location: {donor.get('Location')}
    Contact: {donor.get('Contact')}
    Address: {donor.get('Full_Address')}
    Email: {donor.get('Email')}
    Hospital: {donor.get('Hospital')}

    Regards,
    Organ Donation Admin
    """

    try:
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login("challamharathi2809@gmail.com", "phvcnpkwtfaparow")
        msg = MIMEMultipart()
        msg['From'] = "challamharathi2809@gmail.com"
        msg['To'] = recipient_email
        msg['Subject'] = subject
        msg.attach(MIMEText(body, 'plain'))
        server.sendmail("challamharathi2809@gmail.com", recipient_email, msg.as_string())
        server.quit()

        # ✅ Mark as sent
        sent_info.add((recipient_email, donor_id))

        # ✅ Redirect back to admin dashboard after success
        return redirect(url_for('admin_dashboard'))

    except Exception as e:
        return f"Failed to send email: {str(e)}"

    
    
def get_donor_by_ID(donor_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM donor_data WHERE id = %s", (donor_id,))
    donor = cursor.fetchone()
    cursor.close()
    conn.close()
    print(donor)  # This helps to debug the donor data
    return donor

    
    
@app.route('/admin_logout')
def admin_logout():
    session.pop('admin_logged_in', None)
    flash("Logged out.")
    return redirect(url_for('admin_login'))



@app.route('/view_contact_requests')
def view_contact_requests():
    if not session.get('admin_logged_in'):
        flash("Unauthorized access.")
        return redirect(url_for('admin_login'))

    # Fetch contact requests from DB (optional for now)
    return render_template('contact_admin.html', requests=[])

from flask import Flask, render_template, request
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
@app.route('/send_request', methods=['GET', 'POST'])
def send_request():
    if request.method == 'POST':
        # Get form data
        recipient_email = request.form.get('recipient_email')
        organ = request.form.get('organ')
        city = request.form.get('city')
        prediction = request.form.get('prediction_logic')
        donor_id = request.form.get('donor_id')

        # Retrieve donor details based on donor_id
        donor = get_donor_by_id(donor_id)
        if donor is None:
            return redirect(url_for('prediction'))

        # Email details
        admin_email = 'challamharathi2809@gmail.com'
        admin_password = 'phvcnpkwtfaparow'

        subject = 'Request for Donor Details'
        body = f"""
        A recipient has requested donor details.

        Recipient Email: {recipient_email}
        Organ Needed: {organ}
        City: {city}
        Prediction Level: {prediction}

        ---- Donor Details ----
        Donor ID: {donor.get('id')}
        Donor Name: {donor.get('name')}
        Donor Email: {donor.get('email')}
        Donor Organ: {donor.get('organ')}
        Donor Location: {donor.get('city')}
        Blood Group: {donor.get('blood_group')}
        HLA Type: {donor.get('hla_type')}
        """

        try:
            # Send email to admin
            server = smtplib.SMTP('smtp.gmail.com', 587)
            server.starttls()
            server.login(admin_email, admin_password)

            msg = MIMEMultipart()
            msg['From'] = admin_email
            msg['To'] = admin_email
            msg['Subject'] = subject
            msg.attach(MIMEText(body, 'plain'))

            server.sendmail(admin_email, admin_email, msg.as_string())
            server.quit()

            # ✅ Insert into recipient_request table
            cursor = db.cursor()
            cursor.execute("""
                INSERT INTO recipient_request 
                (Recipient_Email, Organ_Needed, City, Prediction_Level, Donor_ID) 
                VALUES (%s, %s, %s, %s, %s)
            """, (recipient_email, organ, city, prediction, donor_id))
            db.commit()
            cursor.close()

            # Redirect to recipient dashboard after successful request
            flash("Request sent successfully!", "success")
            return redirect(url_for('recipient_dashboard'))  # Redirect to dashboard page
        except Exception as e:
            return f"Error: {str(e)}"

    

from flask_mail import Mail, Message

app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = 'abhiram09882@gmail.com'  # Replace with your email
app.config['MAIL_PASSWORD'] = 'ghimrdolykuvvrkg'  # Replace with your password

mail = Mail(app)

# Store requests in memory or database
recipient_requests_list = []

@app.route('/contact_admin', methods=['GET', 'POST'])
def contact_admin():
    if request.method == 'POST':
        return redirect(url_for('send_request',
                                recipient_email=request.form['recipient_email'],
                                organ=request.form['organ'],
                                city=request.form['city'],
                                prediction=request.form['prediction'],
                                donor_id=request.form['donor_id'],
                                admin_email=request.form['admin_email']))
    
    donor_id = request.args.get('donor_id')
    recipient_email = request.args.get('recipient_email')
    organ = request.args.get('organ')
    city = request.args.get('city')
    prediction = request.args.get('prediction')

    donor = get_donor_by_id(donor_id) if donor_id else {}

    return render_template('contact_admin.html',
                           donor=donor,
                           recipient_email=recipient_email,
                           organ=organ,
                           city=city,
                           prediction=prediction)

def get_donor_by_id(donor_id):
    cursor = db.cursor(dictionary=True)
    cursor.execute("""
        SELECT id, Name, Blood_Group, City, Email, Contact AS Phone,
               Organ_Type AS Organ, Consent, Hospital
        FROM donor_data WHERE id = %s
    """, (donor_id,))
    result = cursor.fetchone()
    cursor.close()

    # Debugging output to check what is returned
    print(f"Donor details for ID {donor_id}: {result}")

    if result:
        return {
            "id": result["id"],
            "name": result["Name"],
            "blood_group": result["Blood_Group"],
            "city": result["City"],
            "email": result["Email"],
            "phone": result["Phone"],
            "organ": result["Organ"],
            "consent": result["Consent"],
            "hospital": result["Hospital"]
        }
    return None

    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    # admin side 
    


# ---------- RUN SERVER ----------
if __name__ == '__main__':
    app.run(debug=True)
