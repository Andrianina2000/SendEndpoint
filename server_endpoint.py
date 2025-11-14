import requests
from time import sleep
import gspread
from google.oauth2.service_account import Credentials

# ========================
# CONFIG GOOGLE SHEETS
# ========================

SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]
CREDS_FILE = "service_account.json"     # fichier clé du service account

SPREADSHEET_ID = "1bnpChLOMObbJI7U9mfm1_N74-CaaGxo8ctoF4EAGDtY"   # ID du Google Sheet
SHEET_NAME = "Copie de presencity"      # nom de l’onglet

HEADER_ROW = 1
START_ROW = 402                         # 🔹 ici : première ligne à traiter
TOKEN_COL = 16                         # colonne P
STATUSLABEL_COL = 15                   # colonne O

# ========================
# CONFIG API E-TRAVAUX
# ========================

URL = "https://webservices.e-travaux.com/json/lead/status"

SECURITY = {
    "login": "Skalefree-Callbot",
    "password": "azerty123",
    "environment": "PROD"
}

# CODE COULEURS PAR STATUS


STATUS_COLORS = {
    "Validé": {"red": 0.78, "green": 0.94, "blue": 0.80},
    "Injoignable": {"red": 1.0, "green": 0.95, "blue": 0.80},
    "Plus de 6000€": {"red": 0.57, "green": 0.82, "blue": 0.31},
    "Ne sait pas": {"red": 0.85, "green": 0.88, "blue": 0.96},
    "Sans projet réel": {"red": 0.96, "green": 0.80, "blue": 0.80},
    "Faux numéro": {"red": 1.0, "green": 0.6, "blue": 0.6},
    "Doublon": {"red": 0.99, "green": 0.89, "blue": 0.84},
    "Assez de devis": {"red": 0.97, "green": 0.80, "blue": 0.68},
    "Demande mensongère": {"red": 0.88, "green": 0.40, "blue": 0.40},
    "Exclusivement par mail": {"red": 0.61, "green": 0.76, "blue": 0.90},
    "Projet Hors France Métropolitaine": {"red": 0.85, "green": 0.82, "blue": 0.91},
    "Tests": {"red": 0.93, "green": 0.93, "blue": 0.93},
}


# MAIN SCRIPT


def main():
    # Authentification Google Sheets
    creds = Credentials.from_service_account_file(CREDS_FILE, scopes=SCOPES)
    client = gspread.authorize(creds)
    sheet = client.open_by_key(SPREADSHEET_ID).worksheet(SHEET_NAME)

    print(f"✅ Feuille '{SHEET_NAME}' chargée avec succès.")

    # Lecture de toutes les lignes
    all_values = sheet.get_all_values()
    last_row = len(all_values)
    print(f"{last_row - START_ROW + 1} lignes détectées à partir de la ligne {START_ROW}.")

    # 🔹 On commence à partir de START_ROW
    for row_idx in range(START_ROW, last_row + 1):
        token = sheet.cell(row_idx, TOKEN_COL).value
        if not token:
            continue

        print(f"Ligne {row_idx} - token {token[:8]}...")

        payload = {
            "security": SECURITY,
            "request": {"token": token.strip()}
        }

        try:
            resp = requests.post(URL, json=payload, timeout=10)
            resp.raise_for_status()
            data = resp.json()
        except Exception as e:
            print(f"❌ Erreur token {token[:8]} : {e}")
            continue

        status_label = data.get("statusLabel", "")
        print(f"   ➜ statusLabel = {status_label}")

        # Met à jour la cellule dans le Google Sheet
        sheet.update_cell(row_idx, STATUSLABEL_COL, status_label)

        # couleur associée 
        color = STATUS_COLORS.get(status_label)
        if color:
            sheet.format(f"O{row_idx}", {"backgroundColor": color})
        else:
            sheet.format(f"O{row_idx}", {"backgroundColor": {"red": 0.95, "green": 0.95, "blue": 0.95}})

        sleep(0.2)

    print("✅ Mise à jour terminée avec succès !")


if __name__ == "__main__":
    main()
