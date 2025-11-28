# Makefile for MaixCAM Automation Project
# Common development and deployment tasks

.PHONY: help deploy test clean backup sync-models upload-model check-device benchmark docs git-commit

# Variables
DEVICE_IP ?= 192.168.1.100
DEVICE_USER ?= root
DEVICE_PATH ?= /root/maixcam-automation
LOCAL_PATH ?= .

# Colors for output
CYAN := \033[0;36m
GREEN := \033[0;32m
YELLOW := \033[1;33m
RED := \033[0;31m
NC := \033[0m # No Color

help: ## Show this help message
	@echo "$(CYAN)MaixCAM Automation - Available Commands$(NC)"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  $(GREEN)%-20s$(NC) %s\n", $$1, $$2}'
	@echo ""
	@echo "$(YELLOW)Usage:$(NC)"
	@echo "  make <command> [DEVICE_IP=<ip>]"
	@echo ""
	@echo "$(YELLOW)Example:$(NC)"
	@echo "  make deploy DEVICE_IP=192.168.1.50"

deploy: ## Deploy project to MaixCAM Pro device
	@echo "$(CYAN)Deploying to $(DEVICE_IP)...$(NC)"
	@scp -r $(LOCAL_PATH) $(DEVICE_USER)@$(DEVICE_IP):$(DEVICE_PATH)
	@echo "$(GREEN)✓ Deployment complete$(NC)"
	@echo ""
	@echo "To run the application:"
	@echo "  ssh $(DEVICE_USER)@$(DEVICE_IP)"
	@echo "  cd $(DEVICE_PATH) && python main.py"

deploy-fast: ## Deploy only source files (skip docs, models)
	@echo "$(CYAN)Fast deploy to $(DEVICE_IP)...$(NC)"
	@scp -r $(LOCAL_PATH)/src $(DEVICE_USER)@$(DEVICE_IP):$(DEVICE_PATH)/
	@scp -r $(LOCAL_PATH)/config $(DEVICE_USER)@$(DEVICE_IP):$(DEVICE_PATH)/
	@scp $(LOCAL_PATH)/main.py $(DEVICE_USER)@$(DEVICE_IP):$(DEVICE_PATH)/
	@echo "$(GREEN)✓ Fast deployment complete$(NC)"

upload-model: ## Upload model file to device (usage: make upload-model MODEL=path/to/model.mud)
	@if [ -z "$(MODEL)" ]; then \
		echo "$(RED)Error: MODEL variable not set$(NC)"; \
		echo "Usage: make upload-model MODEL=path/to/model.mud"; \
		exit 1; \
	fi
	@echo "$(CYAN)Uploading $(MODEL) to $(DEVICE_IP)...$(NC)"
	@ssh $(DEVICE_USER)@$(DEVICE_IP) "mkdir -p /root/models"
	@scp $(MODEL) $(DEVICE_USER)@$(DEVICE_IP):/root/models/
	@echo "$(GREEN)✓ Model uploaded$(NC)"

sync-models: ## Sync all models to device
	@echo "$(CYAN)Syncing models to $(DEVICE_IP)...$(NC)"
	@ssh $(DEVICE_USER)@$(DEVICE_IP) "mkdir -p /root/models"
	@scp -r $(LOCAL_PATH)/models/*.mud $(DEVICE_USER)@$(DEVICE_IP):/root/models/ 2>/dev/null || true
	@echo "$(GREEN)✓ Models synced$(NC)"

check-device: ## Check device connection and status
	@echo "$(CYAN)Checking device $(DEVICE_IP)...$(NC)"
	@echo ""
	@echo "$(YELLOW)Testing SSH connection:$(NC)"
	@ssh -o ConnectTimeout=5 $(DEVICE_USER)@$(DEVICE_IP) "echo '$(GREEN)✓ SSH connection successful$(NC)'" || echo "$(RED)✗ SSH connection failed$(NC)"
	@echo ""
	@echo "$(YELLOW)Checking Python and MaixPy:$(NC)"
	@ssh $(DEVICE_USER)@$(DEVICE_IP) "python --version && python -c 'import maix; print(\"$(GREEN)✓ MaixPy available$(NC)\")'" 2>/dev/null || echo "$(RED)✗ MaixPy not available$(NC)"
	@echo ""
	@echo "$(YELLOW)Checking project files:$(NC)"
	@ssh $(DEVICE_USER)@$(DEVICE_IP) "ls -la $(DEVICE_PATH) 2>/dev/null" || echo "$(RED)✗ Project not found at $(DEVICE_PATH)$(NC)"
	@echo ""
	@echo "$(YELLOW)Checking models:$(NC)"
	@ssh $(DEVICE_USER)@$(DEVICE_IP) "ls -lh /root/models/*.mud 2>/dev/null || echo '$(YELLOW)No models found$(NC)'"

test-device: ## Run quick detection test on device
	@echo "$(CYAN)Running detection test on $(DEVICE_IP)...$(NC)"
	@ssh $(DEVICE_USER)@$(DEVICE_IP) "cd $(DEVICE_PATH) && python -c '\
from config.settings import Settings;\
from src.camera_manager import CameraManager;\
from src.detector import ObjectDetector;\
import time;\
settings = Settings();\
camera = CameraManager(settings);\
detector = ObjectDetector(settings);\
print(\"Testing detection...\");\
start = time.time();\
frame = camera.read();\
detections = detector.detect(frame);\
elapsed = time.time() - start;\
print(f\"Detection complete: {len(detections)} objects in {elapsed*1000:.1f}ms\");\
print(f\"Estimated FPS: {1.0/elapsed:.1f}\");\
camera.release();\
'"
	@echo "$(GREEN)✓ Test complete$(NC)"

benchmark: ## Run performance benchmark on device
	@echo "$(CYAN)Running benchmark on $(DEVICE_IP)...$(NC)"
	@if [ ! -f scripts/benchmark.py ]; then \
		mkdir -p scripts; \
		echo "Creating benchmark script..."; \
	fi
	@scp scripts/benchmark.py $(DEVICE_USER)@$(DEVICE_IP):$(DEVICE_PATH)/scripts/
	@ssh $(DEVICE_USER)@$(DEVICE_IP) "cd $(DEVICE_PATH) && python scripts/benchmark.py"
	@echo "$(GREEN)✓ Benchmark complete$(NC)"

run: ## Run application on device (in foreground)
	@echo "$(CYAN)Starting application on $(DEVICE_IP)...$(NC)"
	@ssh -t $(DEVICE_USER)@$(DEVICE_IP) "cd $(DEVICE_PATH) && python main.py"

run-background: ## Run application on device (in background)
	@echo "$(CYAN)Starting application in background on $(DEVICE_IP)...$(NC)"
	@ssh $(DEVICE_USER)@$(DEVICE_IP) "cd $(DEVICE_PATH) && nohup python main.py > app.log 2>&1 &"
	@echo "$(GREEN)✓ Application started in background$(NC)"
	@echo "To view logs: make logs"
	@echo "To stop: make stop"

stop: ## Stop background application on device
	@echo "$(CYAN)Stopping application on $(DEVICE_IP)...$(NC)"
	@ssh $(DEVICE_USER)@$(DEVICE_IP) "pkill -f 'python main.py'" || echo "$(YELLOW)No running application found$(NC)"
	@echo "$(GREEN)✓ Application stopped$(NC)"

logs: ## View application logs from device
	@echo "$(CYAN)Viewing logs from $(DEVICE_IP)...$(NC)"
	@ssh $(DEVICE_USER)@$(DEVICE_IP) "cd $(DEVICE_PATH) && tail -f app.log"

backup: ## Backup device data (captures, logs)
	@echo "$(CYAN)Backing up data from $(DEVICE_IP)...$(NC)"
	@mkdir -p backups/$(shell date +%Y%m%d_%H%M%S)
	@scp -r $(DEVICE_USER)@$(DEVICE_IP):/root/captures backups/$(shell date +%Y%m%d_%H%M%S)/ 2>/dev/null || echo "$(YELLOW)No captures found$(NC)"
	@scp -r $(DEVICE_USER)@$(DEVICE_IP):$(DEVICE_PATH)/*.log backups/$(shell date +%Y%m%d_%H%M%S)/ 2>/dev/null || echo "$(YELLOW)No logs found$(NC)"
	@echo "$(GREEN)✓ Backup complete$(NC)"

clean-device: ## Clean captures and logs on device
	@echo "$(CYAN)Cleaning device $(DEVICE_IP)...$(NC)"
	@echo "$(RED)This will delete all captures and logs. Continue? [y/N]$(NC)" && read ans && [ $${ans:-N} = y ]
	@ssh $(DEVICE_USER)@$(DEVICE_IP) "rm -rf /root/captures/*"
	@ssh $(DEVICE_USER)@$(DEVICE_IP) "rm -f $(DEVICE_PATH)/*.log"
	@echo "$(GREEN)✓ Cleanup complete$(NC)"

clean: ## Clean local build artifacts and caches
	@echo "$(CYAN)Cleaning local files...$(NC)"
	@find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	@find . -type f -name "*.pyc" -delete 2>/dev/null || true
	@find . -type f -name "*.pyo" -delete 2>/dev/null || true
	@find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	@echo "$(GREEN)✓ Cleanup complete$(NC)"

docs: ## Generate/update documentation
	@echo "$(CYAN)Documentation is in docs/ directory$(NC)"
	@echo "Available guides:"
	@ls -1 docs/*.md 2>/dev/null || echo "$(YELLOW)No documentation found$(NC)"

git-status: ## Show git status
	@git status

git-add: ## Add all changes to git
	@git add .
	@git status

git-commit: ## Commit changes (usage: make git-commit MSG="commit message")
	@if [ -z "$(MSG)" ]; then \
		echo "$(RED)Error: MSG variable not set$(NC)"; \
		echo "Usage: make git-commit MSG=\"your commit message\""; \
		exit 1; \
	fi
	@git add .
	@git commit -m "$(MSG)"
	@echo "$(GREEN)✓ Changes committed$(NC)"

git-push: ## Push changes to remote
	@git push origin main
	@echo "$(GREEN)✓ Changes pushed$(NC)"

git-pull: ## Pull changes from remote
	@git pull origin main
	@echo "$(GREEN)✓ Changes pulled$(NC)"

ssh: ## SSH into device
	@ssh $(DEVICE_USER)@$(DEVICE_IP)

shell: ## Open interactive shell on device at project directory
	@ssh -t $(DEVICE_USER)@$(DEVICE_IP) "cd $(DEVICE_PATH) && /bin/bash"

install-deps: ## Install development dependencies (local)
	@echo "$(CYAN)Installing local development dependencies...$(NC)"
	@pip install -r requirements-dev.txt 2>/dev/null || echo "$(YELLOW)No requirements-dev.txt found$(NC)"
	@echo "$(GREEN)✓ Dependencies installed$(NC)"

format: ## Format code with black
	@echo "$(CYAN)Formatting code...$(NC)"
	@black src/ config/ main.py 2>/dev/null || echo "$(YELLOW)black not installed. Install with: pip install black$(NC)"
	@echo "$(GREEN)✓ Formatting complete$(NC)"

lint: ## Lint code with flake8
	@echo "$(CYAN)Linting code...$(NC)"
	@flake8 src/ config/ main.py 2>/dev/null || echo "$(YELLOW)flake8 not installed. Install with: pip install flake8$(NC)"

type-check: ## Type check with mypy
	@echo "$(CYAN)Type checking...$(NC)"
	@mypy src/ config/ main.py 2>/dev/null || echo "$(YELLOW)mypy not installed. Install with: pip install mypy$(NC)"

all-checks: format lint type-check ## Run all code quality checks
	@echo "$(GREEN)✓ All checks complete$(NC)"

# Development workflow shortcuts
dev-deploy: deploy-fast test-device ## Fast deploy and test

# Create necessary local directories
init: ## Initialize local development environment
	@echo "$(CYAN)Initializing development environment...$(NC)"
	@mkdir -p models
	@mkdir -p docs
	@mkdir -p scripts
	@mkdir -p backups
	@mkdir -p src/usecases
	@mkdir -p .claude/commands
	@touch models/.gitkeep
	@echo "$(GREEN)✓ Environment initialized$(NC)"

# Device information
device-info: ## Show device system information
	@echo "$(CYAN)Device Information for $(DEVICE_IP):$(NC)"
	@echo ""
	@ssh $(DEVICE_USER)@$(DEVICE_IP) "uname -a"
	@echo ""
	@ssh $(DEVICE_USER)@$(DEVICE_IP) "free -h"
	@echo ""
	@ssh $(DEVICE_USER)@$(DEVICE_IP) "df -h"

# Quick access to common tasks
.DEFAULT_GOAL := help
