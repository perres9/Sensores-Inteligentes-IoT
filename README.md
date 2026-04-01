# Pratica: Sensor Inteligente com YOLO

Este exercicio simula um **sensor inteligente de visao computacional** usando YOLO para detectar objetos em tempo real.

## O que o projeto faz

- Captura video da webcam (ou arquivo de video)
- Detecta objetos com YOLO
- Dispara um evento quando encontra a classe alvo (padrao: `person`)
- Evita spam de eventos com cooldown
- Salva os eventos em `sensor_events.json`

## 1) Criar e ativar ambiente virtual (Windows)

```powershell
cd "c:\Users\Anizio\Documents\PROGRAMAÇÃO\estudos\Estudos IOT\Sensores inteligentes"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

## 2) Instalar dependencias

```powershell
pip install -r requirements.txt
```

## 3) Executar

Arquivo principal: `main.py`.

```powershell
python .\main.py
```

## 4) Parametros uteis

```powershell
python .\main.py --target-class person --conf 0.5 --cooldown 3
```

- `--model`: modelo YOLO (padrao `yolov8n.pt`)
- `--source`: fonte de video (`0` webcam, ou caminho de video)
- `--target-class`: classe que dispara o sensor
- `--conf`: confianca minima
- `--cooldown`: intervalo minimo entre eventos
- `--event-log`: arquivo JSON de eventos

Exemplo com video de arquivo:

```powershell
python .\main.py --source .\video_teste.mp4 --target-class car
```

## Ideias de evolucao

- Acionar buzzer/LED no ESP32 via serial quando detectar alvo
- Enviar evento para MQTT
- Criar area de interesse (ROI) para detectar apenas em uma zona da imagem
- Salvar frame quando evento for disparado
