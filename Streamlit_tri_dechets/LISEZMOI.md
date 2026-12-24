# Application de tri des déchets

L'application reconnaît 5 types de déchets sur une photo : carton, verre, métal, papier et plastique.

## Lancer l'application

1. Installer Python (version 64 bits compatible avec TensorFlow, par exemple 3.12 ou 3.13).
2. Ouvrir un terminal dans ce dossier.
3. Installer les bibliothèques, une seule fois :

       pip install -r requirements.txt

4. Lancer l'application :

       streamlit run streamlit_app.py

5. Le navigateur s'ouvre sur http://localhost:8501. Pour arrêter : Ctrl + C dans le terminal.

Si la commande `streamlit` n'est pas reconnue : `python -m streamlit run streamlit_app.py`

## Contenu du dossier

- `streamlit_app.py` : l'application
- `modele_dechets.h5` : le modèle entraîné (MobileNet préentraîné et nouvelle tête de classification)
- `images_exemple/` : 5 photos de test, jamais vues pendant l'entraînement
- `entrainer_modele.py` : le code d'entraînement, utile seulement pour refaire le modèle
- `requirements.txt` : les bibliothèques nécessaires

## Fonctionnement

1. L'utilisateur envoie une photo (`st.file_uploader`), qui s'affiche (`st.image`).
2. La photo est redressée, convertie en RGB et redimensionnée en 224 x 224 pixels.
3. Le modèle calcule une probabilité pour chaque classe avec `predict()`.
4. L'application affiche la classe la plus probable, la confiance et un graphique (`st.bar_chart`).

## Performance et limites

- Précision sur le test : 86,6 % (359 photos).
- Le modèle a appris sur des photos d'un seul objet, sur fond clair. Il peut se tromper sur des photos différentes.
- Il ne connaît que 5 classes : un autre objet sera quand même rangé dans l'une d'elles.

Photos : jeu de données TrashNet (Gary Thung et Mindy Yang), licence MIT.
