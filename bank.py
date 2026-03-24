from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy

# ---- APP SETUP ----
app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///bloodbank.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# ---- DATABASE MODELS ----

class Hospital(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    city = db.Column(db.String(100), nullable=False)

class Donor(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    blood_type = db.Column(db.String(5), nullable=False)

class Stock(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    blood_type = db.Column(db.String(5), nullable=False)
    quantity = db.Column(db.Integer, default=0)

class RequestBlood(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    blood_type = db.Column(db.String(5))
    city = db.Column(db.String(100))
    status = db.Column(db.String(50), default="Pending")

# ---- CREATE TABLES ----

@app.before_first_request
def create_tables():
    db.create_all()

# ---- ROUTES ----

@app.route("/")
def home():
    return jsonify({"message": "Blood Bank Management API Running 🩸"})

# Hospital Registration
@app.route("/hospital/register", methods=["POST"])
def register_hospital():
    data = request.get_json(force=True)
    hospital = Hospital(name=data['name'], city=data['city'])
    db.session.add(hospital)
    db.session.commit()
    return jsonify({"message": "Hospital registered successfully"})

# Donor Registration
@app.route("/donor/register", methods=["POST"])
def register_donor():
    data = request.get_json(force=True)
    donor = Donor(name=data['name'], blood_type=data['blood_type'])
    db.session.add(donor)
    db.session.commit()
    return jsonify({"message": "Donor registered successfully"})

# Update Blood Stock
@app.route("/stock/update", methods=["POST"])
def update_stock():
    data = request.get_json(force=True)
    stock = Stock.query.filter_by(blood_type=data["blood_type"]).first()
    if stock:
        stock.quantity += data["quantity"]
    else:
        stock = Stock(blood_type=data["blood_type"], quantity=data["quantity"])
    db.session.add(stock)
    db.session.commit()
    return jsonify({"message": "Stock updated", "blood_type": stock.blood_type, "quantity": stock.quantity})

# View All Stock
@app.route("/stock", methods=["GET"])
def view_stock():
    stocks = Stock.query.all()
    result = [{"blood_type": s.blood_type, "quantity": s.quantity} for s in stocks]
    return jsonify(result)

# Send Blood Request
@app.route("/request/send", methods=["POST"])
def send_request():
    data = request.get_json(force=True)
    new_req = RequestBlood(name=data["name"], blood_type=data["blood_type"], city=data["city"])
    db.session.add(new_req)
    db.session.commit()
    return jsonify({"message": "Request sent", "request_id": new_req.id})

# View All Requests
@app.route("/requests", methods=["GET"])
def view_requests():
    reqs = RequestBlood.query.all()
    return jsonify([ {"id": r.id, "name": r.name, "blood_type": r.blood_type, "city": r.city, "status": r.status} for r in reqs ])

# Update Request Status
@app.route("/requests/update/<int:req_id>", methods=["POST"])
def update_request(req_id):
    data = request.get_json(force=True)
    r = RequestBlood.query.get(req_id)
    if not r:
        return jsonify({"error": "Request not found"}), 404

    if data.get("status") == "Approved":
        stock = Stock.query.filter_by(blood_type=r.blood_type).first()
        if not stock or stock.quantity < 1:
            return jsonify({"error": "Insufficient stock"}), 400
        stock.quantity -= 1
        r.status = "Approved"
        db.session.add(stock)

    else:
        r.status = data.get("status", r.status)

    db.session.commit()
    return jsonify({"message": "Status updated", "status": r.status})

# ---- RUN ----

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0")
