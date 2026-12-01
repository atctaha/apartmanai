# -*- coding: utf-8 -*-
"""
Seed database with sample data for testing
"""
import sys
import os
from datetime import datetime, timedelta

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app
from config.database import db
from app.models.user import User
from app.models.apartment import Apartment
from app.models.announcement import Announcement
from app.models.complaint import Complaint, ComplaintResponse
from app.models.payment import Payment
from app.models.expense import Expense
from app.utils.helpers import hash_password


def seed_data():
    """Seed database with sample data"""
    print("=" * 50)
    print("SEEDING DATABASE WITH SAMPLE DATA")
    print("=" * 50)

    app = create_app()

    with app.app_context():
        print("\n[1] Creating apartments...")

        # Create apartments
        apartments = []
        blocks = ['A', 'B', 'C']
        for block in blocks:
            for floor in range(1, 6):  # 5 floors
                for door in range(1, 5):  # 4 apartments per floor
                    apt = Apartment(
                        apartment_number=f"{block}-{floor}0{door}",
                        floor=floor,
                        block=block,
                        size_m2=100.0 + (floor * 5),
                        is_occupied=False
                    )
                    apartments.append(apt)
                    db.session.add(apt)

        db.session.commit()
        print(f"   Created {len(apartments)} apartments")

        print("\n[2] Creating manager user...")

        # Create manager
        manager = User(
            email="manager@apartman.com",
            password_hash=hash_password("manager123"),
            full_name="Ahmet Yilmaz",
            phone="05551234567",
            role='manager',
            apartment_id=None,
            is_active=True
        )
        db.session.add(manager)
        db.session.commit()
        print(f"   Manager created - Email: manager@apartman.com, Password: manager123")

        print("\n[3] Creating resident users...")

        # Create residents
        residents = []
        resident_names = [
            ("Ayse Demir", "05551234501"),
            ("Mehmet Kaya", "05551234502"),
            ("Fatma Celik", "05551234503"),
            ("Ali Yildiz", "05551234504"),
            ("Zeynep Arslan", "05551234505"),
        ]

        for i, (name, phone) in enumerate(resident_names):
            resident = User(
                email=f"resident{i+1}@apartman.com",
                password_hash=hash_password("resident123"),
                full_name=name,
                phone=phone,
                role='resident',
                apartment_id=apartments[i].id,
                is_active=True
            )
            residents.append(resident)
            db.session.add(resident)

            # Mark apartment as occupied
            apartments[i].is_occupied = True

        db.session.commit()
        print(f"   Created {len(residents)} residents")
        print(f"   All residents have password: resident123")

        print("\n[4] Creating announcements...")

        # Create announcements
        announcements_data = [
            {
                "title": "Elektrik Kesintisi",
                "content": "Yarin saat 10:00 - 12:00 arasi elektrik bakimi yapilacaktir.",
                "priority": "high"
            },
            {
                "title": "Aidat Odemesi Hatirlatmasi",
                "content": "Aylik aidat odemelerinizi 5'ine kadar yapmayı unutmayiniz.",
                "priority": "medium"
            },
            {
                "title": "Site Genel Kurul Toplantisi",
                "content": "Site genel kurul toplantisi 15 Mart Cumartesi gunu saat 14:00'te yapilacaktir.",
                "priority": "urgent"
            }
        ]

        for ann_data in announcements_data:
            announcement = Announcement(
                title=ann_data["title"],
                content=ann_data["content"],
                priority=ann_data["priority"],
                created_by=manager.id,
                is_active=True
            )
            db.session.add(announcement)

        db.session.commit()
        print(f"   Created {len(announcements_data)} announcements")

        print("\n[5] Creating complaints...")

        # Create complaints
        complaints_data = [
            {
                "title": "Asansor Bozuk",
                "description": "B blok asansoru çalışmiyor, acil bakima ihtiyac var.",
                "category": "maintenance",
                "user": residents[0]
            },
            {
                "title": "Gurultu Sorun",
                "description": "Ust kattaki komsu gece geç saatlerde gurultu yapiyor.",
                "category": "noise",
                "user": residents[1]
            },
            {
                "title": "Temizlik Sorunu",
                "description": "Giris katindaki ortak alan 3 gundir temizlenmiyor.",
                "category": "cleanliness",
                "user": residents[2]
            }
        ]

        for comp_data in complaints_data:
            complaint = Complaint(
                title=comp_data["title"],
                description=comp_data["description"],
                category=comp_data["category"],
                user_id=comp_data["user"].id,
                status='pending'
            )
            db.session.add(complaint)
            db.session.commit()

            # Add response to first complaint
            if comp_data["category"] == "maintenance":
                response = ComplaintResponse(
                    complaint_id=complaint.id,
                    response="Asansor teknisyeni cagrildi, yarin sabah bakima gelecek.",
                    responder_id=manager.id
                )
                db.session.add(response)
                complaint.status = 'in_progress'

        db.session.commit()
        print(f"   Created {len(complaints_data)} complaints")

        print("\n[6] Creating payments...")

        # Create payments for residents
        current_date = datetime.now()
        for resident in residents:
            # Current month payment (pending)
            payment = Payment(
                user_id=resident.id,
                apartment_id=resident.apartment_id,
                payment_type='monthly_fee',
                amount=500.00,
                payment_month=current_date.date(),
                status='pending'
            )
            db.session.add(payment)

            # Last month payment (paid)
            last_month = current_date - timedelta(days=30)
            payment_paid = Payment(
                user_id=resident.id,
                apartment_id=resident.apartment_id,
                payment_type='monthly_fee',
                amount=500.00,
                payment_month=last_month.date(),
                status='paid',
                paid_at=last_month + timedelta(days=3),
                transaction_id=f"TXN-{resident.id}123456"
            )
            db.session.add(payment_paid)

        db.session.commit()
        print(f"   Created payments for {len(residents)} residents")

        print("\n[7] Creating expenses...")

        # Create expenses
        expenses_data = [
            {
                "title": "Elektrik Faturasi",
                "category": "electricity",
                "amount": 2500.00,
                "description": "Ocak ayi elektrik faturasi"
            },
            {
                "title": "Su Faturasi",
                "category": "water",
                "amount": 1200.00,
                "description": "Ocak ayi su faturasi"
            },
            {
                "title": "Temizlik Personeli",
                "category": "cleaning",
                "amount": 3000.00,
                "description": "Temizlik personeli maasi"
            },
            {
                "title": "Asansor Bakimi",
                "category": "repair",
                "amount": 1500.00,
                "description": "Asansor bakim ucreti"
            }
        ]

        for exp_data in expenses_data:
            expense = Expense(
                title=exp_data["title"],
                category=exp_data["category"],
                amount=exp_data["amount"],
                expense_date=(current_date - timedelta(days=15)).date(),
                description=exp_data["description"],
                uploaded_by=manager.id,
                ai_analyzed=False
            )
            db.session.add(expense)

        db.session.commit()
        print(f"   Created {len(expenses_data)} expenses")

        print("\n" + "=" * 50)
        print("DATABASE SEEDED SUCCESSFULLY!")
        print("=" * 50)
        print("\nSUMMARY:")
        print(f"   - Apartments: {len(apartments)}")
        print(f"   - Manager: 1")
        print(f"   - Residents: {len(residents)}")
        print(f"   - Announcements: {len(announcements_data)}")
        print(f"   - Complaints: {len(complaints_data)}")
        print(f"   - Payments: {len(residents) * 2}")
        print(f"   - Expenses: {len(expenses_data)}")
        print("\nLOGIN CREDENTIALS:")
        print("   Manager:")
        print("     Email: manager@apartman.com")
        print("     Password: manager123")
        print("\n   Residents:")
        print("     Email: resident1@apartman.com to resident5@apartman.com")
        print("     Password: resident123")
        print("=" * 50)


if __name__ == '__main__':
    seed_data()
