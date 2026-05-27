import numpy as np
import pandas as pd
import os
import joblib
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    classification_report,
    ConfusionMatrixDisplay,
)
from data_generator import generate_synthetic_data

# Optional plotting library for visualizations
try:
    import matplotlib.pyplot as plt
    import seaborn as sns
    HAS_MPL = True
except Exception:
    HAS_MPL = False

# (generate_synthetic_data is now in data_generator.py)



# ==========================================
# DATA PREPROCESSING
# ==========================================
def preprocess_data(df):
    """Full data preprocessing pipeline with step-by-step logging."""

    print(df.head().to_string())

    print(f"  Shape           : {df.shape[0]} rows × {df.shape[1]} columns")
    print(f"  Features        : {list(df.columns)}")

    missing = df.isnull().sum()
    if missing.sum() == 0:
        print("  ✅ No missing values found.")
    else:
        print(missing[missing > 0].to_string())
        print("  ⚠️  Filling numeric NaNs with column mean …")
        df = df.fillna(df.mean(numeric_only=True))

    print(df.describe().iloc[:, :5].to_string())

    dist = df['target_stream'].value_counts()
    for cls, cnt in dist.items():
        bar = '█' * int(cnt / dist.max() * 20)
        print(f"  {cls:<18}: {cnt:>3}  {bar}")

    le = LabelEncoder()
    y = le.fit_transform(df['target_stream'])
    for i, cls in enumerate(le.classes_):
        print(f"  {cls} → {i}")

    X = df.drop(['target_stream', 'overall_score'], axis=1).values
    print(f"  Feature matrix X : {X.shape}")
    print(f"  Target vector  y : {y.shape}")

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    print(f"  Training samples : {X_train.shape[0]}")
    print(f"  Testing  samples : {X_test.shape[0]}")
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled  = scaler.transform(X_test)
    print(f"  Mean  (train, first 4 features): {X_train_scaled.mean(axis=0)[:4].round(4)}")
    print(f"  Std   (train, first 4 features): {X_train_scaled.std(axis=0)[:4].round(4)}")
    print("  ✅ Preprocessing complete!\n")

    return X_train_scaled, X_test_scaled, y_train, y_test, scaler, le


# ==========================================
# MACHINE LEARNING MODELS
# ==========================================
def run_machine_learning_models(df):
    # Run full preprocessing pipeline
    X_train, X_test, y_train, y_test, scaler, le = preprocess_data(df)

    # ── Logistic Regression ──────────────────────────────────────────
    print("\n--- Logistic Regression (Classification) ---")
    log_reg = LogisticRegression(max_iter=1000)
    log_reg.fit(X_train, y_train)
    y_pred = log_reg.predict(X_test)

    acc = accuracy_score(y_test, y_pred)
    print(f"  Accuracy : {acc * 100:.2f}%")

    # ── Confusion Metrics ────────────────────────────────────────────
   
    cm = confusion_matrix(y_test, y_pred)
    class_names = le.classes_
    cm_df = pd.DataFrame(cm, index=class_names, columns=class_names)
    print(cm_df.to_string())

    report = classification_report(y_test, y_pred, target_names=class_names)
    print(report)

    # Save confusion matrix plot
    try:
        plot_confusion_matrix(
            cm, class_names,
            out_path=os.path.join('presentation', 'confusion_matrix.png')
        )
    except Exception as e:
        print(f"Could not save confusion matrix plot: {e}")

    # ── Save artefacts for web app ───────────────────────────────────
    joblib.dump(log_reg, 'data/logistic_model.pkl')
    joblib.dump(scaler,  'data/scaler.pkl')
    joblib.dump(le,      'data/label_encoder.pkl')
    joblib.dump(acc,     'data/accuracy.pkl')
    print("\n✅ Saved model artefacts to data/ folder!")

    # Accuracy bar chart
    accuracies = {'Logistic Regression': round(acc * 100, 2)}
    try:
        create_accuracy_plot(
            accuracies,
            out_path=os.path.join('presentation', 'accuracy_plot.png')
        )
    except Exception as e:
        print(f"Could not create accuracy plot: {e}")



def plot_confusion_matrix(cm, class_names, out_path='presentation/confusion_matrix.png'):
    """Save a heatmap of the confusion matrix."""
    if not HAS_MPL:
        return

    os.makedirs(os.path.dirname(out_path), exist_ok=True)

    fig, ax = plt.subplots(figsize=(7, 6))
    sns.heatmap(
        cm, annot=True, fmt='d', cmap='Blues',
        xticklabels=class_names, yticklabels=class_names, ax=ax,
        linewidths=0.5, linecolor='grey'
    )
    ax.set_xlabel('Predicted Label', fontsize=12)
    ax.set_ylabel('True Label', fontsize=12)
    ax.set_title('Confusion Matrix — Logistic Regression', fontsize=14, fontweight='bold')
    plt.tight_layout()
    plt.savefig(out_path, dpi=150)
    plt.close()
    print(f"  📊 Confusion matrix plot saved → {out_path}")


def create_accuracy_plot(accuracies, out_path='presentation/accuracy_plot.png'):
  
    if not accuracies:
        print("No accuracy data provided for plotting.")
        return

    if not HAS_MPL:
        print("matplotlib is not installed. To enable plotting, install it: pip install matplotlib")
        return

    os.makedirs(os.path.dirname(out_path), exist_ok=True)

    labels = list(accuracies.keys())
    values = [accuracies[k] for k in labels]

    plt.figure(figsize=(8, 5))
    bars = plt.bar(labels, values, color=['#4c72b0', '#dd8452', '#55a868'][: len(labels)])
    plt.ylim(0, 100)
    plt.ylabel('Accuracy (%)')
    plt.title('Model Accuracies')

    # Add value labels on top of bars
    for bar in bars:
        h = bar.get_height()
        plt.text(bar.get_x() + bar.get_width() / 2.0, h + 1, f'{h:.1f}%', ha='center', va='bottom')

    plt.tight_layout()
    plt.savefig(out_path, dpi=150)
    plt.close()
    print(f"  📊 Accuracy plot saved → {out_path}")



# ==========================================
# MAIN EXECUTION
# ==========================================
if __name__ == "__main__":
    print("===========================================")
    print("🎓  STUDENT CAREER PATH AI SYSTEM")
    print("===========================================")

    df = pd.read_csv("data/student_data.csv")
    run_machine_learning_models(df)


    print("===========================================")
    print("✅  Project Execution Complete!")
    print("===========================================")
