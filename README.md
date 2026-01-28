# 🚀 SmartInventory API

AI-Powered Product Management System built with Python, FastAPI, and OpenAI

## 🎯 Features

- ✅ **RESTful API** with FastAPI
- ✅ **JWT Authentication** - Secure user registration and login
- ✅ **CRUD Operations** - Products, Categories, Suppliers
- ✅ **AI Integration** - Auto-generate product descriptions with OpenAI
- ✅ **Bulk Import** - CSV upload with batch processing
- ✅ **Search & Filter** - Find products by name or SKU
- ✅ **Low Stock Alerts** - Monitor inventory levels
- ✅ **Database** - SQLite (dev) / PostgreSQL (production)
- ✅ **API Documentation** - Auto-generated with Swagger UI

## 🛠️ Tech Stack

- **Backend:** Python 3.9+, FastAPI
- **Database:** SQLAlchemy, SQLite/PostgreSQL
- **Authentication:** JWT with OAuth2
- **AI:** OpenAI GPT-3.5
- **Data Processing:** pandas
- **Security:** passlib, python-jose

## 📦 Installation

### 1. Clone Repository
```bash
git clone https://github.com/yourusername/smartinventory-api.git
cd smartinventory-api
```

### 2. Create Virtual Environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
pip install --upgrade bcrypt email-validator
```

### 4. Configure Environment
Create `.env` file:
```env
DATABASE_URL=sqlite:///./inventory.db
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
OPENAI_API_KEY=your-openai-api-key
```

### 5. Run Application
```bash
uvicorn app.main:app --reload
```

API will be available at: `http://localhost:8000`

## 📚 API Documentation

Once running, visit:
- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

## 🔑 Authentication

### 1. Register User
```bash
POST /register
{
  "username": "admin",
  "email": "admin@example.com",
  "password": "securepassword"
}
```

### 2. Login & Get Token
```bash
POST /token
Form Data:
  username: admin
  password: securepassword
```

### 3. Use Token
Add to request headers:
```
Authorization: Bearer YOUR_ACCESS_TOKEN
```

## 📋 API Endpoints

### Products
- `GET /products` - List all products (with search)
- `GET /products/{id}` - Get product details
- `POST /products` - Create product (auth required)
- `PUT /products/{id}` - Update product (auth required)
- `DELETE /products/{id}` - Delete product (auth required)
- `GET /products/alerts/low-stock` - Get low stock alerts

### Categories
- `GET /categories` - List categories
- `POST /categories` - Create category (auth required)

### Suppliers
- `GET /suppliers` - List suppliers
- `POST /suppliers` - Create supplier (auth required)

### AI Features
- `POST /ai/generate-description` - Generate product description

### Bulk Operations
- `POST /products/bulk-import` - Import products from CSV

## 💡 Usage Examples

### Create Category
```bash
curl -X POST "http://localhost:8000/categories" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name": "Electronics", "description": "Electronic devices"}'
```

### Create Product
```bash
curl -X POST "http://localhost:8000/products" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Wireless Mouse",
    "sku": "WM-001",
    "price": 25.99,
    "quantity": 100,
    "category_id": 1
  }'
```

### Generate AI Description
```bash
curl -X POST "http://localhost:8000/ai/generate-description" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "product_name": "Wireless Gaming Mouse",
    "category": "Gaming Accessories"
  }'
```

### Bulk Import CSV
```bash
curl -X POST "http://localhost:8000/products/bulk-import" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -F "file=@sample_products.csv"
```

## 📊 Sample CSV Format

```csv
name,sku,price,quantity,description,cost,category_id,supplier_id
Wireless Mouse,WM-001,25.99,100,Ergonomic mouse,12.50,1,1
Keyboard,KB-002,89.99,50,Mechanical keyboard,45.00,1,1
```

## 🚀 Deployment

### Deploy to Railway
1. Push code to GitHub
2. Connect Railway to GitHub repo
3. Add environment variables
4. Deploy automatically

### Deploy to Render
1. Create new Web Service
2. Connect GitHub repo
3. Add environment variables
4. Deploy

## 🔧 Database Migration (SQLite to PostgreSQL)

Update `.env`:
```env
DATABASE_URL=postgresql://user:password@host:port/dbname
```

Install PostgreSQL adapter:
```bash
pip install psycopg2-binary
```

## 📝 Project Structure

```
smartinventory-api/
├── app/
│   ├── __init__.py
│   ├── main.py          # FastAPI application
│   ├── models.py        # Database models
│   ├── schemas.py       # Pydantic schemas
│   ├── crud.py          # Database operations
│   ├── auth.py          # Authentication logic
│   └── database.py      # Database configuration
├── sample_products.csv  # Sample data
├── .env                 # Environment variables
├── .gitignore
├── requirements.txt
└── README.md
```

## 🧪 Testing

### Manual Testing
Use Swagger UI at `/docs` to test all endpoints interactively.

### Automated Testing
```bash
pytest tests/
```

## 🤝 Contributing

1. Fork repository
2. Create feature branch
3. Commit changes
4. Push to branch
5. Open Pull Request

## 📄 License

MIT License

## 👨‍💻 Author

**Justin Ian Segundo**
- Portfolio: [j-segundodev.netlify.app](https://j-segundodev.netlify.app)
- GitHub: [@justinsegundo](https://github.com/justinsegundo)
- LinkedIn: [justinsegundo](https://linkedin.com/in/justinsegundo)

## 🎓 About This Project

Built to demonstrate:
- Python backend development skills
- RESTful API design
- AI integration capabilities
- Database design and optimization
- Batch processing (similar to handling 29K+ products at TinkerPro POS)
- Production-ready code practices

This project translates my PHP/MySQL experience from TinkerPro Technologies into Python/FastAPI, showcasing ability to work with modern backend technologies.

---

**⭐ If you find this project useful, please give it a star!**