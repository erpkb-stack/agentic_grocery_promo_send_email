"""
Seed the database with sample Indian grocery products, customers, and festival calendar.
Run: python seed_data.py
"""
from app import create_app, db
from app.models import Product, Customer, FestivalCalendar
from datetime import date

app = create_app()

PRODUCTS = [
    # Rice & Grains
    {"name": "Daawat Basmati Rice 10lb", "name_hindi": "दावत बासमती चावल", "category": "Rice & Grains", "sku": "RG001", "unit": "pack", "price": 14.99, "cost_price": 9.50, "stock_quantity": 85, "festival_tags": "Diwali,Eid,Onam"},
    {"name": "Daawat Basmati Rice 20lb", "name_hindi": "दावत बासमती चावल", "category": "Rice & Grains", "sku": "RG002", "unit": "pack", "price": 26.99, "cost_price": 17.00, "stock_quantity": 42},
    {"name": "Sona Masoori Rice 10lb", "category": "Rice & Grains", "sku": "RG003", "unit": "pack", "price": 10.99, "cost_price": 6.50, "stock_quantity": 60},
    {"name": "Idli Rice 10lb", "category": "Rice & Grains", "sku": "RG004", "unit": "pack", "price": 9.99, "cost_price": 5.80, "stock_quantity": 35},
    {"name": "Poha (Flattened Rice) 2lb", "name_hindi": "पोहा", "category": "Rice & Grains", "sku": "RG005", "unit": "pack", "price": 3.49, "cost_price": 1.80, "stock_quantity": 70},

    # Lentils & Pulses
    {"name": "Toor Dal 4lb", "name_hindi": "तूर दाल", "category": "Lentils & Pulses", "sku": "LP001", "unit": "pack", "price": 8.99, "cost_price": 5.20, "stock_quantity": 95},
    {"name": "Moong Dal 4lb", "name_hindi": "मूंग दाल", "category": "Lentils & Pulses", "sku": "LP002", "unit": "pack", "price": 7.99, "cost_price": 4.50, "stock_quantity": 80},
    {"name": "Chana Dal 4lb", "name_hindi": "चना दाल", "category": "Lentils & Pulses", "sku": "LP003", "unit": "pack", "price": 6.99, "cost_price": 3.90, "stock_quantity": 65},
    {"name": "Besan (Chickpea Flour) 4lb", "name_hindi": "बेसन", "category": "Lentils & Pulses", "sku": "LP004", "unit": "pack", "price": 5.49, "cost_price": 2.80, "stock_quantity": 120, "festival_tags": "Karva Chauth,Diwali,Holi"},
    {"name": "Rajma (Red Kidney Beans) 4lb", "name_hindi": "राजमा", "category": "Lentils & Pulses", "sku": "LP005", "unit": "pack", "price": 6.49, "cost_price": 3.50, "stock_quantity": 55},
    {"name": "Whole Masoor Dal 2lb", "category": "Lentils & Pulses", "sku": "LP006", "unit": "pack", "price": 3.99, "cost_price": 2.10, "stock_quantity": 48},

    # Spices & Masalas
    {"name": "MDH Chaat Masala 100g", "category": "Spices & Masalas", "sku": "SM001", "unit": "pack", "price": 2.99, "cost_price": 1.40, "stock_quantity": 110},
    {"name": "Everest Garam Masala 200g", "name_hindi": "गरम मसाला", "category": "Spices & Masalas", "sku": "SM002", "unit": "pack", "price": 3.49, "cost_price": 1.70, "stock_quantity": 88},
    {"name": "Eastern Sambar Powder 200g", "category": "Spices & Masalas", "sku": "SM003", "unit": "pack", "price": 3.99, "cost_price": 2.00, "stock_quantity": 45},
    {"name": "Shan Biryani Masala 60g", "category": "Spices & Masalas", "sku": "SM004", "unit": "pack", "price": 2.49, "cost_price": 1.20, "stock_quantity": 75, "festival_tags": "Eid,Ramadan"},
    {"name": "Tata Salt 2lb", "name_hindi": "टाटा नमक", "category": "Spices & Masalas", "sku": "SM005", "unit": "pack", "price": 1.99, "cost_price": 0.90, "stock_quantity": 200},

    # Flours & Rava
    {"name": "Aashirvaad Atta 10lb", "name_hindi": "आशीर्वाद आटा", "category": "Flours & Rava", "sku": "FR001", "unit": "pack", "price": 12.99, "cost_price": 7.50, "stock_quantity": 72},
    {"name": "Pillsbury Chakki Atta 10lb", "category": "Flours & Rava", "sku": "FR002", "unit": "pack", "price": 11.99, "cost_price": 7.00, "stock_quantity": 58},
    {"name": "Rava (Sooji) Fine 2lb", "name_hindi": "सूजी", "category": "Flours & Rava", "sku": "FR003", "unit": "pack", "price": 2.99, "cost_price": 1.40, "stock_quantity": 90},
    {"name": "Sabudana (Sago) 2lb", "name_hindi": "साबूदाना", "category": "Flours & Rava", "sku": "FR004", "unit": "pack", "price": 3.49, "cost_price": 1.60, "stock_quantity": 100, "festival_tags": "Navratri,Ekadashi"},

    # Snacks
    {"name": "Haldiram's Bhujia 400g", "name_hindi": "हल्दीराम भुजिया", "category": "Snacks", "sku": "SN001", "unit": "pack", "price": 4.99, "cost_price": 2.50, "stock_quantity": 130, "festival_tags": "Diwali,Holi"},
    {"name": "Haldiram's Mixture 400g", "category": "Snacks", "sku": "SN002", "unit": "pack", "price": 4.49, "cost_price": 2.20, "stock_quantity": 95, "festival_tags": "Diwali"},
    {"name": "Lijjat Papad 200g", "name_hindi": "लिज्जत पापड़", "category": "Snacks", "sku": "SN003", "unit": "pack", "price": 2.49, "cost_price": 1.10, "stock_quantity": 60},
    {"name": "Bikano Navratan Mixture 400g", "category": "Snacks", "sku": "SN004", "unit": "pack", "price": 3.99, "cost_price": 1.90, "stock_quantity": 40},

    # Frozen Foods
    {"name": "MTR Dal Makhani Ready-to-Eat 300g", "category": "Frozen Foods", "sku": "FF001", "unit": "pack", "price": 3.99, "cost_price": 2.00, "stock_quantity": 55},
    {"name": "Deep Samosa 20pc", "category": "Frozen Foods", "sku": "FF002", "unit": "pack", "price": 7.99, "cost_price": 4.20, "stock_quantity": 38},
    {"name": "Swad Paratha 20pc", "category": "Frozen Foods", "sku": "FF003", "unit": "pack", "price": 8.49, "cost_price": 4.50, "stock_quantity": 25},

    # Beverages
    {"name": "Wagh Bakri Masala Chai 250g", "name_hindi": "मसाला चाय", "category": "Beverages", "sku": "BV001", "unit": "pack", "price": 5.99, "cost_price": 3.00, "stock_quantity": 68},
    {"name": "Rooh Afza Sharbat 750ml", "name_hindi": "रूह अफज़ा", "category": "Beverages", "sku": "BV002", "unit": "bottle", "price": 7.99, "cost_price": 4.00, "stock_quantity": 30, "festival_tags": "Eid,Ramadan"},
    {"name": "Real Mango Juice 1L", "category": "Beverages", "sku": "BV003", "unit": "bottle", "price": 3.49, "cost_price": 1.70, "stock_quantity": 85},

    # Pickles & Chutneys
    {"name": "Mother's Recipe Mango Pickle 500g", "name_hindi": "आम का अचार", "category": "Pickles & Chutneys", "sku": "PC001", "unit": "jar", "price": 5.49, "cost_price": 2.70, "stock_quantity": 42},
    {"name": "Priya Gongura Pickle 300g", "category": "Pickles & Chutneys", "sku": "PC002", "unit": "jar", "price": 4.99, "cost_price": 2.40, "stock_quantity": 28},

    # Puja Items
    {"name": "Incense Sticks Assorted 100pc", "name_hindi": "अगरबत्ती", "category": "Puja Items", "sku": "PJ001", "unit": "pack", "price": 3.99, "cost_price": 1.50, "stock_quantity": 80, "festival_tags": "Diwali,Navratri,Puja"},
    {"name": "Camphor Tablets 50g", "name_hindi": "कपूर", "category": "Puja Items", "sku": "PJ002", "unit": "pack", "price": 2.49, "cost_price": 0.90, "stock_quantity": 55, "festival_tags": "Diwali,Navratri"},
]

CUSTOMERS = [
    {"first_name": "Priya", "last_name": "Sharma", "email": "priya.sharma@example.com", "phone": "512-555-1001", "zip_code": "78664", "preferred_language": "Hindi", "order_preference": "delivery"},
    {"first_name": "Arjun", "last_name": "Patel", "email": "arjun.patel@example.com", "phone": "512-555-1002", "zip_code": "78681", "preferred_language": "Gujarati", "order_preference": "pickup"},
    {"first_name": "Lakshmi", "last_name": "Venkat", "email": "lakshmi.v@example.com", "phone": "512-555-1003", "zip_code": "78750", "preferred_language": "Telugu", "order_preference": "both"},
    {"first_name": "Fatima", "last_name": "Khan", "email": "fatima.khan@example.com", "phone": "512-555-1004", "zip_code": "78660", "preferred_language": "Urdu", "order_preference": "delivery"},
    {"first_name": "Kavitha", "last_name": "Nair", "email": "kavitha.nair@example.com", "phone": "512-555-1005", "zip_code": "78758", "preferred_language": "Malayalam", "order_preference": "both"},
]

FESTIVALS = [
    {"festival_name": "Diwali", "festival_date": date(2025, 10, 20), "region": "Pan India", "suggested_theme": "Festival of Lights — Sweets, Snacks & Puja Essentials", "suggested_category": "Snacks", "email_tone": "celebratory", "greeting": "Shubh Deepawali! 🪔"},
    {"festival_name": "Navratri", "festival_date": date(2025, 10, 2), "region": "Pan India", "suggested_theme": "Navratri Fasting Foods", "suggested_category": "Flours & Rava", "email_tone": "devotional", "greeting": "Happy Navratri! 🌸"},
    {"festival_name": "Karva Chauth", "festival_date": date(2025, 10, 10), "region": "North India", "suggested_theme": "Karva Chauth Essentials — Besan Sweets & Puja Items", "suggested_category": "Lentils & Pulses", "email_tone": "warm", "greeting": "Karva Chauth Mubarak! 🌕"},
    {"festival_name": "Holi", "festival_date": date(2026, 3, 13), "region": "Pan India", "suggested_theme": "Holi Special Sweets & Snacks", "suggested_category": "Snacks", "email_tone": "fun", "greeting": "Happy Holi! 🎨"},
    {"festival_name": "Eid ul-Fitr", "festival_date": date(2026, 3, 31), "region": "All India", "suggested_theme": "Eid Mubarak — Biryani & Sheer Khurma Essentials", "suggested_category": "Rice & Grains", "email_tone": "celebratory", "greeting": "Eid Mubarak! 🌙"},
    {"festival_name": "Onam", "festival_date": date(2025, 8, 27), "region": "Kerala", "suggested_theme": "Onam Sadhya Essentials", "suggested_category": "Rice & Grains", "email_tone": "celebratory", "greeting": "Happy Onam! 🌺"},
    {"festival_name": "Pongal", "festival_date": date(2026, 1, 14), "region": "Tamil Nadu", "suggested_theme": "Pongal Rice & Jaggery Specials", "suggested_category": "Rice & Grains", "email_tone": "warm", "greeting": "Happy Pongal! 🍚"},
    {"festival_name": "Raksha Bandhan", "festival_date": date(2025, 8, 9), "region": "North India", "suggested_theme": "Rakhi Sweets Box & Puja Essentials", "suggested_category": "Snacks", "email_tone": "warm", "greeting": "Happy Raksha Bandhan! 🪢"},
    {"festival_name": "Janmashtami", "festival_date": date(2025, 8, 16), "region": "Pan India", "suggested_theme": "Janmashtami Fasting & Puja Essentials", "suggested_category": "Flours & Rava", "email_tone": "devotional", "greeting": "Happy Janmashtami! 🦚"},
    {"festival_name": "Ugadi", "festival_date": date(2026, 3, 19), "region": "Karnataka/Andhra", "suggested_theme": "Ugadi Pachadi Ingredients", "suggested_category": "Spices & Masalas", "email_tone": "celebratory", "greeting": "Happy Ugadi! 🌿"},
]


def seed():
    with app.app_context():
        db.create_all()

        if Product.query.count() == 0:
            for p in PRODUCTS:
                db.session.add(Product(**p))
            print(f"✅ Seeded {len(PRODUCTS)} products")

        if Customer.query.count() == 0:
            for c in CUSTOMERS:
                db.session.add(Customer(**c))
            print(f"✅ Seeded {len(CUSTOMERS)} customers")

        if FestivalCalendar.query.count() == 0:
            for f in FESTIVALS:
                db.session.add(FestivalCalendar(**f))
            print(f"✅ Seeded {len(FESTIVALS)} festivals")

        db.session.commit()
        print("🎉 Database seeded successfully!")


if __name__ == "__main__":
    seed()
