from flask import Flask, render_template, request, flash, redirect, url_for, session
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = 'kindergruppe_prestige_veoma_tajni_kljuc'

# Podešavanje foldera za slike
UPLOAD_FOLDER = 'static/images'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Memorija za čuvanje kontakt poruka (u realnoj aplikaciji ovo bi bila baza, ali za ovo radi savršeno)
CONTACT_MESSAGES = []

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/gallery')
def gallery():
    images = []
    if os.path.exists(app.config['UPLOAD_FOLDER']):
        files = os.listdir(app.config['UPLOAD_FOLDER'])
        images = [img for img in files if allowed_file(img) and img.lower() != 'bg.jpg']
    return render_template('gallery.html', images=images)

@app.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        phone = request.form.get('phone') # Preuzimamo i broj telefona
        message = request.form.get('message')
        
        # Čuvamo poruku u našu listu poruka
        if name and message:
            CONTACT_MESSAGES.append({
                'name': name,
                'email': email,
                'phone': phone,
                'message': message
            })
        
        flash(f'Vielen Dank, {name}! Ihre Nachricht wurde erfolgreich gesendet.', 'success')
        return redirect(url_for('contact'))
        
    return render_template('contact.html')

# --- ADMIN SEKCIJA ---

@app.route('/admin', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        password = request.form.get('password')
        if password == '123456':  # Admin šifra
            session['logged_in'] = True
            return redirect(url_for('admin_dashboard'))
        else:
            flash('Falsches Passwort!', 'danger')
            
    return render_template('admin_login.html')

@app.route('/admin/dashboard', methods=['GET', 'POST'])
def admin_dashboard():
    if not session.get('logged_in'):
        return redirect(url_for('admin_login'))
        
    if request.method == 'POST':
        # Provjeravamo da li je poslat fajl za galeriju ili komanda za brisanje poruke
        if 'file' in request.files:
            file = request.files['file']
            if file.filename != '' and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                flash('Bild erfolgreich hochgeladen!', 'success')
                return redirect(url_for('admin_dashboard'))
            elif file.filename != '':
                flash('Keine gültige Bilddatei ausgewählt', 'danger')
                return redirect(request.url)
                
    return render_template('admin_dashboard.html', messages=CONTACT_MESSAGES)

@app.route('/admin/logout')
def admin_logout():
    session.pop('logged_in', None)
    return redirect(url_for('admin_login'))

if __name__ == '__main__':
    app.run(debug=True)