# Mail
Il me trie mes mails et supprime les spams.

## Système d'Alerte pour Mails

Ce projet inclut un système de détection et d'alerte pour les mails entrants.

### Structure du projet
```
Mail/
├── README.md
├── rules/
│   └── alert_rules.json      # Fichier de configuration des règles
├── scripts/
│   ├── __init__.py
│   └── mail_alerts.py        # Script principal de gestion des alertes
└── logs/                    # Dossier pour les logs des alertes
```

### Fonctionnalités

- **Détection de mails importants** : Marque et notifie les mails selon des règles personnalisables
- **Filtrage de spam** : Détecte et traite les mails suspects
- **Transfert automatique** : Transfère certains mails à d'autres adresses
- **Journalisation** : Log toutes les alertes déclenchées

### Configuration

#### Fichier de règles (`rules/alert_rules.json`)

```json
{
  "alert_rules": [
    {
      "id": 1,
      "name": "Nom de la règle",
      "enabled": true,
      "conditions": {
        "from": ["expéditeur@domaine.com"],
        "subject_keywords": ["mot1", "mot2"],
        "body_keywords": ["corps1", "corps2"]
      },
      "actions": {
        "notify": true,
        "mark_as_important": true,
        "mark_as_spam": false,
        "mark_as_read": false,
        "delete": false,
        "forward_to": ["destinataire@domaine.com"],
        "log": true
      },
      "notification": {
        "method": "console",
        "message": "⚠️ Mail important: {sender} - {subject}"
      }
    }
  ]
}
```

#### Options de conditions
- `from` : Liste d'adresses email (le mail DOIT venir de l'un de ces expéditeurs)
- `subject_keywords` : Liste de mots-clés à chercher dans le sujet
- `body_keywords` : Liste de mots-clés à chercher dans le corps

#### Options d'actions
- `notify` : Envoyer une notification
- `mark_as_important` : Marquer comme important
- `mark_as_spam` : Marquer comme spam
- `mark_as_read` : Marquer comme lu
- `delete` : Supprimer le mail
- `forward_to` : Transférer à ces adresses
- `log` : Logger l'alerte

### Utilisation

#### Exécuter le script de test

```bash
cd /path/vers/Mail
python scripts/mail_alerts.py
```

#### Intégration avec votre système

```python
from scripts.mail_alerts import AlertSystem, Mail

# Initialiser le système
alert_system = AlertSystem()

# Créer un mail à traiter
new_mail = Mail(
    sender="client@entreprise.com",
    subject="Facture urgente",
    body="Bonjour, voici la facture..."
)

# Traiter le mail
alerts = alert_system.process_mail(new_mail)

# Résultat
for alert in alerts:
    print(f"Règle: {alert['rule']}")
    for action in alert['actions']:
        print(f"  Action: {action}")
```

#### Gérer les règles programmatiquement

```python
from scripts.mail_alerts import AlertSystem

alert_system = AlertSystem()

# Ajouter une nouvelle règle
new_rule = {
    "id": 4,
    "name": "Alerte VIP",
    "enabled": True,
    "conditions": {
        "from": ["vip@domaine.com"],
        "subject_keywords": [],
        "body_keywords": []
    },
    "actions": {
        "notify": True,
        "mark_as_important": True,
        "log": True
    },
    "notification": {
        "method": "console",
        "message": "🎯 Mail VIP reçu de {sender}"
    }
}
alert_system.add_rule(new_rule)

# Supprimer une règle
alert_system.remove_rule(4)

# Lister les règles
rules = alert_system.list_rules()
```

### Personnalisation

#### Ajouter une méthode de notification

Modifiez la méthode `_send_notification` dans `AlertRule` pour ajouter :
- Notification par email (SMTP)
- Notification Slack
- Notification Discord
- etc.

#### Exemple : Notification par email

```python
def _send_notification(self, message: str):
    method = self.notification.get("method", "console")
    if method == "console":
        print(f"[ALERT] {message}")
    elif method == "email":
        # Implémenter l'envoi d'email ici
        import smtplib
        from email.mime.text import MIMEText
        
        server = smtplib.SMTP("smtp.example.com", 587)
        server.starttls()
        server.login("user@example.com", "password")
        
        msg = MIMEText(message)
        msg["Subject"] = f"Alerte Mail: {message[:50]}"
        msg["From"] = "alert-system@example.com"
        msg["To"] = "admin@example.com"
        
        server.send_message(msg)
        server.quit()
```

### Logs

Les alertes sont loguées dans le dossier `logs/` avec un fichier par jour au format :
```
logs/alerts_YYYYMMDD.log
```

Chaque ligne est un JSON avec les détails de l'alerte.

### Contribution

1. Fork le projet
2. Crée une branche (`git checkout -b feature/nouvelle-fonctionnalité`)
3. Commit tes changements (`git commit -am 'Ajout nouvelle fonctionnalité'`)
4. Push vers la branche (`git push origin feature/nouvelle-fonctionnalité`)
5. Ouvre une Pull Request
