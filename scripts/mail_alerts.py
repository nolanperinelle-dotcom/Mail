#!/usr/bin/env python3
"""
Mail Alert System
Système de détection et d'alerte pour les mails entrants.
"""

import json
import os
import sys
from datetime import datetime
from typing import Dict, List, Optional

# Chemins relatifs au projet
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RULES_FILE = os.path.join(PROJECT_ROOT, "rules", "alert_rules.json")
LOGS_DIR = os.path.join(PROJECT_ROOT, "logs")


class Mail:
    """Représente un mail entrant."""
    
    def __init__(self, sender: str, subject: str, body: str, recipients: List[str] = None):
        self.sender = sender
        self.subject = subject
        self.body = body
        self.recipients = recipients or []
        self.received_at = datetime.now()
    
    def to_dict(self) -> Dict:
        return {
            "sender": self.sender,
            "subject": self.subject,
            "body": self.body,
            "recipients": self.recipients,
            "received_at": self.received_at.isoformat()
        }


class AlertRule:
    """Représente une règle d'alerte."""
    
    def __init__(self, rule_data: Dict):
        self.id = rule_data.get("id", 0)
        self.name = rule_data.get("name", "Règle sans nom")
        self.enabled = rule_data.get("enabled", True)
        self.conditions = rule_data.get("conditions", {})
        self.actions = rule_data.get("actions", {})
        self.notification = rule_data.get("notification", {})
    
    def matches(self, mail: Mail) -> bool:
        """Vérifie si le mail correspond aux conditions de la règle."""
        if not self.enabled:
            return False
        
        # Vérifier l'expéditeur
        from_conditions = self.conditions.get("from", [])
        if from_conditions and mail.sender.lower() not in [f.lower() for f in from_conditions]:
            # Si des expéditeurs sont spécifiés et que le mail ne vient pas de l'un d'eux
            if from_conditions:  # Liste non vide = condition restrictive
                return False
        
        # Vérifier les mots-clés dans le sujet
        subject_keywords = self.conditions.get("subject_keywords", [])
        if subject_keywords:
            subject_lower = mail.subject.lower()
            if not any(keyword.lower() in subject_lower for keyword in subject_keywords):
                return False
        
        # Vérifier les mots-clés dans le corps
        body_keywords = self.conditions.get("body_keywords", [])
        if body_keywords:
            body_lower = mail.body.lower()
            if not any(keyword.lower() in body_lower for keyword in body_keywords):
                return False
        
        return True
    
    def execute_actions(self, mail: Mail) -> List[str]:
        """Exécute les actions associées à la règle."""
        actions_performed = []
        
        if self.actions.get("notify", False):
            message = self._build_notification_message(mail)
            self._send_notification(message)
            actions_performed.append(f"Notification envoyée: {message}")
        
        if self.actions.get("mark_as_important", False):
            actions_performed.append("Mail marqué comme important")
        
        if self.actions.get("mark_as_spam", False):
            actions_performed.append("Mail marqué comme spam")
        
        if self.actions.get("mark_as_read", False):
            actions_performed.append("Mail marqué comme lu")
        
        if self.actions.get("delete", False):
            actions_performed.append("Mail supprimé")
        
        if self.actions.get("log", False):
            self._log_alert(mail)
            actions_performed.append("Alerte loguée")
        
        # Forwarding
        forward_to = self.actions.get("forward_to", [])
        if forward_to:
            for recipient in forward_to:
                actions_performed.append(f"Mail transféré à: {recipient}")
        
        return actions_performed
    
    def _build_notification_message(self, mail: Mail) -> str:
        """Construit le message de notification."""
        template = self.notification.get("message", "Alerte: Mail de {sender}")
        return template.format(
            sender=mail.sender,
            subject=mail.subject,
            body=mail.body[:50] + "..." if len(mail.body) > 50 else mail.body
        )
    
    def _send_notification(self, message: str):
        """Envoie une notification (console pour l'instant)."""
        method = self.notification.get("method", "console")
        if method == "console":
            print(f"[ALERT] {message}")
        # Ajouter d'autres méthodes ici (email, slack, etc.)
    
    def _log_alert(self, mail: Mail):
        """Log l'alerte dans un fichier."""
        os.makedirs(LOGS_DIR, exist_ok=True)
        log_file = os.path.join(LOGS_DIR, f"alerts_{datetime.now().strftime('%Y%m%d')}.log")
        
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "rule_id": self.id,
            "rule_name": self.name,
            "mail": mail.to_dict()
        }
        
        with open(log_file, "a") as f:
            f.write(json.dumps(log_entry, ensure_ascii=False) + "\n")


class AlertSystem:
    """Système principal de gestion des alertes."""
    
    def __init__(self, rules_file: str = RULES_FILE):
        self.rules_file = rules_file
        self.rules: List[AlertRule] = []
        self._load_rules()
    
    def _load_rules(self):
        """Charge les règles depuis le fichier JSON."""
        try:
            with open(self.rules_file, "r", encoding="utf-8") as f:
                data = json.load(f)
                self.rules = [AlertRule(rule) for rule in data.get("alert_rules", [])]
            print(f"✓ {len(self.rules)} règles chargées depuis {self.rules_file}")
        except FileNotFoundError:
            print(f"⚠ Fichier de règles introuvable: {self.rules_file}")
            self.rules = []
        except json.JSONDecodeError as e:
            print(f"⚠ Erreur de format JSON dans {self.rules_file}: {e}")
            self.rules = []
    
    def process_mail(self, mail: Mail) -> List[Dict]:
        """Traite un mail et déclenche les alertes correspondantes."""
        triggered_alerts = []
        
        for rule in self.rules:
            if rule.matches(mail):
                actions = rule.execute_actions(mail)
                triggered_alerts.append({
                    "rule": rule.name,
                    "rule_id": rule.id,
                    "actions": actions
                })
        
        return triggered_alerts
    
    def add_rule(self, rule_data: Dict) -> AlertRule:
        """Ajoute une nouvelle règle."""
        new_rule = AlertRule(rule_data)
        self.rules.append(new_rule)
        self._save_rules()
        return new_rule
    
    def remove_rule(self, rule_id: int) -> bool:
        """Supprime une règle par son ID."""
        initial_count = len(self.rules)
        self.rules = [r for r in self.rules if r.id != rule_id]
        if len(self.rules) < initial_count:
            self._save_rules()
            return True
        return False
    
    def _save_rules(self):
        """Sauvegarde les règles dans le fichier JSON."""
        data = {
            "alert_rules": [
                {
                    "id": r.id,
                    "name": r.name,
                    "enabled": r.enabled,
                    "conditions": r.conditions,
                    "actions": r.actions,
                    "notification": r.notification
                }
                for r in self.rules
            ]
        }
        
        with open(self.rules_file, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        print(f"✓ Règles sauvegardées dans {self.rules_file}")
    
    def list_rules(self) -> List[Dict]:
        """Liste toutes les règles."""
        return [
            {
                "id": r.id,
                "name": r.name,
                "enabled": r.enabled,
                "conditions": r.conditions
            }
            for r in self.rules
        ]


def main():
    """Exemple d'utilisation."""
    print("=" * 60)
    print("Système d'alerte pour mails - Démarrage")
    print("=" * 60)
    
    # Initialiser le système d'alerte
    alert_system = AlertSystem()
    
    # Afficher les règles chargées
    print("\nRègles d'alerte configurées:")
    for rule_info in alert_system.list_rules():
        status = "✓ ACTIVE" if rule_info["enabled"] else "✗ INACTIVE"
        print(f"  [{rule_info['id']}] {rule_info['name']} - {status}")
    
    # Exemple de traitement de mails
    print("\n" + "=" * 60)
    print("Traitement des mails de test...")
    print("=" * 60)
    
    test_mails = [
        Mail(
            sender="client@entreprise.com",
            subject="Paiement urgent - Facture #1234",
            body="Bonjour, veuillez trouver ci-joint la facture pour paiement immédiat."
        ),
        Mail(
            sender="newsletter@service.com",
            subject="Nos actualités du mois",
            body="Voici nos dernières actualités..."
        ),
        Mail(
            sender="spam@unknown.com",
            subject="Vous avez gagné un million !",
            body="Cliquez ici pour réclamer votre prix !"
        ),
        Mail(
            sender="collegue@entreprise.com",
            subject="Réunion demain",
            body="Bonjour, rappel de la réunion à 10h."
        )
    ]
    
    for i, mail in enumerate(test_mails, 1):
        print(f"\n--- Mail {i} ---")
        print(f"De: {mail.sender}")
        print(f"Sujet: {mail.subject}")
        
        alerts = alert_system.process_mail(mail)
        if alerts:
            print(f"⚠️ {len(alerts)} alerte(s) déclenchée(s):")
            for alert in alerts:
                print(f"  - {alert['rule']}")
                for action in alert['actions']:
                    print(f"    → {action}")
        else:
            print("✓ Aucun alerte déclenchée")


if __name__ == "__main__":
    main()
