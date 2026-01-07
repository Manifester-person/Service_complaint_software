import requests


import socketio
from flask_socketio import SocketIO, send, emit
import io
from flask import Flask, render_template, request, flash, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from werkzeug.security import generate_password_hash, check_password_hash
from flask_cors import CORS
from flask import jsonify


app = Flask(__name__)
socketio = SocketIO(app)

CORS(app, resources={r"/*": {"origins": "*"}})

app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://postgres:0000@localhost/inventory_db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'your-very-secure-random-secret-key'

db = SQLAlchemy(app)
migrate = Migrate(app, db)

class TelecallerUser(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    userid = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(512), nullable=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

@app.route('/')
def splash():
    return render_template('intro.html')

@app.route('/users')
def users():
    return render_template('users.html')

@app.route('/telecaller_login.html')
def telecaller_login_page():
    return render_template('telecaller_login.html')

@app.route('/register.html')
def register_page():
    return render_template('register.html')

# @app.route('/telecaller_form')
# def telecaller_form():
#     return render_template('telecaller_form.html')

@app.route('/telecaller_login/login', methods=['POST'])
def telecaller_login():
    userid = request.form['userid']
    password = request.form['password']
    try:
        user = TelecallerUser.query.filter_by(userid=userid).first()
        if user and user.check_password(password):
            flash("Login successful!", "success")
            return redirect(url_for('telecaller_form'))  # Redirect to telecaller_form.html
        else:
            flash("Invalid user ID or password.", "error")
            return redirect(url_for('telecaller_login_page'))
    except Exception as e:
        flash("An error occurred during login. Please try again.", "error")
        return redirect(url_for('telecaller_login_page'))



@app.route('/telecaller_login/register', methods=['POST'])
def telecaller_register():
    userid = request.form['userid']
    password = request.form['password']
    if TelecallerUser.query.filter_by(userid=userid).first():
        flash("User ID already exists.", "error")
        return redirect(url_for('register_page'))
    new_user = TelecallerUser(userid=userid)
    new_user.set_password(password)
    db.session.add(new_user)
    db.session.commit()
    flash("User registered successfully!", "success")
    return redirect(url_for('telecaller_login_page'))


import uuid
from datetime import datetime, date

# class Complaint(db.Model):
#     id = db.Column(db.Integer, primary_key=True)
#     customer_complaint_id = db.Column(db.String(20), unique=True, nullable=False)
#     docket_id = db.Column(db.String(20), unique=True, nullable=False)
#     name = db.Column(db.String(100), nullable=False)
#     contact_number = db.Column(db.String(10), nullable=False)
#     battery_sn = db.Column(db.String(50), nullable=False)
#     dealer = db.Column(db.String(100), nullable=False)
#     address = db.Column(db.Text, nullable=False)
#     description = db.Column(db.Text, nullable=False)
#     date_of_purchase = db.Column(db.Date, nullable=False)
#     date_of_problem_detection = db.Column(db.Date, nullable=False)
#     status = db.Column(db.String(20), default='Open')
#     timestamp = db.Column(db.DateTime, default=db.func.now())
#
#     additional_problems = db.Column(db.Text)
#     changed_components = db.Column(db.Text)
#     final_status = db.Column(db.String(20), default='Pending')
#     assigned = db.Column(db.Boolean, default=False)
#
#     engineer_complaint_id = db.Column(db.String(100), nullable=True)
#     service_date = db.Column(db.Date, nullable=True)

class Complaint(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    customer_complaint_id = db.Column(db.String(20), unique=False, nullable=False)
    docket_id = db.Column(db.String(20), unique=False, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    contact_number = db.Column(db.String(10), nullable=False)
    battery_sn = db.Column(db.String(50), nullable=False)
    dealer = db.Column(db.String(100), nullable=False)
    district = db.Column(db.String(50), nullable=False)  # 🔥 NEW DISTRICT FIELD
    address = db.Column(db.Text, nullable=False)
    description = db.Column(db.Text, nullable=False)
    date_of_purchase = db.Column(db.Date, nullable=False)
    date_of_problem_detection = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(20), default='Open')
    timestamp = db.Column(db.DateTime, default=db.func.now())

    additional_problems = db.Column(db.Text)
    changed_components = db.Column(db.Text)
    final_status = db.Column(db.String(20), default='Pending')
    assigned = db.Column(db.Boolean, default=False)

    engineer_complaint_id = db.Column(db.String(100), nullable=True)
    engineer_id = db.Column(db.String(100), nullable=True)
    service_date = db.Column(db.Date, nullable=True)




# @app.route('/telecaller_form', methods=['GET', 'POST'])
# def telecaller_form():
#     if request.method == 'POST':
#         try:
#             import uuid
#
#             # ✅ AUTO-GENERATE UNIQUE customer_complaint_id
#             customer_complaint_id = request.form.get('customer_complaint_id')
#             docket_id = request.form.get('docket_id')
#
#             complaint = Complaint(
#                 customer_complaint_id=customer_complaint_id,
#                 docket_id=docket_id,
#                 name=request.form['name'].strip(),
#                 contact_number=request.form['contact_number'].strip(),
#                 battery_sn=request.form['battery_sn'].strip(),
#                 dealer=request.form.get('dealer', 'Other'),
#                 district=request.form['district'].strip(),
#                 address=request.form['address'].strip(),
#                 description=request.form['description'].strip(),
#                 date_of_purchase=datetime.strptime(request.form['date_of_purchase'], '%Y-%m-%d').date(),
#                 date_of_problem_detection=datetime.strptime(request.form['date_of_problem_detection'],
#                                                             '%Y-%m-%d').date(),
#                 status='Open'
#             )
#             db.session.add(complaint)
#             db.session.commit()
#
#             print(f"✅ NEW COMPLAINT: {customer_complaint_id} | Docket: {docket_id}")
#             flash(f"✅ Success! ID: {customer_complaint_id} | Docket: {docket_id}", "success")
#             return redirect(url_for('telecaller_form'))
#
#         except Exception as e:
#             db.session.rollback()
#             print(f"❌ TELECALLER ERROR: {e}")
#             flash(f"❌ Error: {str(e)}", "error")
#             return redirect(url_for('telecaller_form'))
#
#     return render_template('telecaller_form.html')


@app.route('/telecaller_form', methods=['GET', 'POST'])
def telecaller_form():
    if request.method == 'POST':
        try:
            from datetime import datetime

            # 🔥 LAST DOCKET ID SE INCREMENT
            last_complaint = Complaint.query.order_by(Complaint.id.desc()).first()
            if last_complaint and last_complaint.docket_id:
                last_num = int(last_complaint.docket_id.split('-')[-1])
                docket_id = f"ATPL-{last_num + 1:03d}"
            else:
                docket_id = "ATPL-001"

            # 🔥 CUSTOMER COMPLAINT ID (Date-based)
            date_prefix = datetime.now().strftime("%m%d%y")
            today_complaints = Complaint.query.filter(
                Complaint.customer_complaint_id.like(f"ATPL{date_prefix}%")
            ).order_by(Complaint.customer_complaint_id.desc()).first()

            if today_complaints and today_complaints.customer_complaint_id:
                last_counter = int(today_complaints.customer_complaint_id[-1])
                customer_complaint_id = f"ATPL{date_prefix}{last_counter + 1}"
            else:
                customer_complaint_id = f"ATPL{date_prefix}1"

            complaint = Complaint(
                customer_complaint_id=customer_complaint_id,
                docket_id=docket_id,
                name=request.form['name'].strip(),
                contact_number=request.form['contact_number'].strip(),
                battery_sn=request.form['battery_sn'].strip().upper(),
                dealer=request.form.get('dealer', 'Other'),
                district=request.form['district'].strip(),
                address=request.form['address'].strip(),
                description=request.form['description'].strip(),
                date_of_purchase=datetime.strptime(request.form['date_of_purchase'], '%Y-%m-%d').date(),
                date_of_problem_detection=datetime.strptime(request.form['date_of_problem_detection'],
                                                            '%Y-%m-%d').date(),
                status=request.form.get('status', 'Open')
            )

            db.session.add(complaint)
            db.session.commit()

            print(f"✅ SAVED: {customer_complaint_id} | {docket_id}")

            return jsonify({
                "status": "success",
                "customer_complaint_id": customer_complaint_id,
                "docket_id": docket_id,
                "message": "Complaint registered successfully!"
            })

        except Exception as e:
            db.session.rollback()
            print(f"❌ ERROR: {e}")
            return jsonify({"error": str(e)}), 500

    return render_template('telecaller_form.html')


@app.route('/telecaller_submit', methods=['POST'])
def telecaller_submit():
    try:
        import uuid

        customer_complaint_id = f"ATPL{uuid.uuid4().hex[:8].upper()}"
        docket_id = request.form['docket_id'].strip()

        complaint = Complaint(
            customer_complaint_id=customer_complaint_id,
            docket_id=docket_id,
            name=request.form['name'].strip(),
            contact_number=request.form['contact_number'].strip(),
            battery_sn=request.form['battery_sn'].strip(),
            dealer=request.form.get('dealer', 'Other'),
            district=request.form.get('district', 'Durgapur'),
            address=request.form['address'].strip(),
            description=request.form['description'].strip(),
            date_of_purchase=datetime.strptime(request.form.get('date_of_purchase', '2025-12-30'), '%Y-%m-%d').date(),
            date_of_problem_detection=datetime.strptime(request.form.get('date_of_problem_detection', '2025-12-30'),
                                                        '%Y-%m-%d').date(),
            status='Open'
        )

        db.session.add(complaint)
        db.session.commit()

        return jsonify({
            "status": "success",
            "id": customer_complaint_id,
            "message": f"Complaint {customer_complaint_id} created!"
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500



@app.route('/service_head_form', methods=['GET', 'POST'])
def service_head_form():
    if request.method == 'POST':
        print("🔍 FORM DATA:", dict(request.form))  # DEBUG
        docket_id = request.form['docket_id']
        engineer_id = request.form.get('engineer_id')
        print(f"🔍 DOCKET: {docket_id}, ENGINEER: {engineer_id}")  # DEBUG

        complaint = Complaint.query.filter_by(docket_id=docket_id).first()
        if complaint and engineer_id:
            complaint.engineer_id = engineer_id
            complaint.assigned = True
            db.session.commit()
            print(f"✅ SAVED {engineer_id} to {docket_id}")
            flash(f"✅ Assigned to {engineer_id}", "success")
        elif not engineer_id:
            print("❌ NO ENGINEER_ID IN FORM!")
            flash("❌ Select engineer first!", "error")

        return redirect(url_for('service_head_form'))
    # GET logic unchanged
    complaints = Complaint.query.order_by(Complaint.timestamp.desc()).all()
    engineers = Engineer.query.filter_by(is_active=True).order_by(Engineer.created_at.desc()).all()

    battery_counts = db.session.query(
        Complaint.battery_sn,
        db.func.count(Complaint.id).label('count')
    ).group_by(Complaint.battery_sn).all()

    battery_duplicate_map = {item[0]: item[1] > 1 for item in battery_counts}

    return render_template('service_head_form.html',
                           complaints=complaints,
                           engineers=engineers,
                           battery_duplicate_map=battery_duplicate_map)




class ServiceHeadUser(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    userid = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(512), nullable=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)



@app.route('/service_head_login.html')
def service_head_login_page():
    return render_template('service_head_login.html')


@app.route('/service_head_register.html')
def service_head_register_page():
    return render_template('service_head_register.html')


@app.route('/service_head_login/login', methods=['POST'])
def service_head_login():
    userid = request.form['userid']
    password = request.form['password']
    try:
        user = ServiceHeadUser.query.filter_by(userid=userid).first()
        if user and user.check_password(password):
            flash("Login successful!", "success")
            return redirect(url_for('service_head_form'))
        else:
            flash("Invalid user ID or password.", "error")
            return redirect(url_for('service_head_login_page'))
    except Exception as e:
        flash("An error occurred during login. Please try again.", "error")
        return redirect(url_for('service_head_login_page'))

@app.route('/service_head_login/register', methods=['POST'])
def service_head_register():
    userid = request.form['userid']
    password = request.form['password']
    if ServiceHeadUser.query.filter_by(userid=userid).first():
        flash("User ID already exists.", "error")
        return redirect(url_for('service_head_register_page'))
    new_user = ServiceHeadUser(userid=userid)
    new_user.set_password(password)
    db.session.add(new_user)
    db.session.commit()
    flash("User registered successfully!", "success")
    return redirect(url_for('service_head_login_page'))



#

class AdminUser(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    userid = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(512), nullable=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


@app.route('/admin_login.html')
def admin_login_page():
    return render_template('admin_login.html')

@app.route('/admin_register.html')
def admin_register_page():
    return render_template('admin_register.html')


@app.route('/admin_form')
def admin_form():
    complaints = Complaint.query.order_by(Complaint.timestamp.desc()).all()
    engineers = Engineer.query.all()

    # 🔥 BATTERY DUPLICATE DETECTION
    battery_counts = db.session.query(
        Complaint.battery_sn,
        db.func.count(Complaint.id).label('count')
    ).group_by(Complaint.battery_sn).all()
    battery_duplicate_map = {item[0]: item[1] > 1 for item in battery_counts}

    return render_template('admin_form.html',
                           complaints=complaints,
                           engineers=engineers,
                           battery_duplicate_map=battery_duplicate_map,  # 🔥 ADD THIS
                           view_only=True)





@app.route('/admin_login/login', methods=['POST'])
def admin_login():
    userid = request.form['userid']
    password = request.form['password']
    try:
        user = AdminUser.query.filter_by(userid=userid).first()
        if user and user.check_password(password):
            flash("Login successful!", "success")
            return redirect(url_for('admin_form'))  # ✅ Already correct
        else:
            flash("Invalid user ID or password.", "error")
            return redirect(url_for('admin_login_page'))
    except Exception as e:
        flash("An error occurred during login. Please try again.", "error")
        return redirect(url_for('admin_login_page'))



@app.route('/admin_login/register', methods=['POST'])
def admin_register():
    userid = request.form['userid']
    password = request.form['password']
    if AdminUser.query.filter_by(userid=userid).first():
        flash("User ID already exists.", "error")
        return redirect(url_for('admin_register_page'))
    new_user = AdminUser(userid=userid)
    new_user.set_password(password)
    db.session.add(new_user)
    db.session.commit()
    flash("User registered successfully!", "success")
    return redirect(url_for('admin_login_page'))




#

class ServiceEngineerUser(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    userid = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(512), nullable=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)





@app.route('/service_engineer_form')
def service_engineer_form():
    complaints = Complaint.query.filter(
        Complaint.assigned == True,
        Complaint.engineer_id.isnot(None),
        Complaint.engineer_id != ''
    ).order_by(Complaint.timestamp.desc()).all()

    # 🔥 ये 2 lines add करो
    for complaint in complaints:
        complaint.service_date_formatted = complaint.service_date.strftime('%Y-%m-%d') if complaint.service_date else ''
        complaint.engineer_complaint_id_display = complaint.engineer_complaint_id or ''

    print(f"🔍 SERVICE ENGINEER: {len(complaints)} complaints found")
    return render_template('service_engineer_form.html', complaints=complaints)






@app.route('/service_engineer_login.html')
def service_engineer_login_page():
    return render_template('service_engineer_login.html')


@app.route('/service_engineer_register.html')
def service_engineer_register_page():
    return render_template('service_engineer_register.html')


@app.route('/service_engineer_login/login', methods=['POST'])
def service_engineer_login():
    userid = request.form['userid']
    password = request.form['password']
    try:
        user = ServiceEngineerUser.query.filter_by(userid=userid).first()
        if user and user.check_password(password):
            flash("Login successful!", "success")
            return redirect(url_for('service_engineer_form'))
        else:
            flash("Invalid user ID or password.", "error")
            return redirect(url_for('service_engineer_login_page'))
    except Exception as e:
        flash("An error occurred during login. Please try again.", "error")
        return redirect(url_for('service_engineer_login_page'))

@app.route('/service_engineer_login/register', methods=['POST'])
def service_engineer_register():
    userid = request.form['userid']
    password = request.form['password']
    if ServiceEngineerUser.query.filter_by(userid=userid).first():
        flash("User ID already exists.", "error")
        return redirect(url_for('service_engineer_register_page'))
    new_user = ServiceEngineerUser(userid=userid)
    new_user.set_password(password)
    db.session.add(new_user)
    db.session.commit()
    flash("User registered successfully!", "success")
    return redirect(url_for('service_engineer_login_page'))


@app.route('/update_complaint_field', methods=['POST'])
def update_complaint_field():
    data = request.get_json()
    complaint = Complaint.query.get(data['complaint_id'])
    if complaint:
        setattr(complaint, data['field'], data['value'])
        db.session.commit()
        return jsonify({'success': True})
    return jsonify({'success': False}), 404



import json

GOOGLE_SCRIPT_URL = "https://script.google.com/macros/s/AKfycbxxRK8mR52kN7GJBcIkexWWwmRt0sHpKl8s4raE-XFaewLDf8lWhSVypHR_NDzOoyBusg/exec"


@app.route('/mark_complaint_done', methods=['POST'])
def mark_complaint_done():
    data = request.get_json()
    complaint_id = data['complaint_id']
    engineer_complaint_id = data['engineer_complaint_id']

    complaint = Complaint.query.get(complaint_id)

    # Check if complaint exists and IDs match
    if not complaint or complaint.customer_complaint_id != engineer_complaint_id:
        return jsonify({'success': False, 'message': 'Complaint ID mismatch!'}), 400

    complaint.final_status = 'Closed'
    complaint.engineer_complaint_id = engineer_complaint_id  # Also save this
    db.session.commit()

    try:
        update_data = {
            'action': 'update_status',
            'customer_complaint_id': complaint.customer_complaint_id,
            'docket_id': complaint.docket_id,
            'status': 'Closed'
        }

        response = requests.post(GOOGLE_SCRIPT_URL, data=update_data, timeout=10)
        print(f"Google Sheet update status: {response.status_code} - {response.text}")

    except Exception as e:
        print(f"Google Sheet update failed: {str(e)}")

    return jsonify({'success': True, 'message': 'Complaint marked as Closed!'})


#
import uuid
from datetime import datetime


# ✅ Your existing Engineer model (perfect)
class Engineer(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    engineer_id = db.Column(db.String(20), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(15), nullable=False)
    email = db.Column(db.String(120))
    specialization = db.Column(db.String(50))
    service_area = db.Column(db.String(100), nullable=False)
    created_at = db.Column(db.DateTime, default=db.func.now())
    is_active = db.Column(db.Boolean, default=True)


# ✅ Your existing add_engineer (perfect - no changes needed)
@app.route('/add_engineer', methods=['POST'])
def add_engineer():
    try:
        data = request.get_json()
        if Engineer.query.filter_by(engineer_id=data['engineer_id']).first():
            return jsonify({'success': False, 'message': 'Engineer ID already exists!'}), 400

        new_engineer = Engineer(**data)
        db.session.add(new_engineer)
        db.session.commit()

        return jsonify({
            'success': True,
            'message': f'Engineer "{data["name"]}" added successfully!',
            'engineer_id': data['engineer_id']
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500


@app.route('/get_engineers', methods=['GET'])
def get_engineers():
    try:
        engineers = Engineer.query.filter_by(is_active=True) \
            .order_by(Engineer.created_at.desc()) \
            .all()

        engineers_list = [{
            'engineer_id': e.engineer_id,
            'name': e.name,
            'phone': e.phone,
            'email': e.email,
            'specialization': e.specialization,
            'service_area': e.service_area,
            'created_at': e.created_at.isoformat() if e.created_at else None
        } for e in engineers]

        return jsonify({
            'success': True,
            'engineers': engineers_list,
            'total_count': len(engineers_list)
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error fetching engineers: {str(e)}',
            'engineers': []
        }), 500




@app.route('/webhook/new-sheet-complaint', methods=['POST'])
def new_sheet_complaint_webhook():
    try:
        data = request.get_json()
        print(f"🔥 NEW SHEET COMPLAINT: {data['customer_complaint_id']}")

        # Check if already exists in DB (duplicate prevent)
        existing = Complaint.query.filter_by(
            customer_complaint_id=data['customer_complaint_id']
        ).first()

        if existing:
            print(f"⚠️ Already exists: {data['customer_complaint_id']}")
            return jsonify({'success': True, 'message': 'Already in DB'})

        # New complaint create karo
        complaint = Complaint(
            customer_complaint_id=data['customer_complaint_id'],
            docket_id=data['docket_id'],
            name=data['name'],
            contact_number=data['contact_number'],
            battery_sn=data['battery_sn'],
            dealer=data['dealer'],
            district=data['district'],
            address=data['address'],
            description=data['description'],
            date_of_purchase=datetime.strptime(data['date_of_purchase'], '%Y-%m-%d').date() if data[
                'date_of_purchase'] else date.today(),
            date_of_problem_detection=datetime.strptime(data['date_of_problem_detection'], '%Y-%m-%d').date() if data[
                'date_of_problem_detection'] else date.today(),
            status=data.get('status', 'Open')
        )

        db.session.add(complaint)
        db.session.commit()

        print(f"✅ SAVED TO DB: {data['customer_complaint_id']} | District: {data['district']}")
        flash(f"✅ Sheet se DB sync: {data['customer_complaint_id']}", "success")

        # Real-time notification sabko
        socketio.emit('new_complaint_synced', {
            'customer_complaint_id': data['customer_complaint_id'],
            'docket_id': data['docket_id']
        })

        return jsonify({'success': True, 'saved': data['customer_complaint_id']})

    except Exception as e:
        print(f"❌ Webhook error: {str(e)}")
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

from pyngrok import ngrok

if __name__ == '__main__':
    with app.app_context():
        db.create_all()

    # 🔥 NGROK SAFE RESTART
    print("🔄 Killing old ngrok tunnels...")
    ngrok.kill()

    # try:
    #     public_url = ngrok.connect(8089)
    #     print(f"✅ Ngrok URL: {public_url}")
    #     print(f"📱 Webhook URL: {public_url}/webhook/new-sheet-complaint")
    # except Exception as e:
    #     print(f"⚠️ Ngrok failed: {e}")
    #     print("💡 Manual ngrok: ngrok http 8089")

    app.run(host="0.0.0.0", port=8089, debug=True)


