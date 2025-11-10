IMAGE_NAME ?= termo-info
PROJECT_ROOT := $(shell pwd)

.PHONY: docker-build docker-shell docker-metrics docker-simulation docker-plots

docker-build:
	docker build -t $(IMAGE_NAME) .

docker-shell:
	docker run --rm -it \
		-v $(PROJECT_ROOT)/reports:/app/reports \
		$(IMAGE_NAME)

docker-metrics:
	docker run --rm \
		-v $(PROJECT_ROOT)/reports:/app/reports \
		$(IMAGE_NAME) \
		python scripts/run_metrics.py

docker-simulation:
	docker run --rm \
		-v $(PROJECT_ROOT)/reports:/app/reports \
		$(IMAGE_NAME) \
		python scripts/run_simulation.py

docker-plots:
	docker run --rm \
		-v $(PROJECT_ROOT)/reports:/app/reports \
		$(IMAGE_NAME) \
		python scripts/generate_plots.py
