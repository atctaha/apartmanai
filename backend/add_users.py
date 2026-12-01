from app import create_app
from models import db, User
from werkzeug.security import generate_password_hash

app = create_app()

with app.app_context():
    # Admin Kullanıcı Ekleme
    admin = User.query.filter_by(email='admin@aptisafe.com').first()
    if not admin:
        admin = User(
            name='Yönetici Ahmet', 
            email='admin@aptisafe.com', 
            password=generate_password_hash('admin123'), 
            role='admin'
        )
        db.session.add(admin)
        print("Admin user created (admin@aptisafe.com) - Şifre: admin123")
    else:
        print("Admin user already exists.")
    
    # Sakin (Resident) Kullanıcı Ekleme
    resident = User.query.filter_by(email='user@aptisafe.com').first()
    if not resident:
        resident = User(
            name='Ayşe Kaya', 
            email='user@aptisafe.com', 
            password=generate_password_hash('user123'), 
            apartment_number='D.3', 
            role='resident'
        )
        db.session.add(resident)
        print("Resident user created (user@aptisafe.com) - Şifre: user123")
    else:
        print("Resident user already exists.")
        
    db.session.commit()
    print("İşlem tamamlandı!")
