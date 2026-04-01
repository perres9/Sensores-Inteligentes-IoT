import argparse
import json
import time
from datetime import datetime
from pathlib import Path

import cv2
from ultralytics import YOLO


def build_parser() -> argparse.ArgumentParser:
	parser = argparse.ArgumentParser(
		description="Pratica de sensor inteligente com YOLO (deteccao em tempo real)."
	)
	parser.add_argument(
		"--model",
		default="yolov8n.pt",
		help="Modelo YOLO a ser usado (ex.: yolov8n.pt).",
	)
	parser.add_argument(
		"--source",
		default="0",
		help="Fonte de video (0 para webcam padrao, ou caminho para video).",
	)
	parser.add_argument(
		"--target-class",
		default="person",
		help="Classe que dispara o evento de sensor.",
	)
	parser.add_argument(
		"--conf",
		type=float,
		default=0.45,
		help="Confianca minima para considerar uma deteccao valida.",
	)
	parser.add_argument(
		"--cooldown",
		type=float,
		default=2.0,
		help="Tempo minimo (s) entre eventos de sensor.",
	)
	parser.add_argument(
		"--event-log",
		default="sensor_events.json",
		help="Arquivo JSON de log dos eventos.",
	)
	return parser


def parse_source(source_arg: str):
	return int(source_arg) if source_arg.isdigit() else source_arg


def append_event(log_path: Path, payload: dict) -> None:
	data = []
	if log_path.exists():
		try:
			data = json.loads(log_path.read_text(encoding="utf-8"))
			if not isinstance(data, list):
				data = []
		except json.JSONDecodeError:
			data = []

	data.append(payload)
	log_path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def main() -> None:
	args = build_parser().parse_args()
	source = parse_source(args.source)
	log_path = Path(args.event_log)

	model = YOLO(args.model)
	cap = cv2.VideoCapture(source)
	if not cap.isOpened():
		raise RuntimeError(f"Nao foi possivel abrir a fonte de video: {source}")

	print("Iniciando deteccao. Pressione 'q' para sair.")
	last_event_time = 0.0

	while True:
		ok, frame = cap.read()
		if not ok:
			print("Fim da captura ou falha ao ler frame.")
			break

		results = model.predict(frame, conf=args.conf, verbose=False)
		annotated_frame = results[0].plot()

		sensor_triggered = False
		best_conf = 0.0
		for box in results[0].boxes:
			cls_idx = int(box.cls.item())
			class_name = model.names.get(cls_idx, str(cls_idx))
			conf = float(box.conf.item())
			if class_name == args.target_class and conf >= args.conf:
				sensor_triggered = True
				if conf > best_conf:
					best_conf = conf

		now = time.time()
		if sensor_triggered and (now - last_event_time) >= args.cooldown:
			event = {
				"timestamp": datetime.now().isoformat(timespec="seconds"),
				"event": "target_detected",
				"target_class": args.target_class,
				"confidence": round(best_conf, 4),
			}
			append_event(log_path, event)
			print(f"[EVENTO SENSOR] {event}")
			last_event_time = now

		status = "ATIVO" if sensor_triggered else "AGUARDANDO"
		cv2.putText(
			annotated_frame,
			f"Sensor: {status} | Classe: {args.target_class}",
			(10, 30),
			cv2.FONT_HERSHEY_SIMPLEX,
			0.75,
			(0, 255, 0) if sensor_triggered else (0, 200, 255),
			2,
			cv2.LINE_AA,
		)

		cv2.imshow("YOLO - Sensor Inteligente", annotated_frame)
		if cv2.waitKey(1) & 0xFF == ord("q"):
			break

	cap.release()
	cv2.destroyAllWindows()


if __name__ == "__main__":
	main()
