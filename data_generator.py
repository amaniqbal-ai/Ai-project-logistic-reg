import numpy as np
import pandas as pd
import os

def generate_synthetic_data(num_samples=500):
    """
    Generates synthetic student data for career path recommendation.
    Saves the data to data/student_data.csv.
    """
    print("Generating synthetic data...")
    np.random.seed(42)
    streams = ['Pre-Medical', 'Pre-Engineering', 'ICS', 'Arts']
    data = []
    
    for _ in range(num_samples):
        stream = np.random.choice(streams)
        
        # Base scores based on stream
        if stream == 'Pre-Medical':
            med_int, eng_int, cs_int, arts_int = np.random.randint(70,100), np.random.randint(10,50), np.random.randint(10,50), np.random.randint(10,40)
            bio_str, math_str, phy_str, comp_str = np.random.randint(70,100), np.random.randint(30,70), np.random.randint(40,80), np.random.randint(20,50)
        elif stream == 'Pre-Engineering':
            med_int, eng_int, cs_int, arts_int = np.random.randint(10,50), np.random.randint(70,100), np.random.randint(40,70), np.random.randint(10,40)
            bio_str, math_str, phy_str, comp_str = np.random.randint(20,50), np.random.randint(70,100), np.random.randint(70,100), np.random.randint(40,70)
        elif stream == 'ICS':
            med_int, eng_int, cs_int, arts_int = np.random.randint(10,40), np.random.randint(40,70), np.random.randint(70,100), np.random.randint(10,40)
            bio_str, math_str, phy_str, comp_str = np.random.randint(10,40), np.random.randint(60,90), np.random.randint(40,70), np.random.randint(70,100)
        else: # Arts
            med_int, eng_int, cs_int, arts_int = np.random.randint(10,40), np.random.randint(10,40), np.random.randint(10,40), np.random.randint(70,100)
            bio_str, math_str, phy_str, comp_str = np.random.randint(20,60), np.random.randint(20,60), np.random.randint(20,60), np.random.randint(20,60)
        
        percentage = np.random.randint(50, 95)
        # Target continuous score
        score = (percentage * 0.4) + (max(med_int, eng_int, cs_int, arts_int) * 0.4) + (max(bio_str, math_str, phy_str, comp_str) * 0.2)
        
        data.append([
            percentage, 
            med_int, eng_int, cs_int, arts_int,
            math_str, bio_str, phy_str, comp_str,
            round(score, 2), stream
        ])
        
    df = pd.DataFrame(data, columns=[
        'percentage', 'medical_interest', 'engineering_interest', 'cs_interest', 'arts_interest',
        'math_strength', 'biology_strength', 'physics_strength', 'computer_strength',
        'overall_score', 'target_stream'
    ])
    
    os.makedirs('data', exist_ok=True)
    df.to_csv('data/student_data.csv', index=False)
    print(f"✅ Created data/student_data.csv with {len(df)} rows!\n")
    return df
