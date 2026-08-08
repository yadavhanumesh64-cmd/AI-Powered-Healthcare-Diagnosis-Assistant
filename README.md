# 🏥 AI-Powered Healthcare Diagnosis Assistant

An AI-powered healthcare web application that analyzes user-selected symptoms and predicts a possible disease using a Machine Learning model.

> ⚠️ This project is developed for educational and informational purposes only. It does not provide a confirmed medical diagnosis and should not replace professional medical advice.

---

## 📌 Project Overview

The AI-Powered Healthcare Diagnosis Assistant is a Flask-based web application that allows users to:

- Create an account
- Login securely
- Select symptoms
- Get an AI-based disease prediction
- View prediction confidence
- View general information and precautions
- View previous diagnosis history
- Analyze diagnosis statistics
- Print the prediction report

The application uses a Machine Learning model trained on a symptom-disease dataset.

---

## 🎯 Objectives

The main objectives of this project are:

1. To develop an AI-based healthcare assistance system.
2. To predict possible diseases based on selected symptoms.
3. To provide an easy-to-use web interface.
4. To store diagnosis history using SQLite.
5. To display prediction confidence.
6. To provide general precautions and health information.
7. To visualize diagnosis history using charts.
8. To demonstrate the practical use of Machine Learning in healthcare applications.

---

## ✨ Features

### 🔐 Authentication

- User Registration
- User Login
- Password Hashing
- Session Management
- Protected Routes
- Logout

### 🩺 Disease Prediction

- 134 symptoms
- 43 disease classes
- Random Forest Machine Learning model
- AI-based prediction
- Confidence score
- Selected symptom display

### 📊 Dashboard

- Total diagnosis count
- Most predicted disease
- Disease distribution chart
- Latest diagnosis
- Diagnosis statistics

### 📋 Diagnosis History

- Previous predictions
- Disease name
- Confidence score
- Date and time
- Search functionality

### 🖨️ Report

- Professional prediction result page
- Selected symptoms
- Disease information
- General precautions
- Medical disclaimer
- Print report option

### ⚠️ Error Handling

- Custom 404 page
- Custom 500 page
- Empty symptom validation
- Login protection

---

## 🛠️ Technologies Used

### Backend

- Python
- Flask
- SQLite

### Machine Learning

- Scikit-learn
- Random Forest Classifier
- Pandas
- NumPy
- Joblib

### Frontend

- HTML5
- CSS3
- JavaScript
- Chart.js

### Security

- Werkzeug Password Hashing
- Flask Sessions

---

## 🧠 Machine Learning

The application uses a Random Forest Classifier for disease prediction.

### Input

The model receives the symptoms selected by the user.

Example:

```text
Fever
Headache
Vomiting
Fatigue