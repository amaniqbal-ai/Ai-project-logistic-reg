from flask import Flask, render_template, request, jsonify
import joblib
import numpy as np
import os
import csv
# KNN fallback removed as per project requirements


app = Flask(__name__)

# Load models at startup
try:
    model = joblib.load('data/logistic_model.pkl')
    scaler = joblib.load('data/scaler.pkl')
    le = joblib.load('data/label_encoder.pkl')
    accuracy = joblib.load('data/accuracy.pkl')
    print("✅ AI Models loaded successfully!")
except Exception as e:
    print(f"⚠️ Warning: Could not load models. Did you run main_project.py first? Error: {e}")
    model, scaler, le, accuracy = None, None, None, None

# Fallback data loading removed


@app.route('/')
def home():
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    data = request.json or {}
    
    # Simple rule-based logic based on the project requirements
    percentage = data.get('percentage', 50)
    
    # Validation: No negative values and percentage must be above 33%
    inputs = {
        'Percentage': percentage,
        'Medical Interest': data.get('medical_interest', 0),
        'Engineering Interest': data.get('engineering_interest', 0),
        'CS Interest': data.get('cs_interest', 0),
        'Arts Interest': data.get('arts_interest', 0),
        'Biology Strength': data.get('biology_strength', 0),
        'Math Strength': data.get('math_strength', 0),
        'Physics Strength': data.get('physics_strength', 0),
        'Computer Strength': data.get('computer_strength', 0)
    }

    # Check for negative values
    for name, val in inputs.items():
        if val < 0:
            return jsonify({'error': f"{name} cannot be negative."}), 400
            
    # Check if percentage is above 33%
    if percentage <= 33:
        return jsonify({'error': "Percentage must be above 33% to be eligible for career recommendation."}), 400

    med_int = inputs['Medical Interest']
    eng_int = inputs['Engineering Interest']
    cs_int = inputs['CS Interest']
    arts_int = inputs['Arts Interest']
    
    bio_str = inputs['Biology Strength']
    math_str = inputs['Math Strength']
    phy_str = inputs['Physics Strength']
    comp_str = inputs['Computer Strength']
    
    if model is not None and scaler is not None and le is not None:
        # Prepare input for the model matching the 9 features
        features = np.array([[percentage, med_int, eng_int, cs_int, arts_int, math_str, bio_str, phy_str, comp_str]])
        scaled_features = scaler.transform(features)
        
        # Predict class using Logistic Regression
        pred_class = model.predict(scaled_features)
        best_stream = le.inverse_transform(pred_class)[0]
        
        # Calculate probabilities for the UI scores
        probs = model.predict_proba(scaled_features)[0]
        classes = le.classes_
        
        scores = {classes[i]: round(probs[i] * 100, 2) for i in range(len(classes))}
        best_score = scores[best_stream]
        
        explanation = f"Based on AI Model prediction, {best_stream} is highly recommended with a confidence score of {best_score}%."
        
        if best_stream == 'Pre-Medical':
            explanation += " Your biology and medical interest make you a great fit for MBBS or Pharmacy."
        elif best_stream == 'Pre-Engineering':
            explanation += " Your math and physics skills show strong potential for Engineering."
        elif best_stream == 'ICS':
            explanation += " Your computer skills and interest point towards a great career in IT/Software."
        else:
            explanation += " Your versatile interests make the Arts/Humanities stream perfect for you."
            
        return jsonify({
            'recommended_stream': best_stream,
            'score': best_score,
            'explanation': explanation,
            'all_scores': scores,
            'model_accuracy': round(accuracy * 100, 2)
        })
    else:
        # If no model available, return an error
        return jsonify({
            'error': "AI Model is not loaded. Please run main_project.py to train the model.",
        }), 500


if __name__ == '__main__':
    print("Starting simple Web UI on http://127.0.0.1:5001")
    app.run(debug=True, host='0.0.0.0', port=5001)
