"""
CamerDoc — Script d'entraînement de tous les modèles IA
Usage : python scripts/train_models.py [--model all|symptom|malaria|skin]
"""
import argparse
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def train_symptom_classifier():
    print("\n" + "="*50)
    print("  Entraînement : Classificateur de symptômes")
    print("="*50)
    from ai_models.symptom_classifier.train import train
    train()


def train_malaria_detector():
    print("\n" + "="*50)
    print("  Entraînement : Détecteur de paludisme")
    print("="*50)
    from ai_models.malaria_detector.train import train
    train()


def main():
    parser = argparse.ArgumentParser(description="Entraîner les modèles IA CamerDoc")
    parser.add_argument(
        "--model",
        choices=["all", "symptom", "malaria", "skin"],
        default="all",
        help="Modèle à entraîner"
    )
    args = parser.parse_args()

    if args.model in ("all", "symptom"):
        train_symptom_classifier()
    if args.model in ("all", "malaria"):
        train_malaria_detector()

    print("\n✅ Entraînement terminé.")


if __name__ == "__main__":
    main()
