# LAN-Steckdosenleiste für Home Assistant

Custom-Integration für eine selbstgebaute 4-fach-Steckdosenleiste auf Basis eines **Arduino mit ENC28J60-Ethernet (UIPEthernet)** und **DHT11**-Sensor.
Die Einrichtung erfolgt komplett über die Home-Assistant-Oberfläche – kein YAML nötig.

## Funktionen

| Entität | Typ | Beschreibung |
|---|---|---|
| Steckdose 1–4 | `switch` | Einzelne Steckdosen schalten, Status wird zyklisch abgefragt |
| Alle ein / Alle aus | `button` | Alle Steckdosen gleichzeitig schalten |
| Temperatur | `sensor` | DHT11, °C (optional) |
| Luftfeuchtigkeit | `sensor` | DHT11, % (optional) |

- Einrichtung per Config-Flow (IP, Port, Name)
- Optionen: Abfrageintervall, DHT11 an/aus
- IP-Adresse nachträglich über **Neu konfigurieren** änderbar
- Anfragen werden serialisiert, da der Arduino nur eine Verbindung gleichzeitig verarbeiten kann

## Voraussetzungen

- Home Assistant **2024.11** oder neuer
- Steckdosenleiste mit der unten beschriebenen Firmware, im Netzwerk erreichbar

## Installation

### Über den Marketplace (Home Assistant 2026.11+)

1. **Einstellungen → Marketplace → Add from link**
2. `class142/hacs-lan-plugs` eingeben, ggf. Typ **Integration** wählen, **Add**
3. In der Marketplace-Liste „LAN-Steckdosenleiste“ öffnen und installieren
4. Home Assistant neu starten

### Über HACS (Home Assistant bis 2026.10)

1. **HACS → ⋮ → Benutzerdefinierte Repositories**
2. URL `https://github.com/class142/hacs-lan-plugs`, Typ **Integration**
3. „LAN-Steckdosenleiste“ suchen und herunterladen
4. Home Assistant neu starten

### Manuell

1. Ordner `custom_components/lan_steckdosenleiste` nach `/config/custom_components/` kopieren
2. Home Assistant neu starten

## Einrichtung

1. **Einstellungen → Geräte & Dienste → Integration hinzufügen**
2. Nach **LAN-Steckdosenleiste** suchen
3. Name, IP-Adresse der Steckdosenleiste und Port (`80`) eingeben

Abfrageintervall und DHT11-Abfrage lassen sich danach über **Konfigurieren** ändern.

> **Hinweis:** Falls die Leiste vorher per `rest:`-YAML eingebunden war, diesen Block aus der `configuration.yaml` entfernen. Zwei gleichzeitige Abfragen überfordern den Arduino.

## Firmware-Schnittstelle

Die Integration nutzt folgende HTTP-Endpunkte der Firmware:

| Anfrage | Wirkung | Antwort |
|---|---|---|
| `GET /` | Status abfragen | `{"status":{"0":1,"1":0,"2":1,"3":1}}` |
| `GET /?s<n>=1` | Steckdose `n` (0–3) ein | Status |
| `GET /?s<n>=0` | Steckdose `n` (0–3) aus | Status |
| `GET /?allon` | Alle ein | Status |
| `GET /?alloff` | Alle aus | Status |
| `GET /?temp` | DHT11 auslesen | `{"dht":{"temp":"21.00","hum":"45.00"}}` |

Die Relais sind **aktiv LOW**: `0` im Status bedeutet **eingeschaltet**, `1` ausgeschaltet. Die Integration rechnet das automatisch um.

### Empfohlene Firmware-Anpassung

Für eine sauberere HTTP-Antwort im Sketch nach `HTTP/1.1 200 OK` die Header **vor** der Leerzeile senden:

```cpp
client.println("HTTP/1.1 200 OK");
client.println("Content-Type: application/json");
client.println("Connection: close");
client.println();
```

## Fehlersuche

- **„Keine Verbindung möglich“**: IP/Port prüfen, `http://<IP>/` im Browser aufrufen – es muss JSON zurückkommen.
- **Temperatur/Luftfeuchte „unbekannt“**: Der DHT11 liefert `nan`, wenn er nicht antwortet. Verkabelung (Pin 8) prüfen oder die Abfrage in den Optionen deaktivieren.
- **Debug-Logs** aktivieren:

  ```yaml
  logger:
    logs:
      custom_components.lan_steckdosenleiste: debug
  ```

## Lizenz

MIT