import streamlit as st
import pandas as pd
import joblib

# ----------------------------------------------------
# 1. Load the Random Forest Model 
# ----------------------------------------------------
@st.cache_resource 
def load_model():
    # Load the winning Random Forest model
    rf = joblib.load('diabetes_rf_model.pkl')
    return rf

rf_model = load_model()

# ----------------------------------------------------
# 2. The Offline Nutrition Database (Macros per serving)
# ----------------------------------------------------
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

# ----------------------------------------------------
# 3. Build the User Interface
# ----------------------------------------------------
st.title("🩸 Smart Blood Glucose Predictor")
st.write("Type what you ate today, and the AI will calculate the macros and predict your blood sugar spike!")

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

# The text box where users type their meal
food_input = st.text_input("Enter the foods you ate, separated by commas:", "roti, dal, paneer")

if st.button("Calculate Macros & Predict Glucose"):
    with st.spinner("Analyzing food..."):
        
        # 1. Clean and split the user's text
        food_list = [food.strip().lower() for food in food_input.split(",")]
        
        # 2. Aggregating Macros
        total_macros = {"CHO": 0, "Protein": 0, "Fat": 0, "Fiber": 0, "Calorie": 0}
        found_items = []
        missing_items = []
        
        for item in food_list:
            if item in nutrition_db:
                total_macros["CHO"] += nutrition_db[item]["CHO"]
                total_macros["Protein"] += nutrition_db[item]["Protein"]
                total_macros["Fat"] += nutrition_db[item]["Fat"]
                total_macros["Fiber"] += nutrition_db[item]["Fiber"]
                total_macros["Calorie"] += nutrition_db[item]["Calorie"]
                found_items.append(item.title())
            elif item != "":
                missing_items.append(item)
                
        # 3. Display the results
        if len(found_items) > 0:
            st.write(f"✅ **Foods Identified:** {', '.join(found_items)}")
            st.success(f"📊 **TOTAL PLATE MACROS:** {total_macros['CHO']}g Carbs | {total_macros['Protein']}g Protein | {total_macros['Calorie']} Calories")
        
        if len(missing_items) > 0:
            st.warning(f"⚠️ Could not find these items in the database: {', '.join(missing_items)}")
            
        # 4. Predict Blood Sugar using the RANDOM FOREST model
        if len(found_items) > 0:
            input_data = pd.DataFrame({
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
            
            # Predict directly from the DataFrame (No scaler needed for Random Forest!)
            prediction = rf_model.predict(input_data)[0]
            st.metric(label="Predicted Post-Meal Blood Glucose", value=f"{prediction:.2f} mg/dL")