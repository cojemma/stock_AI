.PHONY: install run test clean register

# Default target
all: install run

install:
	pip install -r requirements.txt

run:
	uvicorn main:app --host 0.0.0.0 --port 8000 --reload

test:
	python -m pytest test_main.py

clean:
	rm -rf __pycache__ .pytest_cache
	find . -type d -name "__pycache__" -exec rm -rf {} +

# Windows specific target for DLL registration
# Requires administrator privileges
register:
	@echo "Registering SKCOM.dll..."
	regsvr32 /s SKCOM.dll || echo "Please run as Administrator to register DLL."
