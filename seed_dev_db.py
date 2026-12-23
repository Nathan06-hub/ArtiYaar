"""Remplit une base locale avec des artisans fictifs de Ouagadougou.

Attention : toutes les données existantes de la base sont effacées. Le script
refuse donc de s'exécuter sur autre chose qu'une base SQLite locale.
"""

import os
import sys

os.environ.setdefault("DATABASE_URL", "sqlite:///./dev.db")

from sqlalchemy.orm import Session

from app import crud, schemas
from app.database import Base, SessionLocal, engine

# Artisans, numéros de téléphone et avis sont fictifs.
ARTISANS = [
    {
        "name": "Menuiserie du Faso",
        "category": "Menuiserie",
        "description": "Meubles sur mesure, portes et fenêtres en bois.",
        "address": "Quartier Gounghin, Ouagadougou",
        "latitude": 12.3600,
        "longitude": -1.5450,
        "hours": "Lun-Sam 08:00-18:00",
        "reviews": [
            ("Mariam", "Travail excellent, ma table est magnifique !"),
            ("Issa", "Bon travail et artisan sérieux."),
        ],
    },
    {
        "name": "Couture Wend-Kuuni",
        "category": "Couture",
        "description": "Tenues en Faso Dan Fani, robes et chemises sur mesure.",
        "address": "Quartier Dapoya, Ouagadougou",
        "latitude": 12.3800,
        "longitude": -1.5230,
        "hours": "Lun-Sam 08:30-18:30",
        "reviews": [
            ("Awa", "Couturière très professionnelle, tenue superbe."),
            ("Rachid", "Belle tenue, mais livrée avec du retard."),
        ],
    },
    {
        "name": "Garage Teega",
        "category": "Mécanique",
        "description": "Entretien et réparation de motos et de voitures.",
        "address": "Quartier Tampouy, Ouagadougou",
        "latitude": 12.4000,
        "longitude": -1.5600,
        "hours": "Lun-Sam 07:30-18:00",
        "reviews": [("Salif", "Réparation rapide et efficace, merci.")],
    },
    {
        "name": "Soudure Relwendé",
        "category": "Soudure",
        "description": "Portails, grilles de protection et charpentes métalliques.",
        "address": "Quartier Pissy, Ouagadougou",
        "latitude": 12.3420,
        "longitude": -1.5700,
        "hours": "Lun-Sam 08:00-17:30",
        "reviews": [("Fatou", "Portail solide et soigné, je recommande.")],
    },
    {
        "name": "Boulangerie Nong-Taaba",
        "category": "Boulangerie",
        "description": "Pain frais, viennoiseries et gâteaux sur commande.",
        "address": "Quartier Zogona, Ouagadougou",
        "latitude": 12.3750,
        "longitude": -1.4980,
        "hours": "Tous les jours 06:00-20:00",
        "reviews": [
            ("Paul", "Très bon pain, accueil chaleureux."),
            ("Aïcha", "Service lent le matin."),
        ],
    },
    {
        "name": "Cordonnerie Sougri",
        "category": "Cordonnerie",
        "description": "Sandales en cuir et réparation de chaussures.",
        "address": "Quartier Patte d'Oie, Ouagadougou",
        "latitude": 12.3300,
        "longitude": -1.5100,
        "hours": "Lun-Sam 08:00-18:00",
        "reviews": [],
    },
]


def seed():
    if engine.url.get_backend_name() != "sqlite":
        sys.exit(
            "Arrêt : ce script efface toutes les données et ne s'exécute que "
            "sur une base SQLite locale."
        )

    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    db: Session = SessionLocal()
    try:
        artisan = crud.create_user(
            db=db,
            user=schemas.UserCreate(
                name="Artisan Démo",
                email="demo@example.com",
                password="Secret123!",
                role="artisan",
                reset_question="Quel est le nom de votre premier animal ?",
                reset_answer="Mimi",
            ),
        )
        for index, entry in enumerate(ARTISANS, start=1):
            data = {key: value for key, value in entry.items() if key != "reviews"}
            business = crud.create_business(
                db=db,
                business=schemas.BusinessCreate(
                    **data, phone=f"+226 00 00 00 {index:02d}"
                ),
                owner_id=artisan.id,
            )
            for author, comment in entry["reviews"]:
                crud.create_review(
                    db=db,
                    review=schemas.ReviewCreate(author_name=author, comment=comment),
                    business_id=business.id,
                )
    finally:
        db.close()
    print(f"Base locale remplie avec {len(ARTISANS)} artisans fictifs.")


if __name__ == "__main__":
    seed()
