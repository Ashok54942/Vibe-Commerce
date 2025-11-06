# Vibe Commerce - E-Commerce Shopping Cart

A modern, full-stack e-commerce shopping cart application built with React, FastAPI, and MongoDB.

## 🚀 Features

### Backend Features
- **Product Management**: 8 mock products with details (name, description, price, image, stock)
- **Cart Operations**: Add, update, remove items from cart
- **Checkout System**: Process orders with customer information
- **Receipt Generation**: Automatic order ID generation and receipt creation
- **Database Persistence**: MongoDB storage for cart items and orders

### Frontend Features
- **Product Grid**: Beautiful, responsive product display with hover effects
- **Shopping Cart**: Full cart management with quantity controls
- **Checkout Flow**: User-friendly checkout form with validation
- **Receipt Modal**: Order confirmation with complete details
- **Real-time Updates**: Cart badge updates dynamically
- **Toast Notifications**: User feedback for all actions
- **Responsive Design**: Works seamlessly on mobile, tablet, and desktop

## 🛠️ Tech Stack

**Frontend:**
- React 19
- React Router DOM
- Axios
- Shadcn UI Components
- Tailwind CSS
- Lucide React Icons
- Sonner (Toast notifications)

**Backend:**
- FastAPI
- Motor (Async MongoDB driver)
- Pydantic (Data validation)
- Python 3.x

**Database:**
- MongoDB

## 📋 API Endpoints

### Products
- `GET /api/products` - Get all available products

### Cart Management
- `POST /api/cart` - Add item to cart
  ```json
  {
    "productId": "prod-1",
    "quantity": 1
  }
  ```
- `GET /api/cart` - Get cart items with total
- `PUT /api/cart/:id` - Update item quantity
  ```json
  {
    "quantity": 2
  }
  ```
- `DELETE /api/cart/:id` - Remove item from cart

### Checkout
- `POST /api/checkout` - Process checkout and generate receipt
  ```json
  {
    "name": "John Doe",
    "email": "john@example.com",
    "cartItems": [...]
  }
  ```

## 🎨 Design Features

- **Modern UI**: Clean, professional design with warm color palette
- **Smooth Animations**: Hover effects, transitions, and micro-interactions
- **Typography**: Manrope font family for modern aesthetics
- **Color Scheme**: Coral/orange gradient (#e27b58, #d95f42) on light background
- **Responsive Layout**: Grid-based product display adapts to screen size
- **Glass-morphism**: Subtle backdrop blur effects on header

## 🚀 Getting Started

### Prerequisites
- Node.js (v14+)
- Python (v3.8+)
- MongoDB

### Installation

1. **Backend Setup**
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

2. **Frontend Setup**
   ```bash
   cd frontend
   yarn install
   ```

3. **Environment Variables**
   
   Backend (`.env`):
   ```
   MONGO_URL=mongodb://localhost:27017
   DB_NAME=test_database
   CORS_ORIGINS=*
   ```
   
   Frontend (`.env`):
   ```
   REACT_APP_BACKEND_URL=http://localhost:8001
   ```

### Running the Application

1. **Start MongoDB**
   ```bash
   mongod
   ```

2. **Start Backend**
   ```bash
   cd backend
   uvicorn server:app --reload --port 8001
   ```

3. **Start Frontend**
   ```bash
   cd frontend
   yarn start
   ```

4. Open browser to `http://localhost:3000`

## 📱 Usage

1. **Browse Products**: View all available products on the home page
2. **Add to Cart**: Click "Add to Cart" button on any product
3. **View Cart**: Click the cart icon in the header to view your cart
4. **Manage Cart**: 
   - Increase/decrease quantities using +/- buttons
   - Remove items using the trash icon
5. **Checkout**: Click "Proceed to Checkout" button
6. **Complete Order**: Fill in your name and email, then submit
7. **Receipt**: View your order confirmation with order ID

## 🧪 Testing

### Manual Testing
Use the provided screenshots to verify:
- Product grid displays correctly
- Cart operations work as expected
- Checkout flow completes successfully
- Responsive design on different screen sizes

### API Testing
```bash
# Test products endpoint
curl http://localhost:8001/api/products

# Test add to cart
curl -X POST http://localhost:8001/api/cart \
  -H "Content-Type: application/json" \
  -d '{"productId":"prod-1","quantity":1}'

# Test get cart
curl http://localhost:8001/api/cart
```

## 🎯 Assignment Requirements Checklist

✅ **Backend APIs**
- GET /api/products - Returns 8 mock products
- POST /api/cart - Adds items to cart
- DELETE /api/cart/:id - Removes items
- GET /api/cart - Returns cart with total
- POST /api/checkout - Generates receipt

✅ **Frontend**
- Products grid with "Add to Cart" buttons
- Cart view with item management
- Checkout form (name/email)
- Receipt modal after checkout
- Responsive design

✅ **Bonus Features**
- MongoDB persistence for cart and orders
- Error handling with user feedback
- Real-time cart updates
- Modern, polished UI/UX

## 🏗️ Project Structure

```
/app
├── backend/
│   ├── server.py           # FastAPI application
│   ├── requirements.txt    # Python dependencies
│   └── .env               # Environment variables
├── frontend/
│   ├── src/
│   │   ├── App.js         # Main React component
│   │   ├── App.css        # Styles
│   │   ├── index.js       # Entry point
│   │   └── components/    # Shadcn UI components
│   ├── package.json       # Node dependencies
│   └── .env              # Environment variables
└── README.md             # This file
```

## 🔄 Data Flow

1. **User Action** → Frontend React Component
2. **API Request** → Axios HTTP call to FastAPI
3. **Backend Processing** → FastAPI endpoint handler
4. **Database Operation** → Motor (MongoDB async driver)
5. **Response** → JSON data back to frontend
6. **UI Update** → React state updates and re-render

---

**Developed as part of Vibe Commerce internship screening assignment**
