# 🩺 Post-Meal Blood Glucose Prediction & Meal Recommendation

An end-to-end machine learning application that predicts **post-meal blood glucose (BGAfter)** from pre-meal patient, insulin, activity, and meal-related information and provides suitable meal recommendations.

The project is implemented as an interactive **Streamlit** application with user authentication, machine-learning prediction, and food recommendation functionality.

---

## 📌 Project Overview

Post-meal blood glucose levels can be influenced by multiple factors such as pre-meal glucose, age, diabetes duration, insulin dosage, physical activity, body measurements, and nutritional intake.

This project uses machine learning to learn the relationship between these factors and the patient's **post-meal blood glucose level**.

The application allows a user to:

- Create an account and log in securely.
- Enter patient and meal-related information.
- Predict the expected post-meal blood glucose level.
- View the prediction through an interactive interface.
- Receive suitable meal recommendations.
- Use trained machine-learning models without retraining them.
- Maintain local authentication and application data using SQLite.

---

## ✨ Key Features

### 🔐 User Authentication
- User registration and login.
- Password hashing with salt.
- Role-based user information.
- Local SQLite database.
- No default/demo accounts are required.

### 🧠 Blood Glucose Prediction
The application supports trained machine-learning models for glucose prediction, including:

- Random Forest Regressor
- Support Vector Regression (SVR)
- XGBoost

The trained model files are stored as `.pkl` files so the application can make predictions without retraining.

### 🍽️ Meal Recommendation
The application uses the available food dataset to provide suitable meal recommendations based on the prediction workflow.

### 📊 Machine Learning Analysis
The repository also contains Jupyter notebooks used for model development and experimentation:

- Random Forest
- SVM
- XGBoost

### 🖥️ Interactive UI
Built using Streamlit for an easy-to-use web interface.

---

## 🧩 Input Features

The project uses the following patient and meal-related features:

| Feature | Description |
|---|---|
| `BGBefore` | Blood glucose level before the meal |
| `FamilyHistory` | Family history information |
| `Metformin` | Metformin medication information |
| `Age` | Patient age |
| `DiabetesDuration` | Duration of diabetes |
| `Sulfonylurea` | Sulfonylurea medication information |
| `Weight` | Patient weight |
| `ExerciseDuration` | Exercise duration |
| `BasalInsulin` | Basal insulin information |
| `Height` | Patient height |
| `GL` | Glycemic load / related meal feature |
| `PrandialInsulin` | Prandial insulin information |
| `Gender` | Patient gender |
| `CHO` | Carbohydrate intake |
| `Protein` | Protein intake |
| `Calorie` | Calorie intake |

### 🎯 Target

```text
BGAfter
```

The target represents the predicted post-meal blood glucose level.

---

## 🤖 Machine Learning Models

The project contains trained model files for:

### Random Forest

```text
random_forest_model.pkl
```

### Support Vector Regression

```text
svr_glucose_pipeline.pkl
```

### XGBoost

```text
xgboost_model.pkl
```

The models are already trained and saved, allowing the application to load them directly.

---

## 📁 Project Structure

```text
post-meal-glucose-prediction/
│
├── .gitignore
│
├── vapp.py
├── app.py
├── app_logic.py
├── auth_db.py
├── auth_ui.py
├── ann_app.py
├── cnn_app.py
├── appp.py
├── apppp.py
│
├── requirements.txt
│
├── DiabetesData5Subjects-24.csv
├── food_data.csv
│
├── random_forest_model.pkl
├── svr_glucose_pipeline.pkl
├── xgboost_model.pkl
│
├── Randomforest.ipynb
├── SVM.ipynb
└── XGBoost.ipynb
```

> **Main application:** `vapp.py`

Local/private files such as `users.db`, virtual environments, Python cache files, and secrets are intentionally excluded from GitHub through `.gitignore`.

---

## 🛠️ Technologies Used

### Programming Language
- Python

### Machine Learning
- Scikit-learn
- XGBoost
- NumPy
- Pandas
- Joblib

### Visualization / UI
- Streamlit
- Matplotlib
- Plotly

### Database
- SQLite

### Development
- Jupyter Notebook
- VS Code
- Git
- GitHub

---

## 🚀 Installation

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/post-meal-glucose-prediction.git
```

Move into the project directory:

```bash
cd post-meal-glucose-prediction
```

### 2. Create a virtual environment

Windows:

```powershell
python -m venv venv
```

Activate it:

```powershell
venv\Scripts\activate
```

For macOS/Linux:

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

---

## ▶️ Run the Application

The main application is:

```text
vapp.py
```

Run:

```bash
streamlit run vapp.py
```

Streamlit will provide a local URL, normally similar to:

```text
http://localhost:8501
```

Open that URL in your browser.

---

## 🔑 Authentication

The application does **not** require a predefined username or password.

A new installation creates the local database automatically.

Users can:

1. Open the application.
2. Register an account.
3. Enter their own credentials.
4. Log in.
5. Use the application.

### Local Database

The application uses:

```text
users.db
```

This file is intentionally **not committed to GitHub** because it contains local user/application data.

The `.gitignore` contains:

```gitignore
*.db
*.sqlite
*.sqlite3
```

Therefore, each local installation can maintain its own database.

---

## 📦 Trained Models

The repository includes the trained model files required by the application:

```text
random_forest_model.pkl
svr_glucose_pipeline.pkl
xgboost_model.pkl
```

This means users do **not** need to retrain the models just to run the application.

> The serialized scikit-learn models should ideally be loaded with a compatible scikit-learn version. If warnings appear about the model being saved with a different scikit-learn version, use the compatible version specified by the project's environment.

---

## 📓 Jupyter Notebooks

The repository contains notebooks related to model development:

### Random Forest

```text
Randomforest.ipynb
```

### Support Vector Machine / SVR

```text
SVM.ipynb
```

### XGBoost

```text
XGBoost.ipynb
```

These notebooks can be used to understand the machine-learning experimentation and model-development process.

---

## 🔄 Application Workflow

```text
                ┌──────────────────────┐
                │      User Opens      │
                │      Application     │
                └──────────┬───────────┘
                           │
                           ▼
                ┌──────────────────────┐
                │ Register / Login     │
                └──────────┬───────────┘
                           │
                           ▼
                ┌──────────────────────┐
                │ Enter Patient &      │
                │ Meal Information     │
                └──────────┬───────────┘
                           │
                           ▼
                ┌──────────────────────┐
                │ Load Trained ML      │
                │ Model                │
                └──────────┬───────────┘
                           │
                           ▼
                ┌──────────────────────┐
                │ Predict Post-Meal    │
                │ Blood Glucose        │
                └──────────┬───────────┘
                           │
                           ▼
                ┌──────────────────────┐
                │ Meal Recommendation  │
                └──────────────────────┘
```

---

## 🔒 Security & Privacy

The project follows these practices:

- Local database files are excluded from GitHub.
- Virtual environments are excluded from GitHub.
- Python cache files are excluded from GitHub.
- Environment files and Streamlit secrets are excluded.
- Passwords are hashed rather than stored directly as plain text.
- No default/demo login credentials are required.

**Important:** Do not commit API keys, passwords, tokens, private datasets, or personal patient information to the repository.

---

## ⚠️ Important Notes

### Scikit-learn Model Compatibility

Serialized `.pkl` models can depend on the version of the library used when they were trained.

If you see an `InconsistentVersionWarning`, it means the saved model was created with a different scikit-learn version than the current environment.

For reliable deployment, use the same or compatible dependency versions used during model training.

### Streamlit Deprecation Warning

If Streamlit reports that `use_container_width` is deprecated, it can be migrated to the newer `width` parameter in a future maintenance update.

These warnings do not necessarily prevent the application from running.

---

## 🎓 Project Purpose

This project demonstrates the practical application of:

- Machine learning regression
- Healthcare-oriented predictive analytics
- Data preprocessing
- Model comparison
- Model serialization
- Python application development
- Streamlit application development
- User authentication
- SQLite database management
- Food/meal recommendation
- Git and GitHub project management

---

## 🔮 Future Scope

Possible future improvements include:

- Integration with wearable glucose-monitoring devices.
- Real-time glucose data integration.
- More advanced ensemble/stacking models.
- Personalized meal recommendations.
- Improved model explainability using SHAP or similar techniques.
- Cloud database integration.
- Production-grade authentication.
- Cloud deployment.
- Automated model monitoring and retraining.
- More comprehensive clinical validation.

---

## 👨‍💻 Author

**Sachin Patil**

B.Tech — Information Technology

Interested in:

- Java
- Python
- Machine Learning
- Backend Development
- Data Structures & Algorithms
- Full-Stack Development

---

## 📄 License

This project is intended primarily for academic, educational, and portfolio purposes.

If you plan to distribute or use the project commercially, add an appropriate open-source license after reviewing the licensing requirements of the datasets, libraries, and model artifacts used in the project.

---

## ⭐ Acknowledgement

This project was developed as an academic/portfolio machine-learning application to explore post-meal blood glucose prediction and suitable meal recommendation using patient, insulin, activity, and nutritional features.
