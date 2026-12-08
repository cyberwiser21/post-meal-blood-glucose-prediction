import streamlit as st
import pandas as pd
import numpy as np
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Conv1D, Flatten, Dense, Dropout
from sklearn.preprocessing import StandardScaler

# ==========================================
# 1. TRAIN MODEL ON-THE-FLY (CACHED)
# ==========================================
@st.cache_resource(show_spinner="Training Neural Network... (This only happens once!)")
def train_and_load_cnn():
    """Trains the CNN in memory on startup to avoid all Keras versioning bugs."""
    
    # 1. Load Data
    df = pd.read_csv('DiabetesData5Subjects-24.csv')
    df['FamilyHistory'] = df['FamilyHistory'].astype(int)

    features = [
        'Gender', 'Height', 'Weight', 'FamilyHistory', 'DiabetesDuration', 
        'Age', 'ExerciseDuration', 'Metformin', 'Sulfonylurea', 'Pioglitazone', 
        'DPP-4-Inhibitor', 'GLP-1-RA', 'SGLT2-Inhibitor', 'BasalInsulin', 
        'PrandialInsulin', 'MixedInsulin', 'CHO', 'Protein', 'Fat', 'Fiber', 
        'Calorie', 'GL', 'BGBefore'
    ]

    X = df[features]
    y = df['BGAfter']

    # 2. Scale the Data
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    # 3. Reshape for 1D CNN -> (Rows, 23 features, 1)
    X_reshaped = X_scaled.reshape(X_scaled.shape[0], X_scaled.shape[1], 1)

    # 4. Build the Model
    model = Sequential()
    model.add(Conv1D(filters=32, kernel_size=3, activation='relu', input_shape=(23, 1)))
    model.add(Dropout(0.2))
    model.add(Flatten())
    model.add(Dense(64, activation='relu'))
    model.add(Dense(32, activation='relu'))
    model.add(Dense(1, activation='linear'))

    model.compile(optimizer='adam', loss='mean_squared_error')

    # 5. Train the Model quickly
    model.fit(X_reshaped, y, epochs=75, batch_size=8, verbose=0)
    
    return scaler, model

# This triggers the 2-second training only when you first open the app
scaler, cnn_model = train_and_load_cnn()

# ==========================================
# 2. OFFLINE NUTRITION DATABASE
# ==========================================
nutrition_db = {
    "spinach": {"CHO": 4, "Protein": 3, "Fat": 0, "Fiber": 2, "Calorie": 23},
    "broccoli": {"CHO": 7, "Protein": 3, "Fat": 0, "Fiber": 3, "Calorie": 34},
    "rice": {"CHO": 45, "Protein": 4, "Fat": 1, "Fiber": 1, "Calorie": 205},
    "chicken": {"CHO": 0, "Protein": 31, "Fat": 3, "Fiber": 0, "Calorie": 165},
    "roti": {"CHO": 15, "Protein": 3, "Fat": 1, "Fiber": 2, "Calorie": 80},
    "dal": {"CHO": 20, "Protein": 9, "Fat": 15, "Fiber": 8, "Calorie": 270},
    "paneer": {"CHO": 12, "Protein": 14, "Fat": 28, "Fiber": 2, "Calorie": 350},
    "apple": {"CHO": 25, "Protein": 0, "Fat": 0, "Fiber": 4, "Calorie": 95},
    "egg": {"CHO": 1, "Protein": 6, "Fat": 5, "Fiber": 0, "Calorie": 78}
}

# ==========================================
# 3. BUILD THE USER INTERFACE
# ==========================================
st.title("🧠 Deep Learning Glucose Predictor (CNN)")
st.write("Powered by a 1D Convolutional Neural Network. Enter your meal and details below.")

# --- MEDICAL DETAILS SECTION ---
with st.expander("📝 1. Enter Your Medical Details", expanded=True):
    col1, col2, col3 = st.columns(3)
    with col1:
        bg_before = st.number_input("Blood Glucose Before (mg/dL)", value=110)
        age = st.number_input("Age", value=45)
        weight = st.number_input("Weight (kg)", value=70.0)
        height = st.number_input("Height (cm)", value=170.0)
        gender = st.selectbox("Gender", [1, 2])
    with col2:
        family_hist = st.selectbox("Family History of Diabetes?", [0, 1])
        diab_duration = st.number_input("Diabetes Duration (Years)", value=5)
        exercise = st.number_input("Exercise Duration (Mins)", value=30)
        gl = st.number_input("Glycemic Load (GL)", value=15.5)
    with col3:
        metformin = st.number_input("Metformin (mg)", value=500)
        sulfonylurea = st.number_input("Sulfonylurea (mg)", value=0)
        basal = st.number_input("Basal Insulin", value=0)
        prandial = st.number_input("Prandial Insulin", value=0)
        pioglitazone, dpp4, glp1, sglt2, mixed = 0, 0, 0, 0, 0

# --- MEAL INPUT SECTION ---
st.subheader("🥗 2. What did you eat?")
food_input = st.text_input("Enter the foods you ate, separated by commas:", "roti, dal, paneer")

if st.button("Calculate Macros & Predict Glucose"):
    with st.spinner("Analyzing food & running neural network..."):
        
        # 1. Clean and split the user's text
        food_list = [food.strip().lower() for food in food_input.split(",")]
        
        # 2. Aggregating Macros
        total_macros = {"CHO": 0, "Protein": 0, "Fat": 0, "Fiber": 0, "Calorie": 0}
        found_items = []
        missing_items = []
        
        for item in food_list:
            if item in nutrition_db:
                for macro in total_macros:
                    total_macros[macro] += nutrition_db[item][macro]
                found_items.append(item.title())
            elif item != "":
                missing_items.append(item)
                
        # 3. Display Macro Results
        if len(found_items) > 0:
            st.write(f"✅ **Foods Identified:** {', '.join(found_items)}")
            st.success(f"📊 **TOTAL PLATE MACROS:** {total_macros['CHO']}g Carbs | {total_macros['Protein']}g Protein | {total_macros['Calorie']} Calories")
        
        if len(missing_items) > 0:
            st.warning(f"⚠️ Could not find these items in the database: {', '.join(missing_items)}")
            
        # 4. Neural Network Prediction Logic
        if len(found_items) > 0:
            input_df = pd.DataFrame({
                'Gender': [gender], 'Height': [height], 'Weight': [weight], 
                'FamilyHistory': [family_hist], 'DiabetesDuration': [diab_duration], 
                'Age': [age], 'ExerciseDuration': [exercise], 'Metformin': [metformin], 
                'Sulfonylurea': [sulfonylurea], 'Pioglitazone': [pioglitazone], 
                'DPP-4-Inhibitor': [dpp4], 'GLP-1-RA': [glp1], 'SGLT2-Inhibitor': [sglt2], 
                'BasalInsulin': [basal], 'PrandialInsulin': [prandial], 'MixedInsulin': [mixed], 
                'CHO': [total_macros['CHO']], 'Protein': [total_macros['Protein']], 
                'Fat': [total_macros['Fat']], 'Fiber': [total_macros['Fiber']], 
                'Calorie': [total_macros['Calorie']], 'GL': [gl], 'BGBefore': [bg_before]
            })
            
            # Scale and Reshape
            scaled_input = scaler.transform(input_df)
            reshaped_input = scaled_input.reshape(1, 23, 1)
            
            # Predict
            prediction = cnn_model.predict(reshaped_input)
            final_glucose = prediction[0][0]
            
            st.markdown("---")
            st.markdown("### 📈 Prediction Results")
            st.metric(label="Predicted Post-Meal Blood Glucose (CNN)", value=f"{final_glucose:.2f} mg/dL")