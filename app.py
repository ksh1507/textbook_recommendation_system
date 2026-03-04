from flask import Flask, render_template, request, jsonify
import pandas as pd
from sklearn.preprocessing import LabelEncoder
from sklearn.tree import DecisionTreeClassifier

app = Flask(__name__)

# ------------------ Load CSV ------------------
try:
    df = pd.read_csv("csetextbooks.csv", sep="\t", on_bad_lines="skip")
except:
    df = pd.read_csv("csetextbooks.csv", on_bad_lines="skip")

# ------------------ Clean Data ------------------
df.columns = [c.strip().lower() for c in df.columns]
df["year"] = df["year"].astype(str).str.strip().str.upper()
df["subject"] = df["subject"].astype(str).str.strip().str.upper()
df["recomended book"] = df["recomended book"].astype(str).str.strip()

# ------------------ Encode Data ------------------
le_year = LabelEncoder()
le_subject = LabelEncoder()
le_book = LabelEncoder()

df["year_code"] = le_year.fit_transform(df["year"])
df["subject_code"] = le_subject.fit_transform(df["subject"])
df["book_code"] = le_book.fit_transform(df["recomended book"])

X = df[["year_code", "subject_code"]]
y = df["book_code"]

# Train Decision Tree
model = DecisionTreeClassifier(random_state=42)
model.fit(X, y)

# ------------------ Routes ------------------
@app.route("/")
def index():
    year_sems = sorted(df["year"].unique().tolist())
    return render_template("index.html", year_sems=year_sems, subjects=[])

@app.route("/get_subjects", methods=["POST"])
def get_subjects():
    year_sem = request.form["year_sem"].strip().upper()
    subjects = sorted(df[df["year"] == year_sem]["subject"].unique().tolist())
    return jsonify(subjects)

@app.route("/recommend", methods=["POST"])
def recommend():
    year_sem = request.form["year_sem"].strip().upper()
    subject = request.form["subject"].strip().upper()

    try:
        year_code = le_year.transform([year_sem])[0]
        subject_code = le_subject.transform([subject])[0]
    except:
        year_sems = sorted(df["year"].unique().tolist())
        return render_template(
            "index.html",
            year_sems=year_sems,
            subjects=[],
            error="⚠️ Invalid year or subject entered."
        )

    # Predict best book
    predicted_code = model.predict([[year_code, subject_code]])[0]
    predicted_book = le_book.inverse_transform([predicted_code])[0]

    # Fetch all matching books
    results = df[(df["year"] == year_sem) & (df["subject"] == subject)]
    books = results[["recomended book", "priority"]].sort_values(by="priority").values.tolist()

    # Ensure predicted book appears first
    if predicted_book not in [b[0] for b in books]:
        books.insert(0, [predicted_book, 0])

    subjects = sorted(df[df["year"] == year_sem]["subject"].unique().tolist())
    return render_template(
        "index.html",
        year_sems=sorted(df["year"].unique().tolist()),
        subjects=subjects,
        selected_year=year_sem,
        selected_subject=subject,
        books=books
    )

if __name__ == "__main__":
    app.run(debug=True)
