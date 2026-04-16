# AeroPredict - Machine Learning Flight Fare Estimator

A complete end-to-end Machine Learning web application deployed using Flask, Bootstrap, and scikit-learn. It predicts airline ticket prices based on various input features using Multiple Linear Regression and Random Forest Regressor models.

## 🚀 Features
- **Data Ingestion & Preprocessing**: Upload CSV datasets directly mimicking the Kaggle Flight Price dataset structure. Features automated handling of missing data, date/time parsing, and categorical encoding.
- **Exploratory Data Analysis (EDA)**: Interactive dashboard showcasing feature importance, price distribution, and airline variances using Matplotlib & Seaborn.
- **Machine Learning Integration**: Built-in support for Multiple Linear Regression (baseline) and Random Forest Regression (primary).
- **Responsive Web UI**: Stunning, premium glassmorphism dark-themed user interface utilizing Vanilla CSS and Bootstrap.
- **Dockerized Setup**: Production-ready deployment wrapper via Gunicorn and Docker.

## ⚙️ Tech Stack
- **Backend:** Python 3.10, Flask, Gunicorn
- **Frontend:** HTML5, CSS3, JS, Bootstrap 5.3
- **ML & Data:** Pandas, NumPy, Scikit-Learn, Matplotlib, Seaborn

## 🛠️ Setup Instructions

### 1. Local Setup
1. **Clone the repository** or extract the project.
2. **Install requirements:**
   ```bash
   pip install -r requirements.txt
   ```
3. **Generate Sample Data** (Optional but highly recommended if you don't have the Kaggle dataset):
   ```bash
   python generate_sample_data.py
   ```
4. **Run the App:**
   ```bash
   python app.py
   ```
5. **Access the application** at [http://127.0.0.1:5000](http://127.0.0.1:5000)

### 2. Docker Deployment
1. Make sure you have Docker installed.
2. Run:
   ```bash
   docker-compose up --build
   ```
3. The app will be available at [http://localhost:5000](http://localhost:5000)

## 📂 Project Structure
```text
ml mini project/
│── app.py                    # Flask application core
│── generate_sample_data.py   # Script to generate synthetic flight data
│── Dockerfile                # Docker packaging configuration
│── docker-compose.yml        # Docker orchestration wrapper
│── requirements.txt          # Python dependencies
│── model/
│   └── price_model.py        # ML logic (Preprocessing, Scikit-Learn training, viz generation)
│── static/
│   ├── css/style.css         # Premium Glassmorphism styling
│   ├── js/main.js            # Frontend logic and AJAX handling
│   └── visualizations/       # Dynamically generated EDA plots (created post-training)
│── templates/
│   ├── base.html             # Base jinja layout
│   ├── index.html            # Landing page
│   ├── upload.html           # Dataset upload interface
│   ├── dashboard.html        # EDA dashboard
│   ├── predict.html          # Interactive prediction form
│── data/                     # Data storage location (Created at runtime)
```

## 🔥 Future Enhancements
- Fully decouple the frontend using React/Next.js for state management.
- Introduce additional regression models like XGBoost.
- Add live web scraping endpoints to fetch current date pricing for cross-comparison.

## 📝 License
This project is intended for educational purposes and portfolio building.
