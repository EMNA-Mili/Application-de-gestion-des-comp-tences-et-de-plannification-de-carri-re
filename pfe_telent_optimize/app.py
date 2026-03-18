from flask import Flask, request, jsonify
import pickle
import pandas as pd
import numpy as np
import os

app = Flask(__name__)

# Chemins vers les fichiers du modèle et du scaler
MODEL_PATH = 'models/model.pkl'
SCALER_PATH = 'models/scaler.pkl'
# Charger le modèle et le scaler au démarrage
with open(MODEL_PATH, 'rb') as model_file:
    model = pickle.load(model_file)

with open(SCALER_PATH, 'rb') as scaler_file:
    scaler = pickle.load(scaler_file)
@app.route('/predict', methods=['POST'])
def predict():
    # Récupérer les données JSON envoyées
    input_data = request.json
    if not input_data:
        return jsonify({'error': 'Aucune donnée envoyée pour la prédiction'}), 400
    
    try:
        # Transformer les données en DataFrame
        data_df = pd.DataFrame([input_data])
        
        # Appliquer le scaler sur les données
        data_scaled = scaler.transform(data_df)
        
        # Effectuer la prédiction
        prediction = model.predict(data_scaled)
        
        # Interpréter la prédiction
        if prediction[0] == 0:
            result = "Not Placed"
        else:
            result = "Placed"
        
        # Renvoie le résultat en JSON
        return jsonify({'prediction': result}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    
@app.route('/match', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return 'there is no file', 400 
        file= request.files
    if     
    
if request.method=='POST':
    resume=request.form['cv']
    resume_skills = skill_match.extract_resume_keywords('cv')
        

if __name__ == '__main__':
    app.run(debug=True)
