"""Entraîne le classificateur de déchets et l'enregistre dans modele_dechets.h5.

À lancer seulement pour refaire le modèle : python entrainer_modele.py
"""
import io
import urllib.request
import zipfile
from pathlib import Path

import numpy as np
from PIL import Image
from sklearn.model_selection import train_test_split
from tensorflow import keras
from tensorflow.keras import layers

URL = "https://raw.githubusercontent.com/garythung/trashnet/6fa2b878c6c1b4304b91109070ce0edf9279bb31/data/dataset-resized.zip"
DOSSIERS = {"cardboard": "carton", "glass": "verre", "metal": "métal", "paper": "papier", "plastic": "plastique"}
CLASSES = list(DOSSIERS.values())
ICI = Path(__file__).parent

keras.utils.set_random_seed(42)

# 1. Données : 70 % entraînement, 15 % validation, 15 % test
archive = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(URL).read()))
images, etiquettes, noms = [], [], []
for nom in sorted(archive.namelist()):
    dossier = nom.split("/")[-2] if "/" in nom else ""
    if nom.startswith("__MACOSX") or not nom.endswith(".jpg") or dossier not in DOSSIERS:
        continue
    photo = Image.open(io.BytesIO(archive.read(nom))).convert("RGB").resize((224, 224))
    images.append(np.array(photo, dtype="uint8"))
    etiquettes.append(CLASSES.index(DOSSIERS[dossier]))
    noms.append(nom)
X, y, noms = np.array(images), np.array(etiquettes), np.array(noms)
X_train, X_reste, y_train, y_reste, _, n_reste = train_test_split(
    X, y, noms, test_size=0.3, random_state=42, stratify=y)
X_val, X_test, y_val, y_test, _, n_test = train_test_split(
    X_reste, y_reste, n_reste, test_size=0.5, random_state=42, stratify=y_reste)

# 2. Modèle à enregistrer : normalisation + MobileNet gelé + nouvelle tête
base = keras.applications.MobileNet(weights="imagenet", include_top=False, input_shape=(224, 224, 3))
base.trainable = False
entree = layers.Input(shape=(224, 224, 3))
x = layers.Rescaling(1 / 127.5, offset=-1)(entree)
x = base(x, training=False)
x = layers.GlobalAveragePooling2D()(x)
x = layers.Dense(128, activation="relu")(x)
x = layers.Dropout(0.5)(x)
modele = keras.Model(entree, layers.Dense(len(CLASSES), activation="softmax")(x))

# 3. L'augmentation sert seulement à l'entraînement, elle n'est pas enregistrée
entrainement = keras.Sequential([
    layers.Input(shape=(224, 224, 3)),
    layers.RandomFlip("horizontal_and_vertical"),
    layers.RandomRotation(0.1),
    modele,
])
entrainement.compile(optimizer=keras.optimizers.Adam(0.001),
                     loss="sparse_categorical_crossentropy", metrics=["accuracy"])
entrainement.fit(X_train, y_train, epochs=8, batch_size=32, validation_data=(X_val, y_val), verbose=2)
perte, precision = entrainement.evaluate(X_test, y_test, verbose=0)
print(f"Précision sur le test : {precision:.2%}")

# 4. Enregistrement
modele.save(ICI / "modele_dechets.h5")
print("Modèle enregistré : modele_dechets.h5")
