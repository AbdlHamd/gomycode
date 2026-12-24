"""Application de tri des déchets.

Lancement : streamlit run streamlit_app.py
"""
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st
from PIL import Image, ImageOps, UnidentifiedImageError
from tensorflow import keras

CLASSES = ["carton", "verre", "métal", "papier", "plastique"]   # même ordre qu'à l'entraînement
CHEMIN_MODELE = Path(__file__).parent / "modele_dechets.h5"
SEUIL = 0.60   # en dessous, la prédiction est signalée comme incertaine


@st.cache_resource(show_spinner="Chargement du modèle...")
def charger_modele():
    """Charge le modèle une seule fois, puis le garde en mémoire."""
    return keras.models.load_model(CHEMIN_MODELE, compile=False)


def preparer(image):
    """Transforme la photo au format attendu : 1 image RGB de 224 x 224 pixels.

    Les pixels restent entre 0 et 255 : le modèle contient sa propre normalisation.
    """
    image = image.convert("RGB").resize((224, 224))
    return np.array(image, dtype="float32")[np.newaxis, ...]


st.set_page_config(page_title="Tri des déchets", page_icon="♻️")
st.title("♻️ Tri des déchets")
st.write("Ajoute la photo d'un déchet : le modèle indique s'il s'agit de carton, "
         "de verre, de métal, de papier ou de plastique.")

fichier = st.file_uploader("Choisis une photo", type=["jpg", "jpeg", "png"])

if fichier is None:
    st.info("En attente d'une photo.")
    st.stop()

try:
    # exif_transpose remet droites les photos prises avec un téléphone
    image = ImageOps.exif_transpose(Image.open(fichier))
    entree = preparer(image)
except (UnidentifiedImageError, OSError):
    st.error("Ce fichier n'est pas une image lisible. Essaie avec une autre photo.")
    st.stop()

probabilites = charger_modele().predict(entree, verbose=0)[0]
gagnante = int(probabilites.argmax())
confiance = float(probabilites[gagnante])

gauche, droite = st.columns(2)
with gauche:
    st.image(image, caption="Photo envoyée")
with droite:
    st.metric("Classe prédite", CLASSES[gagnante].capitalize())
    st.metric("Confiance", f"{confiance:.0%}")
    if confiance < SEUIL:
        st.warning("Le modèle hésite. Essaie avec une photo plus nette, sur un fond clair.")

st.subheader("Probabilité de chaque classe")
st.bar_chart(pd.DataFrame({"Probabilité": probabilites}, index=CLASSES))
st.caption("Le modèle ne connaît que ces 5 classes : tout autre objet sera quand même rangé dans l'une d'elles.")
