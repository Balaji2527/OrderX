# OrderX E-commerce Portal

OrderX is a full-featured e-commerce platform built with Python Flask and Firebase.

## Features
- **User Roles**: Customer, Seller, Admin
- **Smart Order Tracking**: Visual timeline for order status
- **Product Management**: Sellers can add products, Admins approve them
- **Shopping**: Cart, Wishlist, Search, Filtering
- **Analytics**: Seller and Admin dashboards

## Setup

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Firebase Setup** (Optional for Demo Mode):
   - created a project in Firebase Console
   - Download `serviceAccountKey.json` and place it in the project root
   - If skipped, app runs in **Demo Mode** with mock data

## Running the App

```bash
python app.py
```

Visit `http://127.0.0.1:5000` in your browser.

## Demo Accounts

| Role | Email | Password |
|------|-------|----------|
| **Admin** | `admin@orderx.com` | `admin123` |
| **Seller** | `seller@orderx.com` | `seller123` |
| **Customer** | `customer@orderx.com` | `customer123` |
