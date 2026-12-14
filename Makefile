install:
	pip install -r requirements-dev.txt
run:
	uvicorn app.main:app --reload
test:
	python -m pytest -q
eval:
	python eval/run_eval.py
demo:
	python scripts/demo.py
docker:
	docker compose up --build
